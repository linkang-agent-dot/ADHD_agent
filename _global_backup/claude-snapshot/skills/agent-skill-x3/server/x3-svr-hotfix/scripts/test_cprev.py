"""C_prev 推导 / 范围偏差 / tag 漂移单元测试(2026-09-24 gold 复盘 P1、P7):全部离线 stub。

构建与部署时刻取自当天实测(UTC):
  393824 6a818c1716ae 10:30:37 → 10:46:13 success   ← 真实 C_prev
  118 个 PlayService LastDeployTime 10:50 ~ 11:29
  393860 08ddd421dc4e 12:00 开始
  393916 c1e26f78faf4 13:58 开始                     ← 当天误选的 C_prev

  C1 c-prev:部署前最后一个完成的 success 构建 = 6a818c17
  C2 c-prev:有服部署在另一个构建之后 → CHECK exit 2;少数服跑更老构建时另给 MAIN_BASE_OLDEST(超窗口为 UNKNOWN)
  C2d c-prev:审核服(gold 默认 9998,Map 审核服 9999)不参与版本不一致 CHECK / MAIN_BASE_OLDEST / cprev_exclude,只出 [note]
  C2e 同上,--type MapService 时 9999 被忽略;普通 Map 服偏离照旧报 CHECK + MAIN_BASE_OLDEST(防审核服名单被改回只含 9998)
  C3 c-prev:部署后有全服热更(plan 历史)→ 取该轮 head;MAIN_BASE 仍为部署 commit(主程序集只随部署换)
  C4 c-prev:部署后 Loki 有 reload 但无 plan 历史 → UNKNOWN exit 2
  C5 试水 verify 实际载入 > plan → EXTRA/FAIL;amend 补登记后重验 PASS 且进度保留
  C6 amend:全服已做 → 拒绝;缺 --amend-reason → 拒绝
  C7 release:tag 最新 success ≠ plan.head → 提交前拒绝;释放期间 tag 被覆盖 → 门禁拦
  C8 note-reload(2026-10-16 复盘):未登记 md5 的 CHECK 给出登记命令;登记后全服之前的 reload 视为已解释,
     全服之后的视为偏离服(CHECK,不再把 C_prev 打成 UNKNOWN)
  C9 c-prev 偏离服全集落 state.cprev_exclude(>10 台不被 CHECK 行前 10 截断),canary 据此自动排除
  C10 c-prev → plan 开新一轮 → canary 仍排除(2026-10-21 gold:plan 清掉名单,canary 推荐了偏离服 2300)
  C11 c-prev 主组部署早于回看窗口 → 自动翻倍 --limit 重试(有上限;历史不足时不空转)
  C12 c-prev 部署后有他人(其他机器)做的全服 reload → 从 GM 记录 + C 源(md5-info)反查 C_prev,不再直接 UNKNOWN
  C13 c-prev --type MapService 的偏离名单落 cprev_exclude_by_type,不覆盖 Play 的 cprev_exclude(2026-10-28 gold)
  C14 Map / Kvk / Center 的他人全服 reload 同样走 GM 记录 + C 源反查,比对 md5-info 里对应程序集;Map 与 Kvk 的 reload 互不串
"""
import argparse
import contextlib
import io
import json
import sys
import tempfile
import time
from pathlib import Path

import hotfix_cli as h

TMP = Path(tempfile.gettempdir()) / "_x3_cprev_test_state.json"
h.STATE_FILE = TMP
h.BG.FREEZE_FILE = Path(tempfile.gettempdir()) / "_x3_cprev_test_freeze.json"
_SAVED = {k: getattr(h, k) for k in ("query_apps", "_build_history", "loki_query", "ka_post",
                                      "_enforce_build_freeze", "_gm_reload_records", "_task_log_fetch",
                                      "query_login_activity", "query_register_activity")}
# 一新一老选服:默认 2770 是新服(正在进新号),其余为老服;本文件的用例只管 c-prev 排除逻辑
h.query_register_activity = lambda env, window="1h", at=None: {"2770": 50}
_SAVED_SLEEP = time.sleep
time.sleep = lambda s: None
allok = True

_NOW_ANCHOR = int(time.time())
# fixture 时刻表沿用 2026-09-23 实测的 intraday 相对布局,整体平移到 2 天前:
# c-prev 生产逻辑对"部署超过 14 天"跳过 Loki 扫描直接 CHECK,写死日期会随日历过期全红。
_DAY = (_NOW_ANCHOR - 2 * 86400) // 86400 * 86400  # 两天前 UTC 零点


def U(hh, mm, ss=0):
    return _DAY + hh * 3600 + mm * 60 + ss


def setstate(d):
    TMP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def getstate():
    return json.loads(TMP.read_text(encoding="utf-8"))


def check(title, ok, detail=""):
    global allok
    allok &= bool(ok)
    print(("  [PASS] " if ok else "  [FAIL] ") + title + ("" if ok else "  " + detail))


def run(fn, ns):
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf):
        try:
            fn(ns)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


BUILDS = [
    {"hid": 393916, "status": "success", "target": "master", "commit": "c1e26f78faf4", "created": U(13, 58), "finished": U(14, 15)},
    {"hid": 393860, "status": "success", "target": "master", "commit": "08ddd421dc4e", "created": U(12, 0), "finished": U(12, 20)},
    {"hid": 393830, "status": "failure", "target": "master", "commit": "deadbeef0000", "created": U(10, 40), "finished": U(10, 48)},
    {"hid": 393824, "status": "success", "target": "master", "commit": "6a818c1716ae", "created": U(10, 30, 37), "finished": U(10, 46, 13)},
    {"hid": 393800, "status": "success", "target": "master", "commit": "0ld0ld0ld0ld", "created": U(8, 0), "finished": U(8, 15)},
]


def mkapps(extra=()):
    apps = []
    for i in range(118):
        apps.append({"server_id": str(1000 + i * 10), "type": "PlayService", "status": "Run",
                     "host": f"h{i % 34}", "deploy_ts": U(10, 50) + i * 20})
    for sid, ts in extra:
        apps.append({"server_id": sid, "type": "PlayService", "status": "Run", "host": "hx", "deploy_ts": ts})
    return apps


def tlog(md5_by_hid):
    """task-log 构建日志 stub:按 historyId 吐 md5-info 行(格式照 steps-3-4 实测样例)。"""
    def _f(hid, task_index=0, timeout=150):
        logs = [{"log": "build start"}]
        if hid in md5_by_hid:
            logs.append({"log": f'[md5-info] GameServer.Hotfix   {{"script_md5": "{md5_by_hid[hid]}", "n": 1}}'})
        return "wf", 9, 1, logs, 0
    return _f


