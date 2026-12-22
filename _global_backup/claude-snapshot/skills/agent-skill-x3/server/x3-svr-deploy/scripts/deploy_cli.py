#!/usr/bin/env python3
"""x3-svr-deploy:通过 iGame 维护窗口发起 X3 服务端部署。

与 x3-svr-hotfix 同构:凭据走仓库根 .env、HTTP 全走 curl 子进程、流程门禁落盘到状态文件、
写操作默认 dry-run。区别在于本 skill 只管**版本发布的停服部署通道**,不碰热更。

子命令:
  auto           六步自动推进:启动自检 + 一次选定参数,之后无异常自行推进(含切导量 / 恢复导量)  ⚠ 需 --apply
  analyze        部署前改动分析:C_prev..C_new 逐 MR 判需停服 / 可热更(gold master 发单前必做)
  run            主路径:提交维护单 + 部署前通知 + 只读盯盘(逐批查 Loki 起服结果)+ 收尾验活
                 + 部署后监控与结果通知(pipeline.py)  ⚠ 需 --apply
  audit          只读:逐 service 查 kadmin(Run / Down、部署时刻、宿主机)+ 可选 Loki,回答有没有漏部署 / 没起来
  observe        部署后监控补跑(error 基线对比 + 放服后登录)
  notice         钉钉通知记录;--resend 补发失败的  ⚠ 需 --apply
  record         Google Sheets「X3_服务器部署」登记记录;--resend 补写  ⚠ 需 --apply
  watchdog       auto 失联检查:心跳断了发钉钉(auto 启动时注册 Windows 计划任务调它);install / uninstall
  recover        拉起已从可维护列表消失的下线服(跳过 batch_info,手工分批)  ⚠ 需 --apply
  round          X3 六步跨维护单轮次:start / status / abort / history / log-ok / flow-switched / set-servers
                 / attach(登记网页发的单) / verify-phase(已 END 阶段补 Loki 验活)
  pick-canary    算验证服(服数量 2/3)与导量服(排除审核服的最大服号)
  split-kvkmap   KvkMapService 按服均分两批
  verify         验证服日志:Server Stop/Start Success 锚点 + error 扫描,--mark-ok 标记
  build          镜像构建冻结:status / freeze(关 kadmin 自动触发 + 等在途构建 + 确认成功)/ thaw  ⚠ 需 --apply
  state          最近维护单 + round 下一阶段能不能跑 + 构建冻结记录
  check-env / servers / server-groups / current / history / show / process   只读
  serving-time   改预计放服时间        ⚠ 需 --apply,会再踢一次人
  interrupt      中断维护单            ⚠ 需 --apply 与 --reason,不回滚;只允许停服前 / 启服成功后

单张维护单内的推进(停服/启动/放服)全部由 iGame 执行,本工具不提供触发步骤的命令。

模块布局(同目录):
  deploy_cli.py  入口 + 底座:凭据/.env、curl HTTP、状态文件、门禁、只读命令、serving-time/interrupt
  pipeline.py    run
  rounds.py      round / pick-canary / split-kvkmap(六步轮次、服号归并)
  verify.py      verify(Loki 配置、重启锚点、error 扫描)
  build_gate.py  build(kadmin 构建工作流冻结 / 解冻)+ run / recover 提交前的构建门禁
  analyze.py     analyze + run 提交前的改动分析门禁
  notice.py      notice + 部署前 / 完成 / 中止 / 监控结论的钉钉通知(复用 qa/x3-dlc-update notify-dlc.js)
  observe.py     observe + 部署完成收尾(记线上版本 → 恢复构建 → 完成通知 → 检查点监控)
  record.py      record + Google Sheets 部署登记(复用 x3-svr-hotfix record-release.py,页签 X3_服务器部署)
  auto.py        auto(六步自动推进、启动自检、切导量 / 恢复导量、验证服自动放行)
  watchdog.py    watchdog + auto 心跳 / 失联检查计划任务 / 盯盘卡住检查
  kadmin.py      audit + 验活第二数据源(kadmin 应用状态;Loki 不可用 / 无锚点时佐证)
  test_gate.py   门禁单测(网络全 mock)
  test_closed_loop.py  闭环单测:分析 / 通知 / 监控(网络全 mock,git 用临时仓库)
  test_auto.py   auto / Sheets 登记 / 自检 / 失联兜底单测(iGame、Loki、钉钉、Sheets、计划任务全 mock)
子模块运行期通过 sys.modules["deploy_cli"] 反查底座,导入期互不依赖。

网络说明:所有 HTTP 走 curl 子进程,与 hotfix_cli.py 一致(本机 Python 直连部分域名
会 DNS 失败,实测)。
"""

from __future__ import annotations

import sys
from pathlib import Path

# 子模块(pipeline / rounds / verify)运行期通过 sys.modules["deploy_cli"] 反查本模块的底座,
# 导入期不依赖本模块。本文件作为 __main__ 运行时先以 deploy_cli 名注册自己,再正向导入它们。
sys.path.insert(0, str(Path(__file__).resolve().parent))
if __name__ == "__main__":
    sys.modules.setdefault("deploy_cli", sys.modules["__main__"])
import analyze  # noqa: E402
import auto  # noqa: E402
import build_gate  # noqa: E402
import kadmin  # noqa: E402
import notice  # noqa: E402
import observe  # noqa: E402
import pipeline  # noqa: E402
import record  # noqa: E402
import rounds  # noqa: E402
import verify  # noqa: E402
import watchdog  # noqa: E402

import argparse
import json
import os
import subprocess
import time
import urllib.parse

# Win 控制台默认 cp936,输出 ⚠ ✔ ✗ 会 UnicodeEncodeError 直接崩(本仓与 p2 文档都记过这个坑)。
# 不指望调用方记得设 PYTHONIOENCODING,脚本自己兜住。
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

