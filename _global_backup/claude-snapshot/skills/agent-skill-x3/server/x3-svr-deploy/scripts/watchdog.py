#!/usr/bin/env python3
"""x3-svr-deploy 的失联兜底:auto 写心跳,进程外的 watchdog 发现心跳断了就发钉钉。

auto 一跑 1.5~3 小时,跑在 agent 会话的后台进程里;会话结束、进程被杀时既不会发暂停通知,轮次也静静停住。
参照 DLC 自动验证(Jenkins「失败时触发」兜底通知):
  - 进程内:auto 遇到未预期异常先发通知再退出(auto.cmd_auto);
  - 进程外:auto 每 HEARTBEAT_EVERY 秒写心跳文件,Windows 计划任务每 TASK_EVERY_MIN 分钟跑一次 `watchdog`,
    心跳超过 STALE_SECONDS 没更新且状态仍是 running → 发「自动部署失联」(同一次失联只发一次)。
    计划任务由 auto 启动时注册、正常结束或暂停时删除。机器关机 / 休眠时计划任务也不跑,这层兜不住,要靠人。

子命令:watchdog(检查一次;--apply 才发钉钉)/ watchdog install / watchdog uninstall。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

import notice as N
import rounds as R

HEARTBEAT_EVERY = 60
STALE_SECONDS = 300
# 进程活着但盯盘主循环不转(2026-10-29 1956:16:23 后卡在 Loki 查询 1 小时无输出):主循环每轮 tick,
# 心跳带上最近一次 tick;盯盘中超过这么久没 tick 即报「盯盘卡住」。盯盘外(沉降、监控等)不 tick,也不判
PROGRESS_STALE = 900
TASK_EVERY_MIN = 5
TASK_NAME = "x3-deploy-watchdog-{env}"
HB_FILE = None  # 单测替换;默认 <仓库根>/.x3_deploy_heartbeat_<env>.json(心跳单独一个文件,不和状态文件抢写)

_beat = {"step": "", "stop": None, "progress": None}


def _file(env):
    return HB_FILE or Path(D.REPO_ROOT or Path.home()) / (".x3_deploy_heartbeat_%s.json" % env)


def read(env):
    f = _file(env)
    try:
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    except ValueError:
        return {}


def _write(env, rec):
    f = _file(env)
    tmp = f.with_name(f.name + ".%d.tmp" % os.getpid())
    tmp.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, f)


def beat(env, status="running"):
    rec = read(env)
    rounds = R._rounds(env)
    r = R._active(env) or (rounds[-1] if rounds else {})  # 收尾时轮次已 done,不再是 active
    rec.update(ts=int(time.time()), pid=os.getpid(), status=status, step=_beat["step"],
               round=r.get("id") or rec.get("round"), progress_ts=_beat["progress"])
    _write(env, rec)


def step(text):
    _beat["step"] = text


def tick(clear=False):
    """盯盘主循环每轮调用;离开盯盘时 clear,watchdog 只在盯盘中判「卡住」。"""
    _beat["progress"] = None if clear else int(time.time())


def start(env):
    """auto 推进期间每 HEARTBEAT_EVERY 秒写一次心跳(守护线程,进程退出即停)。"""
    beat(env)
    stop = threading.Event()
    _beat["stop"] = stop

    def loop():
        while not stop.wait(HEARTBEAT_EVERY):
            try:
                beat(env)
            except OSError:
                pass

    threading.Thread(target=loop, daemon=True).start()


def finish(env, status):
    """auto 结束:paused / done / crashed。watchdog 只对 running 的断档报警。"""
    if _beat["stop"]:
        _beat["stop"].set()
    beat(env, status)


def check(env, apply_=False, now=None):
    """检查一次。返回 'quiet' / 'alert' / 'alerted'(本次失联已报过)。"""
    now = int(now or time.time())
    hb = read(env)
    if not hb or hb.get("status") != "running":
        print("%s 心跳:%s(不需要盯)" % (env, hb.get("status") or "无"))
        return "quiet"
    age = now - int(hb.get("ts") or 0)
    if age <= STALE_SECONDS:
        prog = hb.get("progress_ts")
        if not prog or now - prog <= PROGRESS_STALE:
            print("%s 心跳正常:%d 秒前,停在「%s」" % (env, age, hb.get("step")))
            return "quiet"
        if hb.get("stall_alerted") == prog:
            print("%s 盯盘卡住已报过,等人处理" % env)
            return "alerted"
        msg = stall_message(env, hb, now - prog)
        print(msg[0])
        print(msg[1])
        if not apply_:
            print("[dry-run] 加 --apply 才发钉钉")
            return "alert"
        if N.enabled(env, N.pref(env)):
            N.send(env, "stall", *msg)
        hb["stall_alerted"] = prog
        _write(env, hb)
        return "alert"
    if hb.get("alerted_ts") and hb["alerted_ts"] >= hb.get("ts", 0):
        print("%s 失联已报过(%s),等人处理" % (env, time.strftime("%m-%d %H:%M", time.localtime(hb["alerted_ts"]))))
        return "alerted"
    msg = alert_message(env, hb, age)
    print(msg[0])
    print(msg[1])
    if not apply_:
        print("[dry-run] 加 --apply 才发钉钉")
        return "alert"
    if N.enabled(env, N.pref(env)):
        N.send(env, "lost", *msg)
    hb["alerted_ts"] = now
    _write(env, hb)
    return "alert"


def _mid_of(env, hb):
    r = next((x for x in reversed(R._rounds(env)) if x.get("id") == hb.get("round")), None) or {}
    return r, R.latest_mid(r)


def alert_message(env, hb, age):
    r, mid = _mid_of(env, hb)
    todo = ["操作人到执行机确认自动推进是否还在跑;各服状态以 iGame 为准,处理后从断点续跑(已完成的阶段不会重做)"]
    sw = R.pending_restore(r)
    if sw:
        todo.append("注意:%s切导量未恢复,新用户仍导向 %s(当前权重 %s);导量服部署完要改回 %s"
                    % ("可能已" if sw.get("maybe") else "已", sw["target"], sw.get("new_rate"), sw.get("old_rate")))
    return N.message(env, "停服部署自动推进失联,请人工确认", [
        ("发生了什么", ["停在:%s" % (hb.get("step") or "未知"),
                   "心跳最后在 %s(%d 分钟前),进程可能已退出(会话结束 / 被杀 / 机器休眠)"
                   % (time.strftime("%m-%d %H:%M", time.localtime(hb.get("ts") or 0)), age // 60)]),
        ("谁来处理", todo),
    ], mid)


def stall_message(env, hb, idle):
    _, mid = _mid_of(env, hb)
    return N.message(env, "部署盯盘卡住,请人工确认", [
        ("发生了什么", ["停在:%s" % (hb.get("step") or "未知"),
                   "进程还活着(pid %s),但盯盘主循环已 %d 分钟没转(多半卡在 Loki / 网络请求)" % (hb.get("pid"), idle // 60)]),
        ("影响", ["维护单仍由 iGame 按时刻表推进,工具看不到进度、验不了起服"]),
        ("谁来处理", ["操作人在 iGame 维护页看实况、确认各服是否起来;盯盘一直不恢复就结束这次自动推进,从断点续跑"]),
    ], mid)


def _schtasks(args):
    r = subprocess.run(["schtasks", *args], check=False, capture_output=True, text=True, errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def install(env):
    """注册 Windows 计划任务:每 TASK_EVERY_MIN 分钟跑一次 watchdog --apply。返回是否成功(失败不阻断部署)。"""
    if os.name != "nt":
        print("  ⚠ 非 Windows,没注册失联检查;自行用 cron 每 %d 分钟跑:%s watchdog --env %s --apply"
              % (TASK_EVERY_MIN, Path(__file__).with_name("deploy_cli.py"), env))
        return False
    cmd = '"%s" "%s" watchdog --env %s --apply' % (sys.executable, Path(__file__).resolve().with_name("deploy_cli.py"), env)
    rc, out = _schtasks(["/Create", "/F", "/SC", "MINUTE", "/MO", str(TASK_EVERY_MIN),
                         "/TN", TASK_NAME.format(env=env), "/TR", cmd])
    if rc:
        print("  ⚠ 失联检查计划任务没注册上(部署照常进行,失联时没人报):%s" % out[-200:])
        return False
    print("  ✔ 已注册失联检查:计划任务 %s,每 %d 分钟查一次心跳" % (TASK_NAME.format(env=env), TASK_EVERY_MIN))
    return True


def uninstall(env):
    if os.name != "nt":
        return
    rc, out = _schtasks(["/Delete", "/F", "/TN", TASK_NAME.format(env=env)])
    if rc:
        print("  ⚠ 失联检查计划任务没删掉(%s);手动删:schtasks /Delete /F /TN %s" % (out[-120:], TASK_NAME.format(env=env)))
    else:
        print("  ✔ 已删除失联检查计划任务 %s" % TASK_NAME.format(env=env))


def cmd_watchdog(args):
    if args.action in ("install", "uninstall") and not getattr(args, "apply", False):
        print("[dry-run] 加 --apply 才会%s Windows 计划任务 %s" % ("注册" if args.action == "install" else "删除",
                                                       TASK_NAME.format(env=args.env)))
        return
    if args.action == "install":
        install(args.env)
    elif args.action == "uninstall":
        uninstall(args.env)
    else:
        check(args.env, getattr(args, "apply", False))


def register(sub, add):
    q = add("watchdog", "auto 失联检查:心跳断了发钉钉(计划任务每 %d 分钟调一次;--apply 才发)" % TASK_EVERY_MIN, apply_=True)
    q.add_argument("action", nargs="?", default="check", choices=("check", "install", "uninstall"))


COMMANDS = {"watchdog": cmd_watchdog}