cns = argparse.Namespace(env="gold", type="PlayService", limit=100, no_loki=False)
try:
    print("=== C1~C4) c-prev ===")
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": []
    h._build_history = lambda limit=100: list(BUILDS)
    h.loki_query = lambda *a, **k: []
    setstate({})
    h.query_apps = lambda env: mkapps()
    code, out = run(h.cmd_c_prev, cns)
    check("C1 C_prev=6a818c1716ae(部署前最后完成的 success)", code is None and "C_prev=6a818c1716ae" in out, out[-500:])
    check("C1 不选部署后才开始的 393916", "C_prev=c1e26f78" not in out)
    check("C1 无部署后热更时 MAIN_BASE = C_prev", "MAIN_BASE=6a818c1716ae" in out, out[-500:])

    h.query_apps = lambda env: mkapps([("2990", U(12, 30))])
    code, out = run(h.cmd_c_prev, cns)
    check("C2 有服部署在 393860 之后 → CHECK exit 2", code == 2 and "08ddd421" in out and "2990" in out, out[-500:])
    check("C2 少数组比主组新 → 不输出 MAIN_BASE_OLDEST(主组已是最老)", "MAIN_BASE_OLDEST" not in out, out[-500:])

    h.query_apps = lambda env: mkapps([("2980", U(9, 0))])
    code, out = run(h.cmd_c_prev, cns)
    check("C2b 少数服跑更老构建 → MAIN_BASE 仍为主组,MAIN_BASE_OLDEST=该老构建",
          code == 2 and "MAIN_BASE=6a818c1716ae" in out and "MAIN_BASE_OLDEST=0ld0ld0ld0ld" in out, out[-600:])

    h.query_apps = lambda env: mkapps([("2970", U(7, 0))])
    code, out = run(h.cmd_c_prev, cns)
    check("C2c 少数服部署早于回看窗口 → MAIN_BASE_OLDEST=UNKNOWN",
          code == 2 and "MAIN_BASE_OLDEST=UNKNOWN" in out, out[-600:])

    # 审核服 GM 拒绝 reload、不参与热更;它随发版部署但部署时刻常与主组不同,版本天然不一致:只有它偏离(更老构建 / 窗口外)时不报 CHECK、不出 MAIN_BASE_OLDEST、exit 0、不进 cprev_exclude
    for ts, tag in ((U(9, 0), "更老构建"), (U(7, 0), "早于回看窗口")):
        setstate({})
        h.query_apps = lambda env, ts=ts: mkapps([("9998", ts)])
        code, out = run(h.cmd_c_prev, cns)
        check(f"C2d 只有审核服 9998 偏离({tag})→ exit 0、无 CHECK、无 MAIN_BASE_OLDEST",
              code is None and "[CHECK]" not in out and "MAIN_BASE_OLDEST" not in out and "MAIN_BASE=6a818c1716ae" in out,
              out[-600:])
        check(f"C2d 审核服({tag})输出 [note] 一行并落 state 时不进 cprev_exclude",
              "[note] 审核服 9998 部署版本" in out and "不参与热更,已忽略" in out
              and "9998" not in ((getstate().get("gold") or {}).get("cprev_exclude") or {}).get("servers", []) and "cprev_exclude=0" in out,
              out[-600:])
    h.query_apps = lambda env: mkapps([("9998", U(9, 0)), ("2980", U(9, 0))])
    code, out = run(h.cmd_c_prev, cns)
    check("C2d 审核服与普通服同时偏离 → 只按普通服报(1 个服 / 不含 9998)",
          code == 2 and "1 个服跑的不是" in out and "(2980)" in out, out[-600:])

    # C2e:Map 审核服 9999(AUDIT_SERVERS_DEFAULT 的第二项)
    mns = argparse.Namespace(env="gold", type="MapService", limit=100, no_loki=False)

    def mkmap(extra=()):
        apps = [{"server_id": str(1001 + i * 10), "type": "MapService", "status": "Run",
                 "host": f"h{i % 34}", "deploy_ts": U(10, 50) + i * 20} for i in range(118)]
        apps += [{"server_id": sid, "type": "MapService", "status": "Run", "host": "hx", "deploy_ts": ts}
                 for sid, ts in extra]
        return apps

    setstate({})
    h.query_apps = lambda env: mkmap([("9999", U(9, 0))])
    code, out = run(h.cmd_c_prev, mns)
    check("C2e 只有 Map 审核服 9999 偏离 → exit 0、无 CHECK、无 MAIN_BASE_OLDEST、cprev_exclude=0、出 [note]",
          code is None and "[CHECK]" not in out and "MAIN_BASE_OLDEST" not in out and "cprev_exclude=0" in out
          and "[note] 审核服 9999 部署版本" in out, out[-600:])
    setstate({})
    h.query_apps = lambda env: mkmap([("2999", U(9, 0))])
    code, out = run(h.cmd_c_prev, mns)
    check("C2e 对照:普通 Map 服 2999 偏离 → 仍 exit 2、报 CHECK(2999)、MAIN_BASE_OLDEST=该老构建",
          code == 2 and "1 个服跑的不是" in out and "(2999)" in out and "MAIN_BASE_OLDEST=0ld0ld0ld0ld" in out,
          out[-600:])

    # C2f:Play 的 c-prev 末尾给各服务版本对照。Center 落后于 Play 只打 [note],不进 CHECK、不改 exit code
    # (铁律 6:默认只热更 Play,每轮 Play-only 热更后 Center/Map 都会落后,报 CHECK 就是每轮假警报)
    A1f = "a1" * 16
    play_hist = {"env": "gold", "service_type": "PlayService", "base": "6a818c1716ae", "head": "08ddd421dc4e",
                 "allserver_ts": U(15, 0), "md5": A1f}
    center_app = {"server_id": "61", "type": "CenterService", "status": "Run", "host": "gs005",
                  "deploy_ts": U(10, 50)}

    def loki_by_module(center_rows=()):
        def _q(env, q, start, end, limit=500):
            if "CenterService" in q:
                return list(center_rows)
            if "PlayService" in q:
                return [(U(15, 1) * 10**9, {"serverid": "1000"},
                         f"** Reload Start scriptMd5={A1f} reloadTest=False")]
            return []
        return _q

    h.query_apps = lambda env: mkapps() + [center_app]
    h.loki_query = loki_by_module()
    setstate({"_plan_history": [play_hist]})
    code, out = run(h.cmd_c_prev, cns)
    check("C2f Play 热更过而 Center 没动 → 版本对照标出落后,仍 exit 0、无 [CHECK]",
          code is None and "各服务版本对照" in out and "CenterService=6a818c1716ae" in out
          and "[note] CenterService 与 Play 的 C_prev 不一致" in out and "[CHECK]" not in out, out[-700:])
    setstate({"_plan_history": [play_hist,
                                dict(play_hist, service_type="CenterService", allserver_ts=U(15, 5), md5="c1" * 16)]})
    code, out = run(h.cmd_c_prev, cns)
    check("C2f Center 也登记过同一 head 的 reload → 不报落后",
          code is None and "CenterService=08ddd421dc4e" in out and "CenterService 与 Play" not in out, out[-700:])
    setstate({"_plan_history": [play_hist]})
    h.loki_query = loki_by_module([(U(16, 0) * 10**9, {"serverid": "61"},
                                    "** Reload Start scriptMd5=" + "c1" * 16 + " reloadTest=False")])
    code, out = run(h.cmd_c_prev, cns)
    check("C2f Center 部署后有本机没登记的 reload → 版本标 UNKNOWN(不猜),仍 exit 0",
          code is None and "CenterService=UNKNOWN" in out and "[CHECK]" not in out, out[-700:])
    h.loki_query = loki_by_module()
    code, out = run(h.cmd_c_prev, argparse.Namespace(env="gold", type="MapService", limit=100, no_loki=False))
    check("C2f --type MapService 的 c-prev 不附版本对照(对照只挂在 Play 上)", "各服务版本对照" not in out, out[-400:])
    h.loki_query = lambda *a, **k: []

    h.query_apps = lambda env: mkapps()
    setstate({"_plan_history": [
        {"env": "gold", "service_type": "PlayService", "base": "6a818c1716ae", "head": "08ddd421dc4e",
         "allserver_ts": U(15, 0), "md5": "a1" * 16},
        {"env": "gold", "service_type": "MapService", "base": "x", "head": "mapmapmap",
         "allserver_ts": U(16, 0), "md5": "m2"},
    ]})
    h.loki_query = lambda *a, **k: [(U(15, 1) * 10**9, {"serverid": "1000"}, "** Reload Start scriptMd5=" + "a1" * 16 + " reloadTest=False")]
    code, out = run(h.cmd_c_prev, cns)
    check("C3 部署后 Play 全服热更 → C_prev=该轮 head(忽略 Map 历史)", code is None and "C_prev=08ddd421dc4e" in out, out[-500:])
    check("C3 MAIN_BASE 仍是部署 commit,不随热更 head 前移", "MAIN_BASE=6a818c1716ae" in out, out[-500:])

    A1 = "a1" * 16
    hist1 = [{"env": "gold", "service_type": "PlayService", "base": "6a818c1716ae", "head": "08ddd421dc4e",
              "allserver_ts": U(15, 0), "md5": A1}]
    setstate({"_plan_history": hist1})
    h.loki_query = lambda *a, **k: [
        (U(15, 1) * 10**9, {"serverid": "1000"}, f"** Reload Start scriptMd5={A1} reloadTest=False"),
        (U(18, 0) * 10**9, {"serverid": "1010"}, f"** Reload Start scriptMd5={A1} reloadTest=False"),
    ]
    code, out = run(h.cmd_c_prev, cns)
    check("C3c 最后一次全服后又有同 md5 的 reload(纯配置试水后中止)→ UNKNOWN(按时间窗归因,不按 md5)",
          code == 2 and "C_prev=UNKNOWN" in out, out[-500:])

    setstate({"_plan_history": [dict(hist1[0], head=None)]})
    h.loki_query = lambda *a, **k: [(U(15, 1) * 10**9, {"serverid": "1000"}, f"** Reload Start scriptMd5={A1} reloadTest=False")]
    code, out = run(h.cmd_c_prev, cns)
    check("C3d 历史 head=None(显式登记未带 --head)→ UNKNOWN,不输出 --base None",
          code == 2 and "C_prev=UNKNOWN" in out and "--base None" not in out, out[-500:])
    h.loki_query = lambda *a, **k: [(U(15, 1) * 10**9, {"serverid": "1000"}, "** Reload Start scriptMd5=" + "a1" * 16 + " reloadTest=False")]

    setstate({"gold": {"plan": {"head": "af37c3e2759", "service_type": "PlayService"},
                       "allserver": {"ts": U(15, 0), "md5": "a1" * 16, "gm_id": 5567}}})
    code, out = run(h.cmd_c_prev, cns)
    check("C3b 无 _plan_history 时用当前 env 的 plan+allserver 兜底", code is None and "C_prev=af37c3e2759" in out, out[-500:])

    setstate({})
    code, out = run(h.cmd_c_prev, cns)
    check("C4 部署后有 reload 但无 plan 历史 → UNKNOWN exit 2", code == 2 and "C_prev=UNKNOWN" in out, out[-500:])
    check("C4 C_prev=UNKNOWN 时 MAIN_BASE 照样可用(部署 commit 不依赖热更历史)", "MAIN_BASE=6a818c1716ae" in out, out[-500:])

    print("\n=== C8) note-reload:人工 / 试水 reload 登记后 c-prev 能自解释 ===")
    C2 = "c2" * 16
    h.loki_query = lambda *a, **k: [
        (U(15, 1) * 10**9, {"serverid": "1000"}, f"** Reload Start scriptMd5={A1} reloadTest=False"),
        (U(14, 0) * 10**9, {"serverid": "2860"}, f"** Reload Start scriptMd5={C2} reloadTest=False"),
    ]
    setstate({"_plan_history": hist1})
    code, out = run(h.cmd_c_prev, cns)
    check("C8 未登记 md5 → UNKNOWN,且 CHECK 文案给出 note-reload 用法",
          code == 2 and "C_prev=UNKNOWN" in out and "note-reload --env gold --type PlayService --server 2860" in out
          and "不再判 UNKNOWN" in out, out[-600:])
    nns = argparse.Namespace(env="gold", server="2860", md5=C2, type="PlayService", reason="人工试服验证修复",
                             at=None)
    code, out = run(h.cmd_note_reload, nns)
    notes = getstate().get("_reload_notes") or []
    check("C8 note-reload 落 state", code is None and notes and notes[-1]["server"] == "2860"
          and notes[-1]["md5"] == C2 and notes[-1]["reason"] == "人工试服验证修复", str(notes))
    code, out = run(h.cmd_c_prev, cns)
    check("C8 登记后:全服之前的那次 reload 已解释 → C_prev 恢复为全服 head",
          code is None and "C_prev=08ddd421dc4e" in out, out[-600:])

    h.loki_query = lambda *a, **k: [
        (U(15, 1) * 10**9, {"serverid": "1000"}, f"** Reload Start scriptMd5={A1} reloadTest=False"),
        (U(18, 0) * 10**9, {"serverid": "2860"}, f"** Reload Start scriptMd5={C2} reloadTest=False"),
    ]
    code, out = run(h.cmd_c_prev, cns)
    check("C8 已登记但发生在最后一次全服之后 → 不判 UNKNOWN,按偏离服 CHECK(勿作试水服)",
          code == 2 and "C_prev=08ddd421dc4e" in out and "已登记" in out and "勿选作试水服" in out, out[-600:])
    code, _ = run(h.cmd_note_reload, argparse.Namespace(**dict(vars(nns), md5="xyz")))
    check("C8 md5 不是 32 位 hex → 拒绝", code not in (None, 0))
    code, _ = run(h.cmd_note_reload, argparse.Namespace(**dict(vars(nns), reason=" ")))
    check("C8 缺 --reason → 拒绝", code not in (None, 0))
    h.loki_query = lambda *a, **k: [(U(15, 1) * 10**9, {"serverid": "1000"}, "** Reload Start scriptMd5=" + "a1" * 16 + " reloadTest=False")]

    print("\n=== C9) c-prev 偏名单全量落 state.cprev_exclude(>10 台不被截断) ===")
    # 2026-10-16 gold:偏 44 台而 CHECK 只列 10 台,默认试水服 2300 在没列出的那些里
    DEV = [str(2900 + i) for i in range(14)]        # 部署版本不一致(跑 393860 之后的构建)
    LATE = ["2401", "2541", "2860"]                 # 已登记 reload 的偏服
    h.query_apps = lambda env: mkapps([(s, U(12, 30)) for s in DEV] + [("2800", U(10, 50))])
    h.loki_query = lambda *a, **k: [
        (U(15, 1) * 10**9, {"serverid": "1000"}, f"** Reload Start scriptMd5={A1} reloadTest=False"),
        *[(U(18, 0) * 10**9, {"serverid": s}, f"** Reload Start scriptMd5={C2} reloadTest=False") for s in LATE],
    ]
    setstate({"_plan_history": hist1, "_reload_notes": [
        {"env": "gold", "service_type": "PlayService", "server": s, "md5": C2, "reason": "人工试服", "ts": U(18, 0)}
        for s in LATE
    ]})
    code, out = run(h.cmd_c_prev, cns)
    rec = (getstate().get("gold") or {}).get("cprev_exclude") or {}
    check("C9 偏离服全集(14 部署不一致 + 3 已登记 reload)落 state,不是只落 CHECK 行那 10 个",
          code == 2 and set(rec.get("servers") or []) == set(DEV) | set(LATE), f"code={code} rec={rec}")
    check("C9 state 记录带 ts / type / c_prev,供 canary 判鲜度",
          rec.get("type") == "PlayService" and rec.get("c_prev") == "08ddd421dc4e" and rec.get("ts"), str(rec))
    check("C9 人读 CHECK 行仍截断,但写明总数与已落 state",
          "14 个服跑的不是" in out and "完整名单已落 state" in out and "cprev_exclude=17 个偏离服已落 state" in out
          and f"{DEV[10]}" not in out, out[-900:])
    h.query_apps = lambda env: mkapps()

    print("\n=== C10) c-prev → plan 开新一轮 → canary 仍排除(2026-10-21 gold) ===")
    h.query_apps = lambda env: mkapps([("2300", U(12, 30))])
    setstate({"_plan_history": hist1, "gold": {
        "plan": {"ts": 1, "base": "aaaa", "head": "bbbb", "tables": ["A.bytes"], "service_type": "PlayService"},
        "release": {"ts": 2, "status": "success"}}})
    code, out = run(h.cmd_c_prev, cns)
    pns = argparse.Namespace(env="gold", base=None, head="d2433f7339c3", repo=None, tables="B.bytes",
                             hotfix_changed=False, degraded_ack="", type="PlayService", note="",
                             amend_tables=None, amend_reason="")
    code, out = run(h.cmd_plan, pns)
    g = getstate()["gold"]
    check("C10 plan 改范围开新一轮:上一轮 release 清掉,cprev_exclude 保留",
          code is None and "release" not in g and "2300" in (g.get("cprev_exclude") or {}).get("servers", []),
          f"code={code} keys={sorted(g)}")
    code, out = run(h.cmd_plan, argparse.Namespace(**dict(vars(pns), degraded_ack="wss")))
    g = getstate()["gold"]
    check("C10 同范围重跑 plan(仅补 ack)同样保留 cprev_exclude",
          code is None and "2300" in (g.get("cprev_exclude") or {}).get("servers", []), f"keys={sorted(g)}")
    h.query_login_activity = lambda env, window="1h": {"2300": 200, "2580": 90, "2770": 80}
    code, out = run(h.cmd_canary, argparse.Namespace(env="gold", window="1h", threshold=50, server=None,
                                                     list=False, exclude=None))
    check("C10 canary 不推荐偏离服 2300(默认优先服分支也走排除)",
          code is None and "推荐试水服: 2300" not in out and "已按 c-prev 排除" in out, out[-400:])
    h.query_apps = lambda env: mkapps()

    print("\n=== C11) 主组部署早于回看窗口 → 自动扩 --limit ===")
    # 部署后又出了 450 个构建:默认 100 条全落在部署之后,主组找不到部署时刻对应的构建
    NEWER = [{"hid": 395000 + i, "status": "success", "target": "master", "commit": f"{i:012x}",
              "created": U(11, 30) + i * 20, "finished": U(11, 30) + i * 20 + 10} for i in range(450)][::-1]
    calls = []

    def _bh(hist_all):
        def _f(limit=100):
            calls.append(limit)
            return hist_all[:limit]
        return _f

    setstate({"_plan_history": hist1})
    h._build_history = _bh(NEWER[-150:] + BUILDS)
    code, out = run(h.cmd_c_prev, cns)
    check("C11 100 条不够 → 自动扩到 200 重跑,主组照常推导",
          calls == [100, 200] and "MAIN_BASE=6a818c1716ae" in out and "--limit 200" in out, f"calls={calls} {out[-400:]}")
    calls.clear()
    h._build_history = _bh(NEWER + BUILDS)
    code, out = run(h.cmd_c_prev, cns)
    check("C11 扩到上限仍不够 → FATAL,不无限翻倍", code == 1 and calls == [100, 200, h.C_PREV_LIMIT_MAX],
          f"code={code} calls={calls}")
    calls.clear()
    h._build_history = _bh(NEWER[-120:])
    code, out = run(h.cmd_c_prev, cns)
    check("C11 构建历史本身不足(返回条数 < 请求)→ 不再翻倍,直接 FATAL", code == 1 and calls == [100, 200],
          f"code={code} calls={calls}")
    # 主组在窗口内、少数组部署更早落在窗口外:同样扩窗,而不是报 MAIN_BASE_OLDEST=UNKNOWN 让人手工 --limit
    MID = [{"hid": 393700 - i, "status": "success", "target": "master", "commit": f"aa{i:010x}",
            "created": U(7, 1) + i * 30 - 600, "finished": U(7, 1) + i * 30} for i in range(100)][::-1]
    ANCIENT = {"hid": 393000, "status": "success", "target": "master", "commit": "ancient00000",
               "created": U(5, 0), "finished": U(6, 0)}
    calls.clear()
    h.query_apps = lambda env: mkapps([("2970", U(7, 0))])
    h._build_history = _bh(BUILDS + MID + [ANCIENT])
    code, out = run(h.cmd_c_prev, cns)
    check("C11 少数组早于回看窗口 → 也自动扩窗,MAIN_BASE_OLDEST 给出真实构建",
          calls == [100, 200] and "MAIN_BASE_OLDEST=ancient00000" in out, f"calls={calls} {out[-500:]}")
    h.query_apps = lambda env: mkapps()
    h._build_history = lambda limit=100: list(BUILDS)

    print("\n=== C12) 他人做的全服 reload(本机无 plan 历史)→ GM 记录 + C 源反查 ===")
    # 2026-10-21 gold:4 个全服量级 md5 来自别的机器,c-prev 判 UNKNOWN,靠手工 last-md5 + task-log 反查
    import re as _re
    F0, F1 = "f0" * 16, "f1" * 16
    AFTER = {"hid": 393950, "status": "success", "target": "master", "commit": "f1f1f1f1f1f1",
             "created": U(15, 10), "finished": U(15, 30)}
    h._build_history = lambda limit=100: [AFTER] + list(BUILDS)

    def _gm(md5, scope, gid, ts, status=5):
        return gid, ts, md5, scope, status, "r"

    GM = [_gm(F1, "all", 5933, U(15, 0)), _gm(F0, "all", 5900, U(13, 0)), _gm(F0, "2300", 5899, U(12, 50))]
    EV = [(U(12, 51), "2300", F0), (U(13, 1), "1000", F0), (U(13, 2), "1010", F0),
          (U(15, 1), "1000", F1), (U(15, 2), "1010", F1)]

    def loki_ev(events, notmatch=()):
        def _q(env, q, start, end, limit=1000):
            if "not match" in q:
                return [(t * 10**9, {"serverid": s}, f"not match {m}") for t, s, m in notmatch
                        if f"not match {m}" in q and start <= t <= end]
            want = _re.search(r"scriptMd5=([0-9a-f]{32})", q)
            return [(t * 10**9, {"serverid": s}, f"** Reload Start scriptMd5={m} reloadTest=False")
                    for t, s, m in events if start <= t <= end and (not want or want.group(1) == m)]
        return _q

    tl_calls = []

    def tlog_rec(md5_by_hid):
        f = tlog(md5_by_hid)

        def _g(hid, task_index=0, timeout=150):
            tl_calls.append(hid)
            return f(hid, task_index, timeout)
        return _g

    setstate({})
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": list(GM)
    h.loki_query = loki_ev(EV)
    h._task_log_fetch = tlog_rec({393950: F1, 393916: F1, 393860: F1})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 最后一次全服未登记 → 反查 reload 前最后完成且 md5 匹配的构建 → C_prev=c1e26f78faf4",
          "C_prev=c1e26f78faf4" in out and "▶ plan --env gold --type PlayService --base c1e26f78faf4" in out,
          out[-900:])
    check("C12 不查 reload 之后才完成的构建,命中即停(纯配置差异 md5 相同,取最后完成的那个)",
          tl_calls == [393916], f"tl_calls={tl_calls}")
    check("C12 反查结论带 CHECK:配置基线须试水 verify 兜底(exit 2)",
          code == 2 and "C 源反查" in out and "试水 verify" in out, out[-900:])
    check("C12 更早的他人全服(F0)及其试水 reload 视为已解释,不再报「无法由 plan 历史解释」",
          "无法由 plan 历史解释" not in out, out[-900:])

    tl_calls.clear()
    h._task_log_fetch = tlog_rec({393916: "ee" * 16, 393860: "ee" * 16})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 反查未命中 → UNKNOWN,CHECK 列出查过的构建与手工命令",
          code == 2 and "C_prev=UNKNOWN" in out and "反查未命中" in out
          and "task-log --history-id 393916" in out, out[-900:])
    check("C12 反查有上限", len(tl_calls) <= h.C_PREV_REVERSE_MAX, f"tl_calls={tl_calls}")

    def _tl_die(hid, task_index=0, timeout=150):
        h.die("缺 X3_KADMIN_WEB_TOKEN")

    h._task_log_fetch = _tl_die
    code, out = run(h.cmd_c_prev, cns)
    check("C12 task-log 不可用 → 不中断 c-prev,UNKNOWN + CHECK 说明",
          code == 2 and "C_prev=UNKNOWN" in out and "task-log 不可用" in out, out[-900:])

    def _tl_raise(hid, task_index=0, timeout=150):
        raise RuntimeError("kadmin 502")

    h._task_log_fetch = _tl_raise
    code, out = run(h.cmd_c_prev, cns)
    check("C12 task-log 外部依赖失败(RuntimeError)→ 不中断,UNKNOWN + CHECK 带原因",
          code == 2 and "C_prev=UNKNOWN" in out and "kadmin 502" in out, out[-900:])

    # 审查 2026-10-21:最新候选的日志被 --max-time 掐断(curl 28)没收到 md5-info,
    # 不能当成"md5 不匹配"退到更老的构建 —— 那会给出看似确定、实为没取到的 C_prev
    tl_calls.clear()
    _f = tlog_rec({393860: F1})

    def _tl_cut(hid, task_index=0, timeout=150):
        r = _f(hid, task_index, timeout)
        return r[:4] + (28,) if hid == 393916 else r

    h._task_log_fetch = _tl_cut
    code, out = run(h.cmd_c_prev, cns)
    check("C12 候选日志没收完(curl 28)→ 停止反查判 UNKNOWN,不拿更老的构建顶替",
          code == 2 and "C_prev=UNKNOWN" in out and tl_calls == [393916] and "没收完" in out
          and "task-log --history-id 393916" in out, f"tl_calls={tl_calls} {out[-900:]}")

    def _gm_raise(env, page_size=50, cmd="ReloadGameServer"):
        raise RuntimeError("igame 网关 503")

    h._task_log_fetch = tlog_rec({393916: F1})
    h._gm_reload_records = _gm_raise
    code, out = run(h.cmd_c_prev, cns)
    check("C12 igame GM 查询外部失败(RuntimeError)→ 不中断,UNKNOWN + CHECK 带原因",
          code == 2 and "C_prev=UNKNOWN" in out and "igame 网关 503" in out, out[-900:])

    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": list(GM)
    _lq = h.loki_query

    def _loki_nm_raise(env, q, start, end, limit=1000):
        if "not match" in q:
            raise RuntimeError("Loki 超时")
        return _lq(env, q, start, end, limit)

    h.loki_query = _loki_nm_raise
    code, out = run(h.cmd_c_prev, cns)
    check("C12 核实 GM 生效时 Loki 失败 → 不中断,UNKNOWN + CHECK 带原因",
          code == 2 and "C_prev=UNKNOWN" in out and "Loki 超时" in out, out[-900:])
    h.loki_query = _lq

    tl_calls.clear()
    h._task_log_fetch = tlog_rec({393916: F1})
    h.loki_query = loki_ev(EV, notmatch=[(U(15, 1), "1000", F1)])
    code, out = run(h.cmd_c_prev, cns)
    check("C12 GM 全服在 Loki 有 not match(md5 错被拒)→ 不当成生效轮次,不反查",
          code == 2 and "C_prev=UNKNOWN" in out and not tl_calls, f"tl_calls={tl_calls} {out[-600:]}")

    h.loki_query = loki_ev(EV + [(U(16, 1), "1000", A1)])
    setstate({"_plan_history": [dict(hist1[0], allserver_ts=U(16, 0))]})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 本机 plan 历史的全服更晚 → 仍取它的 head,不反查;更早的他人全服 md5 视为已解释",
          code is None and "C_prev=08ddd421dc4e" in out and not tl_calls, f"tl_calls={tl_calls} {out[-600:]}")

    h.loki_query = loki_ev([(U(15, 1), "1000", A1), (U(18, 0), "1010", A1)])
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": [_gm(A1, "all", 5600, U(15, 0))]
    setstate({"_plan_history": hist1})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 GM 记录就是本机 plan 的那次全服 → 不重复造轮次,C3c 判定不变(UNKNOWN)",
          code == 2 and "C_prev=UNKNOWN" in out and not tl_calls, f"tl_calls={tl_calls} {out[-600:]}")

    def _gm_die(env, page_size=50, cmd="ReloadGameServer"):
        h.die("缺 igame 凭据")

    h._gm_reload_records = _gm_die
    h.loki_query = lambda *a, **k: [(U(15, 1) * 10**9, {"serverid": "1000"}, f"** Reload Start scriptMd5={A1} reloadTest=False")]
    setstate({"_plan_history": hist1})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 无未解释 reload 时不碰 GM 记录(igame 凭据缺席不影响)", code is None and "C_prev=08ddd421dc4e" in out,
          out[-400:])
    setstate({})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 GM 记录取不到 → 回落 UNKNOWN 并说明,不中断", code == 2 and "C_prev=UNKNOWN" in out
          and "GM 记录" in out, out[-600:])

    # 2026-11-03 gold:最后一次他人全服(GM 7014)之后没有任何 reload,但更早的 4 轮全服 GM 记录认不出,
    # 被当成「无法解释」→ 不做 C 源反查直接 UNKNOWN,依据还写成「其后仍有未解释的 reload」误导执行者
    E0 = "e0" * 16
    tl_calls.clear()
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": [_gm(F1, "all", 7014, U(15, 0))]
    h._task_log_fetch = tlog_rec({393916: F1})
    h.loki_query = loki_ev([(U(13, 30), "1000", E0), (U(13, 31), "1010", E0),
                            (U(15, 1), "1000", F1), (U(15, 2), "1010", F1)])
    setstate({})
    code, out = run(h.cmd_c_prev, cns)
    check("C12 更早的未知 md5 在同一服上已被最后一轮全服覆盖 → 视为已解释,照常 C 源反查",
          "C_prev=c1e26f78faf4" in out and tl_calls == [393916] and "无法由 plan 历史解释" not in out,
          f"tl_calls={tl_calls} {out[-900:]}")
    tl_calls.clear()
    h.loki_query = loki_ev([(U(13, 30), "1000", E0), (U(13, 31), "2300", E0),
                            (U(15, 1), "1000", F1), (U(15, 2), "1010", F1)])
    code, out = run(h.cmd_c_prev, cns)
    check("C12 有服没被最后一轮全服覆盖(2300 之后没跑 F1)→ 仍 UNKNOWN,CHECK 只列该服",
          code == 2 and "C_prev=UNKNOWN" in out and not tl_calls and "(1 服:2300)" in out, out[-900:])
    check("C12 未解释的 reload 在最后一次全服之前时,依据不写「其后仍有」",
          "其后仍有" not in out and "未做 C 源反查" in out, out[-900:])
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": []
    h._build_history = lambda limit=100: list(BUILDS)

    print("\n=== C13) c-prev --type MapService 不覆盖 Play 的偏离名单(2026-10-28 gold) ===")
    h._build_history = lambda limit=100: list(BUILDS)
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": []
    h.loki_query = lambda *a, **k: []
    setstate({})
    h.query_apps = lambda env: mkapps([("3040", U(12, 30))])
    run(h.cmd_c_prev, cns)
    h.query_apps = lambda env: mkmap([("3041", U(12, 30))])
    code, out = run(h.cmd_c_prev, mns)
    g = getstate()["gold"]
    check("C13 Map 名单落 cprev_exclude_by_type.MapService,Play 的 cprev_exclude 仍是 [3040]",
          g["cprev_exclude"]["servers"] == ["3040"] and g["cprev_exclude"]["type"] == "PlayService"
          and g["cprev_exclude_by_type"]["MapService"]["servers"] == ["3041"]
          and "cprev_exclude_by_type.MapService" in out, f"{g} {out[-300:]}")
    h.query_login_activity = lambda env, window="1h": {"3040": 200, "2580": 90, "2770": 80}
    code, out = run(h.cmd_canary, argparse.Namespace(env="gold", window="1h", threshold=50, server=None,
                                                     list=False, exclude=None))
    check("C13 随后 canary 照常按 Play 名单排除 3040,不报「名单是 MapService 的」",
          code is None and "已按 c-prev 排除 1 个偏离服" in out and "推荐试水服: 3040" not in out
          and "不用作 Play 试水服排除" not in out, out[-400:])
    code, out = run(h.cmd_plan, argparse.Namespace(**dict(vars(pns), head="e3e3e3e3e3e3")))
    g = getstate()["gold"]
    check("C13 plan 开新一轮:cprev_exclude 与 cprev_exclude_by_type 都保留",
          code is None and g.get("cprev_exclude") and (g.get("cprev_exclude_by_type") or {}).get("MapService"),
          f"code={code} keys={sorted(g)}")

    print("\n=== C14) Map / Kvk / Center 他人全服 reload → GM 记录 + C 源反查(2026-10-28 gold) ===")
    M1, K1, CC1, G9 = "07536d402bacc08a12d320efdc3e4186", "4b" * 16, "5c" * 16, "6d" * 16

    def loki_sid(events):
        def _q(env, q, start, end, limit=1000):
            if "not match" in q:
                return []
            want = _re.search(r"scriptMd5=([0-9a-f]{32})", q)
            ids = _re.search(r'serverid=~"([^"]+)"', q)
            return [(t * 10**9, {"serverid": s}, f"** Reload Start scriptMd5={m} reloadTest=False")
                    for t, s, m in events if start <= t <= end and (not want or want.group(1) == m)
                    and (not ids or s in ids.group(1).split("|"))]
        return _q

    def tlog_asm(by_hid):
        def _f(hid, task_index=0, timeout=150):
            tl_calls.append(hid)
            return "wf", 9, 1, [{"log": "build start"}] + [
                {"log": f'[md5-info] {asm}    {{"script_md5": "{m}", "n": 1}}'} for asm, m in by_hid.get(hid, {}).items()
            ], 0
        return _f

    def gm_by_cmd(recs):
        return lambda env, page_size=50, cmd="ReloadGameServer": list(recs.get(cmd, []))

    # 393860 的 GameServer.Hotfix 恰好等于 Map 的 md5:误用 GameServer 比对会命中它而不是 393916
    LOGS = {393916: {"GameServer.Hotfix": G9, "MapServer.Hotfix": M1, "CenterServer.Hotfix": CC1},
            393860: {"GameServer.Hotfix": M1, "MapServer.Hotfix": "77" * 16, "CenterServer.Hotfix": "88" * 16}}
    h._task_log_fetch = tlog_asm(LOGS)
    h._gm_reload_records = gm_by_cmd({
        "ReloadGameServer": [(6000, U(15, 0), M1, "all", 5, "r")],
        "ReloadMapServer": [(6001, U(15, 0), M1, "all", 5, "r")],
        "ReloadKvkServer": [(6002, U(16, 0), M1, "61", 5, "r")],
        "ReloadCenterServer": [(6003, U(16, 30), CC1, "61", 5, "r")],
    })
    MAP_EV = [(U(15, 1), s, M1) for s in ("1001", "1011", "1021")]
    KVK_EV = [(U(16, 1), s, M1) for s in h.KVK_SERVER_IDS]

    setstate({})
    tl_calls.clear()
    h.query_apps = lambda env: mkmap()
    h.loki_query = loki_sid(MAP_EV + [(U(17, 0), "901", K1)])
    code, out = run(h.cmd_c_prev, mns)
    check("C14 Map:他人全服 GM 6001 → 按 MapServer.Hotfix 反查 → C_prev=c1e26f78faf4(不被 GameServer 同 md5 的 393860 带偏)",
          "C_prev=c1e26f78faf4" in out and "MapServer.Hotfix" in out and tl_calls == [393916]
          and "▶ plan --env gold --type MapService --base c1e26f78faf4" in out, f"tl={tl_calls} {out[-900:]}")
    check("C14 Map:反查结论附「只对齐 Hotfix 代码」CHECK(exit 2);KVK 901 的 reload 不算 Map 的无法解释",
          code == 2 and "只对齐了 Hotfix 代码" in out and "无法由 plan 历史解释" not in out, out[-900:])

    tl_calls.clear()
    h.query_apps = lambda env: [{"server_id": s, "type": "KvkMapService", "status": "Run", "host": "hk",
                                 "deploy_ts": U(10, 50)} for s in h.KVK_SERVER_IDS]
    h.loki_query = loki_sid(MAP_EV + KVK_EV + [(U(17, 0), "1001", K1)])
    code, out = run(h.cmd_c_prev, argparse.Namespace(env="gold", type="KvkMapService", limit=100, no_loki=False))
    check("C14 Kvk:扫 MapService 模块里 901~905 的 reload,GM ReloadKvkServer(发 61)→ C_prev=c1e26f78faf4",
          "C_prev=c1e26f78faf4" in out and tl_calls == [393916] and "无法由 plan 历史解释" not in out,
          f"tl={tl_calls} {out[-900:]}")

    tl_calls.clear()
    h.query_apps = lambda env: [{"server_id": "61", "type": "CenterService", "status": "Run", "host": "hc",
                                 "deploy_ts": U(10, 50)}]
    h.loki_query = loki_sid([(U(16, 31), "61", CC1)])
    code, out = run(h.cmd_c_prev, argparse.Namespace(env="gold", type="CenterService", limit=100, no_loki=False))
    check("C14 Center:GM ReloadCenterServer 61 → 按 CenterServer.Hotfix 反查 → C_prev=c1e26f78faf4",
          "C_prev=c1e26f78faf4" in out and "CenterServer.Hotfix" in out and tl_calls == [393916],
          f"tl={tl_calls} {out[-900:]}")

    tl_calls.clear()
    h._gm_reload_records = gm_by_cmd({"ReloadGameServer": [(6000, U(15, 0), M1, "all", 5, "r")]})
    h.query_apps = lambda env: mkmap()
    h.loki_query = loki_sid(MAP_EV)
    code, out = run(h.cmd_c_prev, mns)
    check("C14 Map:GM 里只有 Play 的 ReloadGameServer(同 md5)→ 不当成 Map 全服,UNKNOWN 不反查",
          code == 2 and "C_prev=UNKNOWN" in out and not tl_calls and "已查 igame GM" in out, f"tl={tl_calls} {out[-600:]}")
    h._gm_reload_records = lambda env, page_size=50, cmd="ReloadGameServer": []
    h.query_apps = lambda env: mkapps()

    print("\n=== C5) verify EXTRA + amend ===")
    MD5 = "658856fdf5eade0385e51d23e6541a17"
    now = int(time.time())
    E = now - 300
    rows = [
        (E + 1, {}, f"** Reload Start scriptMd5={MD5} reloadTest=False"),
        (E + 2, {}, "** ValidateHotfixAssembly finished ok"),
        (E + 3, {}, "** ReloadTable finished, 2 tables reloaded"),
        (E + 3, {}, "ReloadAllLoadedCfgByFilenames: A.bytes,UnionResearchCfg.bytes"),
        (E + 4, {}, "TryLoadHotfixAssembly: load success"),
        (E + 5, {}, "** Reload Finished, usedTime: 1050ms"),
        (E + 60, {}, "reload[7] success"),
    ]
    h.loki_query = lambda *a, **k: list(rows)
    base = {"gold": {
        "plan": {"ts": now - 3600, "base": None, "head": "af37c3e2759", "tables": ["A.bytes"],
                 "hotfix_changed": True, "service_type": "PlayService", "degraded_ack": []},
        "release": {"ts": now - 3000, "status": "success", "servers": "all", "type": "PlayService",
                    "host_n": 34, "host_m": 34, "recap_ok_ts": now - 2900},
        "canary_reload": {"epoch": E, "server": "2690", "md5": MD5, "gm_id": 5566},
    }}
    setstate(base)
    vns = argparse.Namespace(env="gold", server="2690", md5=MD5, since=600, reload_epoch=E, expect_tables=False)
    code, out = run(h.cmd_verify, vns)
    v = getstate()["gold"]["verify"]
    check("试水服多载入 UnionResearchCfg → exit 2 / EXTRA", code == 2 and v["effect"] == "EXTRA"
          and v.get("extra_tables") == ["UnionResearchCfg.bytes"], f"code={code} v={v}")
    rs = h._all_server_reasons("gold", MD5)
    check("全服门禁因 EXTRA 拦下", any("plan 未登记" in r or "EXTRA" in r for r in rs), str(rs))

    ans = argparse.Namespace(env="gold", base=None, head=None, repo=None, tables=None, hotfix_changed=False,
                             degraded_ack="", type="PlayService", note="", amend_tables="UnionResearchCfg.bytes",
                             amend_reason="用户确认 C_prev 实为 6a818c17,补登记")
    code, out = run(h.cmd_plan, ans)
    g = getstate()["gold"]
    check("amend 后 tables 含补登记表、canary/release 保留、plan.ts 不变",
          code is None and "UnionResearchCfg.bytes" in g["plan"]["tables"] and g.get("canary_reload", {}).get("epoch") == E
          and g.get("release") and g["plan"]["ts"] == now - 3600 and g["plan"].get("amends"), f"code={code} {out[-300:]}")
    code, out = run(h.cmd_verify, vns)
    v = getstate()["gold"]["verify"]
    check("amend 后重验 PASS / effect=OK", code is None and v["result"] == "PASS" and v["effect"] == "OK", f"code={code} v={v}")

    print("\n=== C5b) 补登记后再补 --degraded-ack:进度与 amends 必须保留 ===")
    for tables_arg in ("A.bytes", "A.bytes,UnionResearchCfg.bytes"):
        ack = argparse.Namespace(env="gold", base=None, head="af37c3e2759", repo=None,
                                 tables=tables_arg, hotfix_changed=True, degraded_ack="wss",
                                 type="PlayService", note="", amend_tables=None, amend_reason="")
        code, out = run(h.cmd_plan, ack)
        g = getstate()["gold"]
        check(f"--tables {tables_arg} 补 ack:release/canary/amends 保留、补登记表仍在",
              g.get("release") and g.get("canary_reload") and g["plan"].get("amends")
              and "UnionResearchCfg.bytes" in g["plan"]["tables"] and g["plan"].get("degraded_ack") == ["wss"],
              f"keys={sorted(g)} plan={g.get('plan')}")

    print("\n=== C6) amend 拒绝条件 ===")
    st = getstate()
    st["gold"]["allserver"] = {"ts": now - 10, "md5": MD5, "gm_id": 5567}
    setstate(st)
    code, _ = run(h.cmd_plan, ans)
    check("全服已做 → amend 拒绝", code not in (None, 0))
    del st["gold"]["allserver"]
    setstate(st)
    ans.amend_reason = ""
    code, _ = run(h.cmd_plan, ans)
    check("缺 --amend-reason → 拒绝", code not in (None, 0))

    print("\n=== C7) release tag 漂移 ===")
    h._enforce_build_freeze = lambda args: None  # 构建冻结门禁由 test_build_freeze.py 覆盖,这里只测 tag 核对
    h.query_apps = lambda env: [{"server_id": "2690", "host": "h1", "type": "PlayService", "status": "Run", "name": "n"}]
    submitted = []

    def _ka(env, path, body):
        if path.endswith("/execute"):
            submitted.append(body)
            return {"info": {"nameStatus": [{"status": True, "workflowExecuteHistoryId": 394067}]}}
        return {"info": {"list": [{"status": "success", "tasks": [{"executeResult": "ok"}]}]}}

    h.ka_post = _ka
    latest = {"hid": 394063, "status": "success", "target": "master", "commit": "af37c3e27597",
              "created": now - 1000, "finished": now - 500}
    newer = {"hid": 394065, "status": "success", "target": "master", "commit": "63b37525de63",
             "created": now - 400, "finished": now - 5}
    rns = argparse.Namespace(env="gold", type="PlayService", servers="all", image_tag="master", apply=True,
                             no_wait=False, timeout=60, force=False, force_reason=None)
    plan_only = {"gold": {"plan": {"ts": now - 3600, "head": "af37c3e2759", "tables": ["A.bytes"],
                                   "service_type": "PlayService"}}}

    setstate(plan_only)
    h._build_history = lambda limit=100: [newer, latest]
    code, out = run(h.cmd_release, rns)
    check("最新 success(63b3752)≠ plan.head → 提交前拒绝", code not in (None, 0) and not submitted, f"code={code} {out[-300:]}")

    setstate(plan_only)
    seq = [[latest], [newer, latest]]
    h._build_history = lambda limit=100: seq.pop(0) if seq else [newer, latest]
    code, out = run(h.cmd_release, rns)
    rel = getstate()["gold"]["release"]
    check("释放期间 tag 被覆盖 → 记 tag_drift", submitted and rel.get("tag_drift"), f"rel={rel} {out[-300:]}")
    rs = h._check_release_ready("gold", need_all=True)
    check("tag_drift → 门禁拦", any("tag" in r for r in rs), str(rs))

    submitted.clear()
    setstate(plan_only)
    h._build_history = lambda limit=100: [latest]
    code, out = run(h.cmd_release, rns)
    rel = getstate()["gold"]["release"]
    check("tag 一致 → 正常释放,image_commit 落盘", submitted and not rel.get("tag_drift")
          and rel.get("image_commit") == "af37c3e27597", f"rel={rel}")
finally:
    time.sleep = _SAVED_SLEEP
    for k, v in _SAVED.items():
        setattr(h, k, v)
    TMP.unlink(missing_ok=True)

print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
sys.exit(0 if allok else 1)