# ---------------- 仓库根锚定 + .env 加载(与 hotfix_cli.py 同一套) ----------------
# skill 可能通过软链装到 ~/.claude/skills/,__file__ 仍在原目录,向上找 agent_skill 仓库根


def _find_repo_root(start):
    p = Path(start).resolve()
    for parent in [p, *p.parents]:
        if (parent / "init.py").is_file() and (parent / "SKILL.md").is_file():
            return parent
    return None


REPO_ROOT = _find_repo_root(__file__)
ENV_FILE = REPO_ROOT / ".env" if REPO_ROOT else None


def _load_dotenv(override=False):
    """把仓库根 .env 里的键值加载到 os.environ。

    默认不覆盖已存在的环境变量;override=True 用于长时间盯盘时重读(人更新了 .env 里的凭据)。
    """
    if not ENV_FILE or not ENV_FILE.exists():
        return
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
            v = v[1:-1]
        if override:
            os.environ[k] = v
        else:
            os.environ.setdefault(k, v)


_load_dotenv()


# ---------------- 常量 ----------------

IGAME_GATEWAY = {
    "dev": "https://ms-inner-gateway-dev.tap4fun.com",
    "beta": "https://ms-inner-gateway-qa.tap4fun.com",
    # gold 走外网 gateway(webgw-cn);内网 ms-inner-gateway 对 SSO token 一律 401(hotfix_cli 实测)
    "gold": "https://webgw-cn.tap4fun.com",
}

IGAME_LOGIN_URL = {
    "dev": "https://igame-dev.tap4fun.com",
    "beta": "https://igame-qa.tap4fun.com",
    "gold": "https://igame.tap4fun.com",
}

# ⚠ gameId 冲突待裁定:本仓所有在跑的脚本(gm_execute.py / igame_activity.py /
# hotfix_cli.py)与 Loki org 标签(1090:x3:9a0d24f0)都用 1090;技能库 igame-skill 的
# GAME_IDS 表写 x3=1133,无配套证据。此处取本仓口径 1090,可用 X3_IGAME_GAMEID 覆盖。
# 裁定办法:拿 gold token 调只读 `servers` 子命令,比对返回的服列表是不是 X3 的服号。
GAME_ID = os.environ.get("X3_IGAME_GAMEID", "1090").strip()

# 路由取自 igame-skill/igame-routes.json 的 maintenance 模块(31 模块/1090 接口那份)。
# 完整 URL = gateway + "/ark" + path。
R_SERVERS = "/maintain/servers"
R_SERVER_GROUPS = "/maintain/serversGroup"
R_CURRENT = "/maintain/current"
R_HISTORY = "/maintain/history"
R_DETAIL = "/maintain/{id}"
R_PROCESS = "/maintain/{id}/process"
R_SUBMIT = "/maintain/submit"
# 平台自动分批(前端「获取批次信息」按钮背后的接口,只计算不落库)。2026-09-24 从前端 bundle 找到并在 beta 实调
R_BATCH_INFO = "/maintain/batch_info"
R_BATCH_LIMIT_RANGE = "/maintain/batch_limit_range"
R_BATCH_NEXT = "/maintain/batch/next"  # 本工具不调(手动推进在 iGame 页面);仅供 test_gate 断言 pipeline 零调用
R_SERVING_TIME = "/maintain/serving_time"
# reason 必填:不带时 iGame 返回 500「Required String parameter 'reason' is not present」(2026-10-15 gold 实测);
# 实测 query 参数可用,body 同时带一份(未区分哪个生效)
R_INTERRUPT = "/maintain/{id}/interrupt?reason={reason}"

STATE_FILE = (
    (REPO_ROOT / ".x3_deploy_state.json")
    if REPO_ROOT
    else Path.home() / ".x3_deploy_state.json"
)

GATE_EXIT = 4  # 门禁拒绝(区别于 1=致命、2=校验失败)

# gold 发单锁:True 时 gold 上 submit / run 只允许 dry-run,**不认 --force**。
# 2026-10-15 用户决定解封(置 False);之后 gold 已由工具完整跑完两轮六步(20261022-1432、20261029-1447)。
# 管 run / recover / auto 的 gold 提交;serving-time / interrupt(止损)与 build freeze / thaw 不受锁管。需要重新封住时改回 True。
GOLD_WRITE_LOCKED = False

# 维护批次状态。来源:内网 mkdocs igame-doc/服务器管理 的 MaintainBatchStatus 接口定义。
# ⚠ 11~16 是后加的,编号顺序与执行顺序无关,别拿数值当进度百分比。终态只有 END=10。
BATCH_STATUS = {
    1: "未开始",
    2: "聊天广播",
    3: "开启停服前保护罩",
    4: "停服",
    5: "清理僵尸玩家",
    6: "启动服务器",
    7: "测试",
    8: "开启放服前保护罩",
    9: "放服",
    10: "结束",
    11: "关闭运维报警",
    12: "开启运维报警",
    13: "备份数据库",
    14: "更新数据库",
    15: "停服间隔通知",
    16: "迁服",
}
BATCH_TERMINAL = 10  # END

# 批次内的正常执行顺序(用于把乱序的状态码渲染成人看得懂的进度)
BATCH_ORDER = [2, 3, 4, 11, 13, 14, 5, 6, 7, 12, 8, 9, 10]

# 中断窗口(2026-09-24 用户要求):只允许在「停服之前」或「启动服务器完成之后」中断。
# 停服→启服之间中断 = 服停着且不回滚,只能人工救服;这段必须走 iGame 页面「继续/重试」。
# 「启服成功」不只看 iGame 状态:还要 Loki 逐 service 有 Server Start Success(铁律 1)。
_I_STOP, _I_START = BATCH_ORDER.index(4), BATCH_ORDER.index(6)
INTERRUPT_BEFORE_STOP = set(BATCH_ORDER[:_I_STOP]) | {1, 15}   # 未开始/广播/停服前保护罩/间隔通知
INTERRUPT_AFTER_START = set(BATCH_ORDER[_I_START + 1:])          # 测试/开报警/放服前保护罩/放服/结束

# ---------------- 基础设施 ----------------


def die(msg):
    print(f"[FATAL] {msg}", file=sys.stderr)
    sys.exit(1)


def gate_die(title, reasons, hints, forceable=True):
    """流程门禁拒绝:打印缺了哪一步、该怎么补,exit GATE_EXIT。

    forceable=False 用于「缺数据」类硬拦(不是流程顺序问题),不提示 --force。
    """
    print(f"\n⛔ 流程门禁拒绝:{title}")
    for r in reasons:
        print(f"   ✗ {r}")
    if hints:
        print("   ▶ 正确做法:")
        for h in hints:
            print(f"     - {h}")
    if forceable:
        print(
            '   ▶ 确因特殊情况要越过(需向用户说明理由并获同意):加 --force --force-reason "<理由>"'
        )
    else:
        print("   ▶ 此拦截不认 --force(缺数据,不是流程顺序问题)")
    sys.exit(GATE_EXIT)


def load_state():
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except ValueError as e:
        die(f"状态文件 {STATE_FILE} 解析失败({e}):先人工查看 / 备份再决定怎么修,不要直接重跑(会把轮次记录写空)")


def save_state(st):
    # 先写临时文件再原子替换:被杀 / 心跳线程与主流程交错时,读方不会读到半截 JSON
    tmp = STATE_FILE.with_name(STATE_FILE.name + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, STATE_FILE)


def state_put(env, key, value):
    st = load_state()
    st.setdefault(env, {})[key] = value
    save_state(st)
    return st


def state_get(env, key):
    return (load_state().get(env) or {}).get(key)


def _ago(ts):
    if not ts:
        return "从未"
    d = int(time.time()) - int(ts)
    if d < 90:
        return f"{d}秒前"
    if d < 5400:
        return f"{d // 60}分{d % 60}秒前"
    return f"{d // 3600}小时{(d % 3600) // 60}分前"


def _log_bypass(args, flag, what):
    """越过门禁的留痕:必须给 --force-reason,记入 state 的 _force_log。"""
    reason = (getattr(args, "force_reason", "") or "").strip()
    if not reason:
        die(f'{flag} 必须同时提供 --force-reason "<越过门禁的理由>"(会记入状态文件备查)')
    print(f"⚠⚠ 已用 {flag} 越过门禁:{what}\n   理由:{reason}")
    st = load_state()
    st.setdefault("_force_log", []).append(
        {"ts": int(time.time()), "env": getattr(args, "env", None), "what": what, "reason": reason}
    )
    save_state(st)


def _force_ok(args, what):
    """--force 逃生口:必须同时给 --force-reason,并留痕到 state。"""
    if not getattr(args, "force", False):
        return False
    _log_bypass(args, "--force", what)
    return True


def gold_write_guard(env, what):
    """gold 发单硬封,见 GOLD_WRITE_LOCKED。只在真要发请求(--apply)时调用,dry-run 不受影响。"""
    if env != "gold" or not GOLD_WRITE_LOCKED:
        return
    print(f"\n⛔ gold 写操作已硬封:{what}")
    print("   ✗ GOLD_WRITE_LOCKED = True:gold 发单已被人为封住")
    print("   ▶ 现阶段 gold 请在 iGame 网页操作,本工具只做旁路监控(process / verify)")
    print("   ▶ 此封禁不认 --force;解封需改 GOLD_WRITE_LOCKED 并过 review")
    sys.exit(GATE_EXIT)


CURL_TLS_OPTS = ["--ssl-revoke-best-effort"] if sys.platform == "win32" else []  # 吊销检查连不上网时 curl 退 60


def curl_json(url, body=None, headers=None, method=None, timeout=40):
    """经 curl 发 HTTP 并解析 JSON。body 为 dict 时按 JSON 发。

    url / 请求头 / body 都经 stdin 的 curl 配置(-K -)传入:请求头里有 iGame token 与 clientId,放进程参数
    会出现在进程列表里;全量维护单 payload 也超过 Windows 命令行 32767 字符上限(WinError 206)。
    """
    def quoted(value):
        return '"' + (str(value).replace("\\", "\\\\").replace('"', '\\"')
                      .replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t")) + '"'

    cfg = ["url = " + quoted(url)]
    if method:
        cfg.append("request = " + quoted(method))
    for k, v in (headers or {}).items():
        cfg.append("header = " + quoted(f"{k}: {v}"))
    if body is not None:
        cfg += ['header = "Content-Type: application/json"',
                "data-binary = " + quoted(json.dumps(body, ensure_ascii=False))]
    r = subprocess.run(["curl", "-s", "--max-time", str(timeout), *CURL_TLS_OPTS, "-K", "-"],
                       input=("\n".join(cfg) + "\n").encode("utf-8"), capture_output=True)
    out = r.stdout.decode("utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(
            f"curl failed({r.returncode}): {url}\n{r.stderr.decode(errors='replace')[:300]}"
        )
    try:
        return json.loads(out)
    except ValueError:
        raise RuntimeError(f"non-JSON response from {url}: {out[:300]}")


def load_igame_cred(env):
    """从仓库根 .env 读 X3_IGAME_TOKEN_<ENV> / X3_IGAME_CLIENTID_<ENV>。"""
    tk = os.environ.get(f"X3_IGAME_TOKEN_{env.upper()}", "").strip()
    cid = os.environ.get(f"X3_IGAME_CLIENTID_{env.upper()}", "").strip()
    if not tk or not cid:
        note = (
            "\n  ⚠ dev/beta 的 token 打 gold 网关一律 401,gold 必须单独获取。"
            if env == "gold"
            else ""
        )
        die(
            f"缺 igame {env} 凭据。仓库根 .env 需设 X3_IGAME_TOKEN_{env.upper()} 与 "
            f"X3_IGAME_CLIENTID_{env.upper()}。\n"
            f"  token:    登录 {IGAME_LOGIN_URL[env]} → F12 Console → "
            f"localStorage.getItem('ark_token')\n"
            f"  clientId: F12 Network 面板任意请求 Header 里的 clientid 字段"
            f"(不在 storage/cookie 里,别去翻)\n"
            f"  两者必须取自同一浏览器会话,混用即 401。" + note
        )
    return tk, cid


def igame_headers(env):
    token, client_id = load_igame_cred(env)
    return {
        "Authorization": f"Bearer {token}",
        "clientId": client_id,
        "gameId": GAME_ID,
    }


def ark(env, route, body=None, method=None, path_args=None, timeout=40):
    """调 igame ark 网关。route 用上面的 R_* 常量,{id} 占位由 path_args 填。"""
    path = route
    for k, v in (path_args or {}).items():
        path = path.replace("{" + k + "}", str(v))
    if "{" in path:
        die(f"路由占位未填完:{path}")
    url = IGAME_GATEWAY[env] + "/ark" + path
    # 只读请求遇 500 重试:2026-09-24 beta 实测 iGame 后端调 kadmin 偶发 UnknownHostException,几秒后自愈
    tries = 3 if method == "GET" else 1
    for i in range(tries):
        resp = curl_json(url, body=body, headers=igame_headers(env), method=method, timeout=timeout)
        die_if_unauthorized(env, resp)
        if ok(resp) or str(resp.get("code")) != "500" or i == tries - 1:
            return resp
        time.sleep(3)


def ok(resp):
    """iGame 统一返回体:{success, code, message, data},success=true 或 code=0 为成功。

    注意实测返回里**没有 code 字段**(只有 success),所以 success 是主判据。
    """
    if not isinstance(resp, dict):
        return False
    if resp.get("success") is True:
        return True
    return resp.get("code") in (0, "0")


def is_unauthorized(resp):
    return isinstance(resp, dict) and str(resp.get("code")) == "401"


def die_if_unauthorized(env, resp):
    """401 要显式报出来 —— 否则下游解析会把它当成「结构异常」,误导排查方向。

    实测(2026-09-23):igame 会话寿命很短,同一 token/clientId 十几分钟前还能用、
    之后全接口 401。JWT 的 exp 还很久不代表会话没被服务端作废。
    """
    if not is_unauthorized(resp):
        return
    die(
        f"iGame 返回 401「请登录」—— {env} 的会话已失效(不是 token 过期:JWT exp 可能还很久,\n"
        f"  是服务端把会话作废了)。\n"
        f"  重新取一次并更新仓库根 .env:\n"
        f"    token:    登录 {IGAME_LOGIN_URL[env]} → F12 Console → localStorage.getItem('ark_token')\n"
        f"    clientId: F12 Network 任意请求 Header 里的 clientid\n"
        f"  ⚠ 两者必须同一浏览器会话;先换 clientId 再换 token(配错 clientId 与 token 失效同形)。"
    )


# ⚠ /maintain/servers 的 dbCluster 字段**明文返回 MongoDB root 连接串(含密码)**
# (2026-09-23 实测 beta)。任何打印/落盘都必须先脱敏,别让它进终端回滚、日志或文档。
SECRET_KEYS = ("dbcluster", "password", "passwd", "secret", "token", "accesskey")


def mask_secrets(obj):
    """递归脱敏:命中 SECRET_KEYS 的字段值换成占位,保留长度提示便于排查。"""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if isinstance(k, str) and any(s in k.lower() for s in SECRET_KEYS) and v:
                out[k] = f"<REDACTED len={len(str(v))}>"
            else:
                out[k] = mask_secrets(v)
        return out
    if isinstance(obj, list):
        return [mask_secrets(x) for x in obj]
    return obj


def show_resp(resp, title="", raw=False):
    if title:
        print(f"--- {title} ---")
    if not ok(resp):
        print(f"✗ 失败 code={resp.get('code')} message={resp.get('message') or resp.get('messageEn')}")
    data = resp.get("data", resp)
    print(json.dumps(data if raw else mask_secrets(data), ensure_ascii=False, indent=1)[:4000])
    return ok(resp)


def need_apply(args, what):
    """写操作闸门:没有 --apply 就只打印不发送。返回 True 表示可以真发。"""
    if getattr(args, "apply", False):
        return True
    print(f"\n[dry-run] 未加 --apply,以下请求**不会发送**:{what}")
    return False


# ---------------- 只读子命令 ----------------


def cmd_servers(args):
    r = ark(args.env, R_SERVERS, method="GET")
    show_resp(r, f"{args.env} 可维护服列表")
    data = r.get("data")
    if isinstance(data, list):
        print(f"\n共 {len(data)} 条。gameId={GAME_ID}")
        print("⚠ 若服号明显不是 X3 的,说明 gameId 取错了(1090 vs 1133 之争),见脚本顶部注释。")


def cmd_server_groups(args):
    show_resp(ark(args.env, R_SERVER_GROUPS, method="GET"), f"{args.env} 服分组")


def cmd_current(args):
    r = ark(args.env, R_CURRENT, method="GET")
    show_resp(r, f"{args.env} 当前维护单")
    mid = (r.get("data") or {}).get("id") if isinstance(r.get("data"), dict) else r.get("data")
    if mid:
        print(f"\n当前维护单 id = {mid}(可用 `show --id {mid}` 看详情)")


def cmd_history(args):
    show_resp(ark(args.env, R_HISTORY, method="GET"), f"{args.env} 维护历史")


def cmd_show(args):
    det = ark(args.env, R_DETAIL, method="GET", path_args={"id": args.id})
    if getattr(args, "brief", False):
        o = det.get("data") or {}
        hm = lambda ms: time.strftime("%m-%d %H:%M:%S", time.localtime(ms / 1000)) if ms else "-"
        print(f"维护单 {args.id}  status={o.get('status')}  autoException={o.get('autoException')}"
              f"  当前批={o.get('currBatchId')} {_fmt_status(o.get('currBatchStatus'))}")
        if o.get("autoException"):
            print(f"  异常:{o.get('autoExceptionDetail')}")
        for b in o.get("batches") or []:
            print(f"  第 {b.get('batchNumber')} 批  {_fmt_status(b.get('status')):<12} 停服 {hm(b.get('stopTime'))}"
                  f"  放服 {hm(b.get('servingTime'))}  {len(b.get('batchServers') or [])} 个 service")
        return
    proc = ark(args.env, R_PROCESS, method="GET", path_args={"id": args.id})
    if getattr(args, "json", False):
        print(json.dumps({"detail": mask_secrets(det.get("data")), "process": mask_secrets(proc.get("data"))},
                         ensure_ascii=False))
        return
    show_resp(det, f"维护单 {args.id}")
    show_resp(proc, f"维护单 {args.id} 进度")


def _progress_once(env, mid):
    """取维护单详情。**进度判据在这里,不在 /maintain/{id}/process。**

    2026-09-23 beta 实测澄清(踩过坑,别再搞混):
      - GET /maintain/{id}/process      → 维护单级**操作日志数组**
                                          [{status, operatorName, operateTime}],
                                          其 status 是另一套枚举(观察到 1/6/8),
                                          **不是 MaintainBatchStatus**
      - GET /maintain/batch/{id}/process→ 已结束的单返回 null,用不上
      - GET /maintain/{id}              → 顶层 currBatchId/currBatchStatus/
                                          currBatchNextStatus(**进行中才有值**)
                                          + batches[].status = MaintainBatchStatus ✅
    """
    return ark(env, R_DETAIL, method="GET", path_args={"id": mid})


def _fmt_status(st):
    """渲染 MaintainBatchStatus。仅用于**批次级** status(batches[].status /
    currBatchStatus),不要拿去翻译维护单级 status 或 /process 的操作日志 status ——
    那是另外两套枚举(2026-09-23 实测踩过)。"""
    if st is None:
        return "—"
    name = BATCH_STATUS.get(st, "未知状态")
    if st in BATCH_ORDER:
        return f"{st} {name}(批次内第 {BATCH_ORDER.index(st) + 1}/{len(BATCH_ORDER)} 步)"
    return f"{st} {name}"


def _fmt_progress(data):
    """把维护单详情渲染成一行进度 + 每批状态。返回 (文本, 是否全批 END)。"""
    if not isinstance(data, dict):
        return f"返回结构异常: {str(data)[:120]}", False
    batches = data.get("batches") or []
    cur_st = data.get("currBatchStatus")
    nxt_st = data.get("currBatchNextStatus")

    head = f"维护单 status={data.get('status')}"
    if data.get("autoException"):
        head += f"  🔴 自动流程异常:{data.get('autoExceptionDetail') or '(无详情)'}"
    if data.get("currBatchId"):
        head += f"  当前批次={data.get('currBatchId')}"
    if cur_st is not None:
        head += f"  当前步={_fmt_status(cur_st)}"
    if nxt_st is not None:
        head += f"  下一步={BATCH_STATUS.get(nxt_st, nxt_st)}"

    lines = [head]
    done = 0
    for b in batches:
        st = b.get("status")
        if st == BATCH_TERMINAL:
            done += 1
        n_srv = len(b.get("batchServers") or [])
        lines.append(f"    批 {b.get('batchNumber')}(id={b.get('id')}, {n_srv} 个service): "
                     f"{_fmt_status(st)}")
    all_done = bool(batches) and done == len(batches)
    if batches:
        lines.append(f"    → {done}/{len(batches)} 批已 END")
    return "\n".join(lines), all_done


def cmd_process(args):
    """轮询维护单进度。终态 = **所有批次** status 到 MaintainBatchStatus.END(10)。"""
    deadline = time.time() + args.timeout
    last = None
    while True:
        data = _progress_once(args.env, args.id).get("data")
        text, all_done = _fmt_progress(data)
        if text != last:
            print(f"[{time.strftime('%H:%M:%S')}] {text}")
            last = text
        if all_done:
            print(f"\n✔ 全部批次已到 END({BATCH_TERMINAL})。")
            print("  ⚠ END 只代表 iGame 编排跑完,**不代表服起得来** —— 仍要 verify 查日志。")
            return
        if time.time() > deadline:
            print(f"\n⏱ 轮询超时({args.timeout}s)仍未全批 END。未到终态 ≠ 失败 —— "
                  f"手动模式本来就要人点 next;自动模式可能卡在异常等人处理(看钉钉通知)。")
            return
        time.sleep(args.interval)


# ---------------- serving-time / interrupt ----------------


def _need_submit(env, args):
    s = state_get(env, "submit") or {}
    if s.get("id"):
        return s
    if _force_ok(args, f"{env} 无已登记的维护单"):
        return s
    gate_die(
        f"{env} 没有本流程创建的维护单",
        ["state 里没有 submit 记录"],
        [
            f"先 run 提交,或用 `current --env {env}` 查到已存在的维护单 id 后加 --id 显式指定",
        ],
    )


def cmd_serving_time(args):
    if not args.time:
        die("--time 必填(预计放服时间,格式以 iGame 实际接受的为准)")
    body = {"serverids": args.servers or "", "releaseTime": args.time}
    print(f"POST {IGAME_GATEWAY[args.env]}/ark{R_SERVING_TIME}")
    print(json.dumps(body, ensure_ascii=False))
    print("\n⚠ 改预计放服时间会**再踢一次人**:已通过白名单进服的人会被重踢"
          "(P2 侧同一实现的实测结论,X3 待验证)。")
    if not need_apply(args, "修改预计放服时间"):
        return
    show_resp(ark(args.env, R_SERVING_TIME, body=body), "改时间结果")


def _interrupt_window(o):
    """维护单详情 → ("before" | "after" | "forbidden", 当前批次状态, 当前批次)。

    以当前批次的 status 判定;全批 END 视为 after。未知状态(如 16 迁服)一律 forbidden。
    """
    batches = (o or {}).get("batches") or []
    cur_id = (o or {}).get("currBatchId")
    batch = next((b for b in batches if str(b.get("id")) == str(cur_id)), None)
    if batch is None:
        batch = next((b for b in batches if b.get("status") != BATCH_TERMINAL), batches[-1] if batches else {})
    st = (o or {}).get("currBatchStatus")
    if st is None:
        st = batch.get("status")
    if batches and all(b.get("status") == BATCH_TERMINAL for b in batches):
        return "after", st, batch
    if st in INTERRUPT_BEFORE_STOP:
        return "before", st, batch
    if st in INTERRUPT_AFTER_START:
        return "after", st, batch
    return "forbidden", st, batch


def _interrupt_scope(o, cur):
    """启服后中断前要看的批次 → (已启服批次, 仍在停服→启服之间的批次)。

    中断不回滚,所以不能只验当前批次:前序批次有 service 没起来、iGame 仍推进到当前批次时,
    只验当前批次会放行,没起的服一直停着。当前批次按 currBatchStatus 已判为启服后,一律算已启服。
    """
    cur_id = str(cur.get("id"))
    started, unsafe = [], []
    for b in (o or {}).get("batches") or []:
        st = b.get("status")
        if str(b.get("id")) == cur_id or st in INTERRUPT_AFTER_START:
            started.append(b)
        elif st not in INTERRUPT_BEFORE_STOP:
            unsafe.append(b)
    started.sort(key=lambda b: b.get("batchNumber") or 0)
    return started, unsafe


def cmd_interrupt(args):
    reason = (getattr(args, "reason", "") or "").strip()
    if not reason:
        die("--reason 必填:为什么中断(iGame 接口必填,也会留在维护单记录里)")
    mid = args.id or _need_submit(args.env, args).get("id")
    o = ark(args.env, R_DETAIL, method="GET", path_args={"id": mid}).get("data") or {}
    verdict, st, batch = _interrupt_window(o)
    print(f"维护单 {mid}:当前批次状态={_fmt_status(st)}")

    if verdict == "forbidden":
        if not _force_ok(args, f"停服→启服窗口内中断维护单 {mid}(批次状态 {st})"):
            gate_die(
                "现在不能中断:当前批次处于「停服 → 启动服务器」之间",
                [f"批次状态={_fmt_status(st)}。此时中断不回滚,服会停着不起,只能人工救服"],
                ["等平台走到「测试」之后(启服完成)再中断,或在停服之前中断",
                 "步骤卡住不是中断的理由:去 iGame 页面点「继续 / 重试」",
                 f"看进度:deploy_cli.py process --env {args.env} --id {mid}"],
            )
    elif verdict == "after":
        started, unsafe = _interrupt_scope(o, batch)
        if unsafe and not _force_ok(args, f"有批次在停服→启服之间时中断维护单 {mid}"):
            gate_die(
                "现在不能中断:还有批次处于「停服 → 启动服务器」之间",
                [f"第 {b.get('batchNumber')} 批状态={_fmt_status(b.get('status'))}" for b in unsafe]
                + ["此时中断不回滚,这些服会停着不起,只能人工救服"],
                ["等这些批次走到「测试」之后(启服完成)再中断",
                 f"看进度:deploy_cli.py process --env {args.env} --id {mid}"],
            )
        print("  iGame 已过「启动服务器」,再用 Loki 逐 service 确认本单所有已启服批次都起来了:")
        ok_all, lines = True, []
        for b in started:
            recs = [{"id": x.get("serverId") or x.get("id"), "typeName": x.get("serverTypeName") or x.get("typeName")}
                    for x in (b.get("batchServers") or [])]
            if not recs:
                ok_all = False
                lines.append(f"  ✗ 第 {b.get('batchNumber')} 批没有 batchServers,无法逐 service 验活")
                continue
            since = (b.get("stopTime") or o.get("firstBatchStopTime") or time.time() * 1000) / 1000
            # 中断门禁只认 Loki Start Success:kadmin「容器在跑」不等于服起来了,判错会在停服→启服之间中断
            ok, ls = pipeline.verify_services(sys.modules["deploy_cli"], args.env, recs, since, grace=0,
                                              allow_kadmin=False)
            ok_all &= ok
            lines += [f"  第 {b.get('batchNumber')} 批:"] + ls
        if not started:
            ok_all, lines = False, ["  ✗ 维护单里没有 batchServers,无法逐 service 验活"]
        for ln in lines:
            print(ln)
        if not ok_all and not _force_ok(args, f"启服未全部验活即中断维护单 {mid}"):
            gate_die(
                "现在不能中断:iGame 说启服完成,但 Loki 没看到每个 service 都起来",
                ["中断后不回滚,没起来的服会一直停着"],
                [f"逐服定位:deploy_cli.py verify --env {args.env} --server <服号>",
                 "确认服都起来后再中断;或去 iGame 页面「继续 / 重试」"],
            )
        print("  ✔ 启服已成功,可中断")
    else:
        print("  ✔ 尚未停服,可中断")

    path_args = {"id": mid, "reason": urllib.parse.quote(reason, safe="")}
    path = R_INTERRUPT.replace("{id}", str(mid)).replace("{reason}", path_args["reason"])
    print(f"POST {IGAME_GATEWAY[args.env]}/ark{path}  body={json.dumps({'reason': reason}, ensure_ascii=False)}")
    print("⚠ 中断不回滚:已执行的步骤不做任何处理,只记录中断状态。")
    if not need_apply(args, f"中断维护单 {mid}"):
        return
    show_resp(ark(args.env, R_INTERRUPT, body={"reason": reason}, path_args=path_args), "中断结果")


# ---------------- state / check-env ----------------


def cmd_state(args):
    env = args.env
    st = load_state().get(env) or {}
    s = st.get("submit")

    print(f"=== x3-svr-deploy 状态({env})===")
    print(f"状态文件:{STATE_FILE}")
    print()
    if s:
        print(f"最近 run 提交的维护单  id={s.get('id')}  tag={s.get('tag')}  {_ago(s.get('ts'))}")
        print(f"  ▶ 跟进度:process --env {env} --id {s.get('id')}")
    else:
        print("最近 run 提交的维护单  无")

    r = rounds._active(env)
    if r and not rounds._settle(env, r):
        nxt = rounds._next_phase(env, r)
        print(f"\n轮次 {r.get('id')}  tag={r.get('tag')}  {_ago(r.get('started'))}  下一阶段={nxt or '收尾验活'}")
        bl = rounds._phase_blockers(env, nxt) if nxt else []
        if not nxt:
            print(f"  ✗ 六步已全 END,{','.join(rounds._unverified(env, r))} 未验活 → round verify-phase --env {env}")
        elif bl:
            print(f"  ✗ 现在不能发 {nxt}({rounds.PHASE_NAME[nxt]}):")
            for why, hint in bl:
                print(f"     - {why} → {hint}")
        else:
            print(f"  ✔ 可以发 {nxt}({rounds.PHASE_NAME[nxt]}):run --env {env} --tag {r.get('tag')} --servers ...(自动作为 {nxt})")
        print(f"  ▶ 全貌:round status --env {env};该 env 只做本轮的事,无关的单先 round abort")
    else:
        print("\n轮次  无进行中的(单张维护单直接 run;六步发版先 round start;历史 round history)")

    fz = build_gate.frozen_for(env)
    if fz.get("rebuild_pending"):
        print(f"\n构建冻结  {fz.get('wf_name')} 自动触发已恢复,但冻结期间被拦的构建还没补上:"
              f"build thaw --env {env} --apply 重试")
    elif fz:
        b = fz.get("build") or {}
        print(f"\n构建冻结  {fz.get('wf_name')} 自动触发关闭({'本次部署负责恢复' if fz.get('by_us') else '冻结前就是关的'})  {_ago(fz.get('ts'))}"
              f"  确认的 {fz.get('tag')} = {('构建 %s commit %s' % (b.get('hid'), (b.get('commit') or '')[:12])) if b else '未确认(freeze 没收尾)'}")
        print(f"  ▶ 实时状态:build status --env {env};部署完成会自动恢复,放弃部署时 build thaw --env {env} --apply")

    an = st.get("analysis")
    if an:
        print(f"\n改动分析  {an['base'][:9]}..{an['head'][:9]}  {analyze.NAME[an['verdict']]}  {_ago(an.get('ts'))}"
              + (f"  —— {';'.join(an.get('stop_reasons') or [])}" if an.get("stop_reasons") else ""))
    dep = st.get("deployed")
    if dep:
        print(f"线上版本  {(dep.get('commit') or '未知')[:9]}  维护单 {dep.get('mids')}  "
              f"{'全服(六步)' if dep.get('full') else '单张部署'}  {_ago(dep.get('ts'))}")
    ob = st.get("observe")
    if ob:
        print(f"部署后监控  {ob.get('result')}" + (f" @ {ob.get('checkpoint')} 分钟" if ob.get("checkpoint") else "")
              + f"  {_ago(ob.get('ts'))}  ▶ 补跑:observe --env {env}")
    pending = [x for x in st.get("notices") or [] if not x.get("ok") and not x.get("resent_ts")]
    if pending:
        print(f"钉钉通知  {len(pending)} 条待补(最近:{pending[-1]['title']})▶ notice --env {env} --resend --apply")

    # 收尾复盘的输入:_force_log 是顶层累计,按 env 和最近一次部署的时间范围截取;没带 env 的旧记录分不清,照列
    lst = rounds._rounds(env)
    last = lst[-1] if lst else {}
    now = int(time.time())
    if last and not (s and s.get("ts", 0) > (last.get("ended") or now)):
        scope, since = f"轮次 {last.get('id')}({last.get('status')})", last.get("started") or 0
        ln = last.get("canary_log_note") or ""
        notes = [ln] if ln.startswith("人工:") else []  # --accept-errors 已进 _force_log
    elif s:
        # run 的 --force 在提交前留痕(dry-run 带 --force 也会),往前留 1h
        scope, since, notes = f"维护单 {s.get('id')}", max(last.get("ended") or 0, s.get("ts", 0) - 3600), []
    else:
        return
    when = lambda ts: time.strftime("%m-%d %H:%M", time.localtime(ts))
    forces = [e for e in load_state().get("_force_log") or []
              if e.get("ts", 0) >= since and e.get("env", env) == env]
    print(f"\n人工放行({scope},自 {when(since)} 起;收尾复盘看这里)")
    for e in forces:
        print(f"  --force/人工确认  {when(e['ts'])}  {e.get('what')} —— {e.get('reason')}")
    for n in notes:
        print(f"  验证服日志        {n}")
    if not forces and not notes:
        print("  无:没有 --force、人工确认 missing、日志人工放行")


def _shell_ok(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=15)
        return r.returncode == 0
    except Exception:
        return False


def cmd_check_env(args):
    env = args.env
    missing, present = [], []

    for key in (f"X3_IGAME_TOKEN_{env.upper()}", f"X3_IGAME_CLIENTID_{env.upper()}"):
        v = os.environ.get(key, "").strip()
        if v:
            present.append((key, v[:6] + "***" + v[-4:] if len(v) > 12 else "***"))
        else:
            missing.append(key)

    print(f"=== check-env({env})===")
    print(f"仓库根:   {REPO_ROOT or '未找到(会退回 ~ 存状态)'}")
    print(f".env:     {ENV_FILE if ENV_FILE and ENV_FILE.exists() else '不存在'}")
    print(f"网关:     {IGAME_GATEWAY[env]}")
    print(f"gameId:   {GAME_ID}" + ("  (默认值,见脚本顶部 1090/1133 说明)" if GAME_ID == "1090" else "  (来自 X3_IGAME_GAMEID)"))
    print()
    for k, masked in present:
        print(f"  ✔ {k} = {masked}")
    for k in missing:
        print(f"  ✗ {k} 缺失")

    print()
    print(f"  {'✔' if _shell_ok(['curl', '--version']) else '✗'} curl")
    # 只看「有没有」会误报 PASS:2026-10-29 gold check-env PASS,freeze --apply 却因「剩不到 12 小时」exit 4
    kprob = build_gate.token_problem()
    print(f"  {'⚠' if kprob else '✔'} X3_KADMIN_WEB_TOKEN"
          + (f":{kprob}" if kprob else "(kadmin 前端登录态;build freeze / 恢复开关自动触发要用)"))
    if kprob:
        print("     ▶ 续期:python <x3-svr-hotfix>/scripts/hotfix_cli.py refresh-kadmin-token(只影响 master 部署的冻结 / 恢复)")
    print("  以上只查凭据是否存在及 token 剩余有效期,不联网验证读写权限:"
          "构建查询用 build status 验,开关权限以实际 freeze / thaw 后回读为准")

    if missing:
        print(f"\n[missing] 请补到仓库根 .env(不要写进脚本,不要提交):")
        print(f"  token:    登录 {IGAME_LOGIN_URL[env]} → F12 Console → localStorage.getItem('ark_token')")
        print(f"  clientId: F12 Network 任意请求 Header 里的 clientid 字段")
        print(f"  ⚠ 两者必须同一浏览器会话;gold 的必须单独取(dev/beta token 打 gold 网关 401)")
        sys.exit(2)

    print("\nresult: PASS" + ("(有 WARN:见上方 ⚠,部署 master 前先处理)" if kprob else ""))


# ---------------- main ----------------


def build_parser():
    p = argparse.ArgumentParser(
        prog="deploy_cli.py",
        description="X3 通过 iGame 维护窗口发起服务端部署(只管发版停服通道,热更走 x3-svr-hotfix)",
    )
    sub = p.add_subparsers(dest="cmd")

    def add(name, help_, *, env=True, apply_=False, force=False):
        q = sub.add_parser(name, help=help_)
        if env:
            q.add_argument("--env", choices=("dev", "beta", "gold"), default="beta")
        if apply_:
            q.add_argument("--apply", action="store_true", help="真正发送请求(不加则 dry-run)")
        if force:
            q.add_argument("--force", action="store_true", help="越过流程门禁")
            q.add_argument("--force-reason", default="", help="越过门禁的理由(必填)")
        return q

    add("check-env", "自检凭据与工具链")
    add("state", "查当前进度与下一步能不能跑")
    add("servers", "可维护服列表(只读)")
    add("server-groups", "服分组(只读)")
    add("current", "当前进行中的维护单(只读)")
    add("history", "历史维护单(只读)")

    q = add("show", "维护单详情 + 进度(只读)")
    q.add_argument("--id", required=True)
    q.add_argument("--json", action="store_true", help="输出合法 JSON(完整、不截断;敏感字段照样打码)")
    q.add_argument("--brief", action="store_true", help="只看单级状态与逐批状态")

    q = add("process", "轮询维护单进度(只读)")
    q.add_argument("--id", required=True)
    q.add_argument("--interval", type=int, default=15)
    q.add_argument("--timeout", type=int, default=1800)

    q = add("serving-time", "改预计放服时间 ⚠ 会再踢一次人", apply_=True)
    q.add_argument("--servers", help="逗号分隔服号")
    q.add_argument("--time", help="预计放服时间")

    q = add("interrupt", "中断维护单 ⚠ 只允许在停服之前或启服成功之后;不回滚", apply_=True, force=True)
    q.add_argument("--id")
    q.add_argument("--reason", default="", help="中断原因(必填;iGame 接口要求)")

    # 独立模块(各自 register 子命令并导出 COMMANDS):
    #   pipeline.py  run / recover                       提交维护单 + 只读盯盘 + 逐 service 验活
    #   rounds.py    round / pick-canary / split-kvkmap  X3 六步轮次与服号归并
    #   verify.py    verify                              Loki 重启锚点 + error 扫描
    #   build_gate.py build                              kadmin 构建工作流冻结 / 解冻
    #   analyze.py   analyze                             部署前改动分析(需停服 / 可热更)
    #   notice.py    notice                              钉钉通知记录与补发
    #   observe.py   observe                             部署后监控补跑
    pipeline.register(sub, add)
    build_gate.register(sub, add)
    rounds.register(sub, add)
    verify.register(sub, add)
    analyze.register(sub, add)
    notice.register(sub, add)
    observe.register(sub, add)
    record.register(sub, add)
    watchdog.register(sub, add)
    kadmin.register(sub, add)
    auto.register(sub, add)
    return p


def main():
    p = build_parser()
    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        return 0

    fn = {
        "check-env": cmd_check_env,
        "state": cmd_state,
        "servers": cmd_servers,
        "server-groups": cmd_server_groups,
        "current": cmd_current,
        "history": cmd_history,
        "show": cmd_show,
        "process": cmd_process,
        "serving-time": cmd_serving_time,
        "interrupt": cmd_interrupt,
        **pipeline.COMMANDS,
        **build_gate.COMMANDS,
        **rounds.COMMANDS,
        **verify.COMMANDS,
        **analyze.COMMANDS,
        **notice.COMMANDS,
        **observe.COMMANDS,
        **record.COMMANDS,
        **watchdog.COMMANDS,
        **kadmin.COMMANDS,
        **auto.COMMANDS,
    }[args.cmd]
    return fn(args) or 0


if __name__ == "__main__":
    raise SystemExit(main())
