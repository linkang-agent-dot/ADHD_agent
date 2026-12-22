# coding=utf-8
"""六步自动推进(auto)与 Sheets 登记单测。iGame / Loki / 钉钉 / Sheets 全 mock,漏 mock 即抛错。

Feature: 启动时一次选定
  Scenario: 非终端(agent 后台)直接用命令行参数与默认值,不等
  Scenario: 终端里输入「编号=值」修改,回车开始;读秒超时按当前值开始
  Scenario: 默认切导量目标 = 导量中除导量服外服号最大的;权重 = 导量中最高 + 1000,封顶 9999

Feature: 计划核对
  Scenario: 导量服不是权重最高的导量中服 / 目标不在导量中 / 权重不够高 → 拒绝
  Scenario: dry-run 零写入

Feature: 无异常自动推进
  Scenario: kvkmap-1 → kvkmap-2 → center → canary → 验证服观察窗 + 报错基线对比 → full
            → 切导量 → 沉降 30 分钟 → flow → 恢复导量(在收尾监控之前)
  Scenario: 验证服有新增 error → 暂停在 full 之前,发暂停通知、Sheets 写暂停;修好后重跑从 full 续
  Scenario: 切导量前导量现状与计划不符 → 暂停,不写 iGame
  Scenario: 改完权重回读不一致 → 暂停
  Scenario: 恢复导量失败 → 不抛异常,大声告警 + 通知
  Scenario: 阶段内中止(_halt 已发通知)→ 暂停不重复发通知
  Scenario: 手动开的 / 升级前的轮次 → auto 拒绝接管

Feature: Sheets 登记
  Scenario: 同一轮一个批次号;开关 off / 升级前的轮次不写;写失败记待补,resend --apply 补写
  Scenario: 行通过 hotfix record-release.py 的字段校验(成功必须有实际验证结论)

运行:python test_auto.py    退出码 0 = 全过
"""
import argparse
import contextlib
import io
import json
import sys
import tempfile
import time
from pathlib import Path

import deploy_cli as d
import auto as AU
import notice as N
import observe as O
import record as REC
import rounds as R
import build_gate as bg
import kadmin as KA
import pipeline as P
import watchdog as WD

TMP = Path(tempfile.gettempdir()) / "_x3_deploy_auto_state.json"
d.STATE_FILE = TMP
bg.FREEZE_FILE = Path(tempfile.gettempdir()) / "_x3_deploy_auto_freeze.json"
allok = True


def check(title, cond):
    global allok
    allok &= bool(cond)
    print(("  [PASS] " if cond else "  [FAIL] ") + title)


def run_(fn, *a):
    buf = io.StringIO()
    code = None
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            fn(*a)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


def reset(obj=None):
    TMP.write_text(json.dumps(obj or {}, ensure_ascii=False), encoding="utf-8")
    N.HALT_SENT = False
    REC.HALT_DONE = False


# ---------------- 假 iGame:导量 ----------------
FLOW, PUTS, IG = {}, [], {}


def flow_reset():
    FLOW.clear()
    FLOW.update({"3040": {"id": 3413, "rate": 7110, "status": 5}, "3030": {"id": 3408, "rate": 7010, "status": 5},
                 "3020": {"id": 3407, "rate": 6910, "status": 5}, "2800": {"id": 3313, "rate": 4910, "status": 6}})
    PUTS.clear()
    IG.clear()


def fake_ark(env, route, body=None, method=None, path_args=None, timeout=40):
    if route == AU.FLOW_PAGE:
        return {"success": True, "total": len(FLOW), "data": [
            {"gameServerId": s, "id": v["id"], "flowRate": v["rate"], "status": v["status"]} for s, v in FLOW.items()]}
    if route == AU.R_SERVER_RATE:
        PUTS.append((path_args["id"], body["serverRate"]))
        if IG.get("put_fail"):
            return {"success": False, "message": "权限不足"}
        if not IG.get("stuck"):
            for v in FLOW.values():
                if v["id"] == path_args["id"]:
                    v["rate"] = body["serverRate"]
        return {"success": True}
    raise AssertionError("未 mock 的 iGame 请求 %s %s" % (method, route))


d.ark = fake_ark

# ---------------- 假服列表 / 维护单 / 阶段推进 ----------------
BIZ = [{"base": b} for b in ("1170", "1270", "2000", "2400", "2660", "3020", "3030", "3040")]
BY_TYPE = {"KvkMapService": [{"id": x} for x in ("901", "902", "903", "904", "905")],
           "CenterService": [{"id": "61"}]}
R._server_ids = lambda env, raw=None: (BY_TYPE, BIZ, [{"base": "9998"}])
d.pipeline._no_running_order = lambda dd, env, allow_id=None: None
END = {}  # mid -> 放服时刻
def fake_phase_state(env, r, key):
    mid = ((r.get("phases") or {}).get(key) or {}).get("maintain_id")
    return mid, mid in END, END.get(mid)


R._phase_state = fake_phase_state
R._order_detail = lambda env, mid, ttl=30: {
    "firstBatchStopTime": (END.get(mid, time.time()) - 120) * 1000,
    "batches": [{"stopTime": (END.get(mid, time.time()) - 120) * 1000, "servingTime": END.get(mid, 0) * 1000,
                 "batchServers": [{"serverId": "2660", "serverTypeName": "PlayService"},
                                  {"serverId": "2661", "serverTypeName": "MapService"}]}]}
RUNS, FAIL, WARM = [], {}, []


def fake_cmd_run(a):
    r = R._active(a.env)
    if a.resume:
        phase = next(k for k, p in r["phases"].items() if str(p.get("maintain_id")) == str(a.resume))
        mid = int(a.resume)
    else:
        phase = R._next_phase(a.env, r)
        mid = 2000 + len(RUNS)
        r["phases"][phase] = {"maintain_id": mid, "submitted": int(time.time())}
        R._save(a.env, r)
    RUNS.append((phase, a.servers, a.resume, getattr(a, "quiet_pre", False)))
    WARM.append((a.warmup, a.warmup_wait))
    if FAIL.get(phase):
        N.on_halt(a.env, mid, "第 1 批起服失败")
        sys.exit(2)
    END[mid] = time.time() - 400  # 已放服 400s,验证服观察窗已过
    r = R._active(a.env)
    r["phases"][phase]["verified_ok_ts"] = int(time.time())
    R._save(a.env, r)
    if R._settle(a.env, R._active(a.env)):
        if a.after_verified:
            a.after_verified()
        RUNS.append(("finish", None, None, None))


d.pipeline.cmd_run = fake_cmd_run
bg.frozen_for = lambda env: {"tag": "master", "build": {"hid": 9, "commit": "c" * 40}}
SLEEPS = []
SENT = []
BODIES = []
ALL_TEXT = []  # 发出的全部群消息(标题 + 正文 + 更新内容段),末尾统一核对不含命令行
N._node = lambda argv: ((SENT.append(argv[argv.index("--title") + 1]), BODIES.append(argv[argv.index("--content") + 1]),
                         ALL_TEXT.append("\n".join(argv[argv.index(k) + 1] for k in ("--title", "--versions", "--content"))))
                        if "--send" in argv else None, (0, '{"errcode":0}'))[1]
ROWS = []
REC._write = lambda row: (ROWS.append(row), {"url": "https://sheet/row"})[1]
O.collect = lambda env, recs, s, e: ({}, 0, False)
AN = {"head": "c" * 40, "base": "b" * 40, "verdict": "stop", "stop_reasons": ["主工程代码"], "ts": 1,
      "items": [{"cat": "海螺通讯", "text": "第%d 条" % i, "verdict": "hot"} for i in range(6)]}


def auto_args(**kw):
    a = d.build_parser().parse_args(["auto", "--env", "gold", "--canary", "2660"] + kw.pop("argv", []))
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def start_state():
    reset({"gold": {"analysis": AN}})
    flow_reset()
    RUNS.clear(), END.clear(), SENT.clear(), BODIES.clear(), ROWS.clear(), SLEEPS.clear(), FAIL.clear(), TASKS.clear(), WARM.clear()
    WD.HB_FILE.unlink(missing_ok=True)


AU.SLEEP = SLEEPS.append

# ---- 启动自检与失联兜底:探测全 mock,计划任务绝不真注册 ----
TASKS = []
WD._schtasks = lambda args: (TASKS.append(args), (0, "成功"))[1]
WD.HB_FILE = Path(tempfile.gettempdir()) / "_x3_deploy_auto_heartbeat.json"
PROBE = {}
AU._probe_igame = lambda env: PROBE.get("igame")
AU._probe_loki = lambda env: PROBE.get("loki")
AU._probe_node = lambda: PROBE.get("node")
AU._probe_jolt = lambda tag: PROBE.get("jolt")
AU._probe_repo = lambda args: PROBE.get("repo")


def _probe_sheets():
    if PROBE.get("sheets"):
        raise FileNotFoundError(PROBE["sheets"])


AU._probe_sheets = _probe_sheets
bg.token_problem = lambda: PROBE.get("kadmin")

print("\n== 启动选择 ==")
flow_reset()
check("默认切导量:次新服 3030,权重 = 最高 7110 + 1000", AU.default_switch(FLOW, "3040") == ("3030", 8110))
FLOW["3040"]["rate"] = 9500
check("权重封顶 9999", AU.default_switch(FLOW, "3040")[1] == 9999)
flow_reset()
ch = AU.defaults("gold", auto_args(), BY_TYPE, BIZ, FLOW)
check("命令行指定的取命令行(验证服 2660),导量服默认最大服号 3040", ch["canary"] == "2660" and ch["flow"] == "3040")
check("其余取默认:每批 2 分钟、等导表、只 gold 通知 / 登记、监控 5/15/30",
      ch["maintain_min"] == 2 and ch["wait_export"] is True and ch["notify"] == "auto" and ch["observe"] == "5,15,30")
check("镜像预热默认 auto(dev 关、beta/gold 开),命令行可改",
      ch["warmup"] == "auto" and AU.defaults("gold", auto_args(argv=["--warmup", "off"]), BY_TYPE, BIZ, FLOW)["warmup"] == "off")
old = {k: v for k, v in ch.items() if k != "warmup"}
check("续跑升级前的计划(choices 里没有 warmup)→ 按 auto 传给 run", AU._run_args("gold", "master", old, servers=["2660"]).warmup == "auto")


class FakeTTY:
    def __init__(self, lines):
        self.lines = list(lines)

    def isatty(self):
        return True

    def readline(self):
        return self.lines.pop(0) if self.lines else ""


class NoTTY(FakeTTY):
    def isatty(self):
        return False


c2 = dict(ch)
code, out = run_(lambda: c2.update(AU.confirm(c2, stdin=FakeTTY(["6=1 4=8500\n", "\n"]), timeout=1)))
check("终端里「编号=值」修改后回车开始", c2["maintain_min"] == 1 and c2["switch_rate"] == 8500)
c3 = dict(ch)
AU.confirm(c3, stdin=NoTTY(["6=9\n"]), timeout=1)
check("非终端不读输入,原样用默认", c3["maintain_min"] == 2)


class SlowTTY(FakeTTY):
    def readline(self):
        time.sleep(3)
        return "6=9\n"


c4 = dict(ch)
code, out = run_(lambda: AU.confirm(c4, stdin=SlowTTY([]), timeout=0.2))
check("读秒超时按当前值开始", c4["maintain_min"] == 2)

print("\n== 计划核对 ==")
probs, phases = AU.problems("gold", ch, BY_TYPE, BIZ, FLOW)
check("默认计划核对通过", probs == [])
check("六步服范围:kvkmap 3+2、center、验证服、全量去掉验证服和导量服、导量服",
      phases["kvkmap-1"] == ["901", "902", "903"] and phases["kvkmap-2"] == ["904", "905"] and phases["center"] == ["61"]
      and "2660" not in phases["full"] and "3040" not in phases["full"] and len(phases["full"]) == 6)
FLOW["3030"]["rate"] = 9010
check("导量服不是权重最高 → 拒绝", any("不是导量服" in p for p in AU.problems("gold", ch, BY_TYPE, BIZ, FLOW)[0]))
flow_reset()
check("目标不在导量中 → 拒绝",
      AU.problems("gold", dict(ch, switch_target="2800"), BY_TYPE, BIZ, FLOW)[0])
check("目标权重不高于其余最高 → 拒绝",
      any("必须高于" in p for p in AU.problems("gold", dict(ch, switch_rate=7000), BY_TYPE, BIZ, FLOW)[0]))
start_state()
code, out = run_(AU.cmd_auto, auto_args())
check("dry-run 零写入:不改 iGame、不开轮次、不发通知、不登记",
      code is None and not PUTS and not R._active("gold") and not SENT and not ROWS and "dry-run" in out)

print("\n== 无异常自动推进 ==")
start_state()
code, out = run_(AU.cmd_auto, auto_args(apply=True))
order = [x[0] for x in RUNS]
check("六步按序推进到收尾", order == ["kvkmap-1", "kvkmap-2", "center", "canary", "full", "flow", "finish"])
check("每张单的 run 都拿到预热开关 auto / 等 10 分钟", WARM and set(WARM) == {("auto", 10)})
check("各阶段不再逐张发部署前通知(开始时发过总的)", all(x[3] for x in RUNS if x[0] != "finish"))
check("切导量:full 之后把 3030 抬到 8110;flow 验活后、收尾监控前恢复 7010",
      PUTS == [(3408, 8110), (3408, 7010)])
check("切导量后沉降 30 分钟", any(1700 < s <= 1800 for s in SLEEPS))
r = R._rounds("gold")[-1]
check("验证服自动放行留痕", (r.get("canary_log_note") or "").startswith("auto:"))
check("通知:开始 / 已切导量 / 导量已恢复", SENT and SENT[0].endswith("服务器停服部署开始") and any("已切导量" in t for t in SENT)
      and any("导量已恢复" in t for t in SENT))
check("先登记 Sheets 再发开始通知,通知里的完整清单指向登记行", "完整清单:https://sheet/row" in BODIES[0])
check("Sheets:开始写「执行中」,批次号 = gold-<轮次开始时刻>",
      ROWS and ROWS[0]["status"] == "执行中" and ROWS[0]["batch_id"] == "gold-%d" % r["started"])

start_state()
code, out = run_(AU.cmd_auto, auto_args(apply=True, argv=["--warmup", "off"]))
check("auto --warmup off → 每张单都不预热", code is None and WARM and {w for w, _ in WARM} == {"off"})

print("\n== 异常即停,修好后续跑 ==")
start_state()
O.collect = lambda env, recs, s, e: ({}, 0, False) if e <= time.time() - 300 else (
    {"NullReferenceException at X": {"cnt": 9, "err": True, "svcs": {"2660"}, "sample": "NullReferenceException at X"}},
    9, False)
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("验证服有新增 error → 暂停在 full 之前(exit 4)", code == d.GATE_EXIT and [x[0] for x in RUNS][-1] == "canary")
check("发暂停通知、Sheets 写暂停", any("已暂停" in t for t in SENT) and ROWS[-1]["verification"].startswith("暂停@验证服放行"))
check("暂停提示怎么续跑", "auto --env gold --apply" in out)
O.collect = lambda env, recs, s, e: ({}, 0, False)
RUNS.clear()
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("重跑从 full 续,不重发前四步", [x[0] for x in RUNS] == ["full", "flow", "finish"])

start_state()
FAIL["full"] = True
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("阶段内中止 → 暂停,中止通知只发一条", code == 2 and sum("中止" in t or "暂停" in t for t in SENT) == 1)

start_state()
real_switch = AU.switch_flow


def someone_switched(env, r):
    FLOW["3030"]["rate"] = 9010  # 有人在网页上先切了别的权重
    return real_switch(env, r)


AU.switch_flow = someone_switched
code, out = run_(AU.cmd_auto, auto_args(apply=True))
AU.switch_flow = real_switch
check("切导量前导量现状与计划不符 → 暂停,不写 iGame", code == d.GATE_EXIT and not PUTS and "flow" not in [x[0] for x in RUNS])

start_state()
IG["stuck"] = True
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("改完权重回读不一致 → 暂停", code == d.GATE_EXIT and PUTS == [(3408, 8110)] and "回读" in out)

start_state()
real_set = AU._set_rate


def restore_fails(env, sid, rid, rate):
    if rate == 7010:
        IG["put_fail"] = True
    return real_set(env, sid, rid, rate)


AU._set_rate = restore_fails
code, out = run_(AU.cmd_auto, auto_args(apply=True))
AU._set_rate = real_set
check("恢复导量失败不抛异常:部署照常收尾,告警 + 通知", code is None and "finish" in [x[0] for x in RUNS]
      and "导量权重没恢复" in out and any("未恢复" in t for t in SENT))

start_state()
d.state_put("gold", "rounds", [{"id": "old", "status": R.ROUND_ACTIVE, "tag": "master", "phases": {}}])
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("升级前 / 手动开的轮次 → 拒绝接管", code == d.GATE_EXIT and not RUNS)

print("\n== Sheets 登记 ==")
start_state()
d.state_put("gold", "rounds", [{"id": "r1", "status": R.ROUND_ACTIVE, "tag": "master", "started": 1793256000,
                                "closed_loop": True, "phases": {"kvkmap-1": {"maintain_id": 1952}}}])
ROWS.clear()
REC.on_event("gold", 1952, "执行中", "未执行")
check("轮次内写同一批次号", ROWS and ROWS[-1]["batch_id"] == "gold-1793256000")
d.state_put("gold", "record_pref", "off")
ROWS.clear()
REC.on_event("gold", 1952, "执行中", "未执行")
check("开关 off 不写", not ROWS)
d.state_put("gold", "record_pref", "auto")
d.state_put("gold", "rounds", [{"id": "old", "status": R.ROUND_ACTIVE, "tag": "master", "started": 1,
                                "phases": {"kvkmap-1": {"maintain_id": 1952}}}])
REC.on_event("gold", 1952, "执行中", "未执行")
check("升级前的轮次不写", not ROWS)


def boom(row):
    raise RuntimeError("OAuth 过期")


REC._write = boom
d.state_put("gold", "rounds", [{"id": "r1", "status": R.ROUND_ACTIVE, "tag": "master", "started": 1793256000,
                                "closed_loop": True, "phases": {"kvkmap-1": {"maintain_id": 1952}}}])
code, out = run_(REC.on_event, "gold", 1952, "成功", "验活通过")
check("写失败不抛异常,记待补并给补写命令", code is None and not d.state_get("gold", "records")[-1]["ok"]
      and "record --env gold --resend --apply" in out)
REC._write = lambda row: (ROWS.append(row), {"url": "u"})[1]
code, out = run_(REC.cmd_record, argparse.Namespace(env="gold", resend=True, apply=False))
check("resend 不加 --apply 只预览", not ROWS)
code, out = run_(REC.cmd_record, argparse.Namespace(env="gold", resend=True, apply=True))
check("resend --apply 补写同一行", ROWS and ROWS[-1]["status"] == "成功")

m = REC._module()
check("页签是 X3_服务器部署(不碰热更页签)", m.TAB == "X3_服务器部署")
row = REC.make_row("gold", "gold-1", "执行中", "范围", {"hid": 9, "commit": "c" * 40}, AN, [1952], "甲", "未执行", "证据")
check("执行中的行通过 record-release 字段校验", len(m.load_row(row)) == 12)
try:
    m.load_row(dict(row, status="成功"))
    bad = False
except ValueError:
    bad = True
check("成功必须有实际验证结论(record-release 拦截)", bad)

# Feature: 启动前自检 —— 一轮 1.5~3 小时,凭据 / 通道问题要在启动前暴露,不能跑到一半才停
print("\n== 启动前自检 ==")
REC._write = lambda row: (ROWS.append(row), {"url": "u"})[1]
start_state()
PROBE.clear()
PROBE["igame"] = "iGame token 11-01 02:00 到期,撑不过一轮(4 小时)"
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("iGame token 撑不过一轮 → 启动前拒绝(exit 4),零写入",
      code == d.GATE_EXIT and "撑不过一轮" in out and not PUTS and not RUNS and not R._active("gold") and not TASKS)
PROBE.clear()
PROBE["sheets"] = "credentials.json 不存在"
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("Sheets 授权不通 → 拒绝,并提示可把登记设 off", code == d.GATE_EXIT and "--record off" in out and not RUNS)
code, out = run_(AU.cmd_auto, auto_args(apply=True, record="off"))
check("登记设 off 就不探测 Sheets,照常启动", code is None and "finish" in [x[0] for x in RUNS])
start_state()
PROBE.clear()
PROBE["kadmin"] = "X3_KADMIN_WEB_TOKEN 11-01 14:36 到期"
code, out = run_(AU.cmd_auto, auto_args())
check("dry-run 也展示自检结果(不拦,只列)", code is None and "启动前自检" in out and "✗" in out and "kadmin" in out)
code, out = run_(AU.cmd_auto, auto_args(apply=True, force=True, force_reason="kadmin 人工盯着拨开关"))
check("--force 越过自检并留痕", code is None and "finish" in [x[0] for x in RUNS]
      and any("自检" in e["what"] for e in d.load_state()["_force_log"]))
PROBE.clear()

# Feature: 失联兜底 —— 进程内异常先通知;进程外计划任务看心跳
print("\n== 失联兜底 ==")
start_state()
code, out = run_(AU.cmd_auto, auto_args(apply=True))
hb = WD.read("gold")
check("启动即注册计划任务(每 5 分钟),结束删除", TASKS and TASKS[0][0] == "/Create" and "MINUTE" in TASKS[0]
      and "watchdog --env gold --apply" in TASKS[0][TASKS[0].index("/TR") + 1] and TASKS[-1][0] == "/Delete")
check("正常收尾心跳写 done", hb.get("status") == "done" and hb.get("round"))
start_state()
code, out = run_(AU.cmd_auto, auto_args(apply=True, argv=["--watchdog-task", "n"]))
check("启动选项关掉计划任务 → 不碰 schtasks,心跳照写", code is None and not TASKS
      and WD.read("gold").get("status") == "done" and "没注册失联检查计划任务" in out)
start_state()
FAIL["center"] = True
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("暂停时心跳写 paused 并删计划任务", WD.read("gold").get("status") == "paused" and TASKS[-1][0] == "/Delete")
start_state()


def boom_run(a):
    raise KeyError("batchServers")


d.pipeline.cmd_run = boom_run
try:
    code, out = run_(AU.cmd_auto, auto_args(apply=True))
    crashed = False
except KeyError:
    crashed = True
d.pipeline.cmd_run = fake_cmd_run
check("未预期异常:先发「异常退出」通知、Sheets 写暂停、心跳 crashed,再把异常抛出",
      crashed and any("异常退出" in t for t in SENT) and ROWS[-1]["verification"].startswith("暂停@异常退出")
      and WD.read("gold").get("status") == "crashed")

reset({"gold": {"notice_pref": "auto"}})
SENT.clear()
WD._write("gold", {"ts": 1000, "status": "running", "step": "切导量后沉降(到 17:16)", "round": "r9"})
check("心跳新鲜 → 不报", WD.check("gold", True, now=1000 + WD.STALE_SECONDS) == "quiet" and not SENT)
d.state_put("gold", "rounds", [{"id": "r9", "status": R.ROUND_ACTIVE, "auto": {
    "switched": {"target": "3030", "new_rate": 8110, "old_rate": 7010}}}])
code, out = run_(WD.check, "gold", True, 1000 + WD.STALE_SECONDS + 60)
check("心跳断档超过 5 分钟 → 发「失联」,写明停在哪", SENT and "失联" in SENT[-1] and "切导量后沉降" in out)
check("失联时已切导量未恢复 → 告警里写明要改回的服和权重", "3030" in out and "7010" in out)
check("同一次失联只报一次", WD.check("gold", True, now=1000 + WD.STALE_SECONDS + 400) == "alerted" and len(SENT) == 1)
WD._write("gold", {"ts": 1000, "status": "paused", "round": "r9"})
check("已暂停 / 已完成不盯", WD.check("gold", True, now=99999) == "quiet")
WD._write("gold", {"ts": 1000, "status": "running", "round": "r9"})
code, out = run_(WD.check, "gold", False, 1000 + WD.STALE_SECONDS + 60)
check("不加 --apply 只打印不发", len(SENT) == 1 and "dry-run" in out)

# Given 进程活着(心跳新鲜)但盯盘主循环 15 分钟没转(2026-10-29 1956 卡在 Loki 查询)  Then 报「盯盘卡住」一次
SENT.clear()
WD._write("gold", {"ts": 5000, "status": "running", "step": "阶段 full 盯盘", "round": "r9", "pid": 7,
                   "progress_ts": 5000 - WD.PROGRESS_STALE - 60})
code, out = run_(WD.check, "gold", True, 5000)
check("盯盘主循环超过 15 分钟没转 → 报「盯盘卡住」", SENT and "卡住" in SENT[-1] and "pid 7" in out)
check("同一次卡住只报一次", WD.check("gold", True, now=5030) == "alerted" and len(SENT) == 1)
WD._write("gold", {"ts": 5000, "status": "running", "step": "切导量后沉降", "round": "r9", "progress_ts": None})
check("不在盯盘中(沉降 / 监控)不判卡住", WD.check("gold", True, now=5000) == "quiet")
WD.tick()
check("tick 记进展,clear 清掉", WD._beat["progress"] and (WD.tick(clear=True) or WD._beat["progress"] is None))

# Feature: 审查修复(2026-10-29)—— 恢复导量出非 Pause 异常时不能没人知道;可能切过的窗口也要提示
print("\n== 审查修复:恢复导量异常 / 可能切过 / 计划任务 / Ctrl-C / 过期补发 ==")
for exc, name in ((SystemExit(1), "401 die"), (RuntimeError("curl failed(28)"), "curl 失败")):
    start_state()
    real_set = AU._set_rate

    def restore_boom(env, sid, rid, rate, _e=exc, _real=real_set):
        if rate == 7010:
            raise _e
        return _real(env, sid, rid, rate)

    AU._set_rate = restore_boom
    code, out = run_(AU.cmd_auto, auto_args(apply=True))
    AU._set_rate = real_set
    last = R._rounds("gold")[-1]
    check("恢复导量遇 %s → 不穿出:部署照常收尾,告警 + 钉钉 + 记 restore_error" % name,
          code is None and "finish" in [x[0] for x in RUNS] and any("未恢复" in t for t in SENT)
          and last["auto"].get("restore_error") and not last["auto"].get("restored_ts"))
code, out = run_(AU.cmd_auto, auto_args(apply=True))
check("上一轮导量没恢复 → 新一轮 auto 拒绝(exit 4),提示 --restore-flow", code == d.GATE_EXIT and "--restore-flow" in out)
PUTS.clear()
code, out = run_(AU.cmd_auto, auto_args(argv=["--restore-flow"]))
check("auto --restore-flow 不加 --apply 只预览", not PUTS and "dry-run" in out)
code, out = run_(AU.cmd_auto, auto_args(apply=True, argv=["--restore-flow"]))
last = R._rounds("gold")[-1]
check("auto --restore-flow --apply 补恢复(轮次已 done 也能)", code == 0 and PUTS == [(3408, 7010)]
      and last["auto"].get("restored_ts") and "restore_error" not in last["auto"])

# M6:原值已记、switched 没写成(PUT 已生效但回读失败 / 进程被杀)
rd = {"id": "r7", "auto": {"choices": {"switch_target": "3030", "switch_rate": 8110, "notify": "auto", "flow": "3040"},
                            "switch_old_rate": 7010}}
sw = R.pending_restore(rd)
check("原值已记但 switched 未写 → 算「可能切过」待恢复", sw and sw.get("maybe") and sw["old_rate"] == 7010)
check("已恢复的不算", R.pending_restore({"auto": dict(rd["auto"], restored_ts=1)}) is None)
reset({"gold": {"notice_pref": "auto", "rounds": [dict(rd, status=R.ROUND_ACTIVE, tag="master", phases={})]}})
flow_reset()
PUTS.clear()
SENT.clear()
code, out = run_(AU.restore_flow, "gold")
check("可能切过但 iGame 上权重本来就是原值 → 直接记已恢复,不写 iGame、不发「已恢复」",
      not PUTS and R._rounds("gold")[-1]["auto"].get("restored_ts") and "无需改" in out and not SENT)
FLOW["9998"] = {"id": 9, "rate": 100, "status": 5}
check("默认切导量目标排除审核服 9998", AU.default_switch(FLOW, "3040")[0] == "3030")
ks = KA.status("gold", [{"id": "1", "typeName": "PlayService"}], 1000,
               {("PlayService", "1"): {"name": "n", "status": "Run", "deploy_ts": None, "host": "h"}})
check("kadmin 部署时刻缺失 → 不确定(不 fail-open 判 ok)", ks["1"][0] == "stale")
reset({"gold": {"notice_pref": "auto", "rounds": [dict(rd, status=R.ROUND_ACTIVE, tag="master", phases={})]}})
code, out = run_(R.cmd_round, argparse.Namespace(env="gold", action="abort", reason="演练"))
check("round abort 时可能切过 → 提示改回哪台、改回多少", "3030" in out and "7010" in out and "可能" in out)
WD._write("gold", {"ts": 1000, "status": "running", "round": "r7"})
reset({"gold": {"notice_pref": "auto", "rounds": [dict(rd, status=R.ROUND_ACTIVE, tag="master", phases={})]}})
code, out = run_(WD.check, "gold", False, 1000 + WD.STALE_SECONDS + 60)
check("watchdog 失联告警也提示可能切过的导量", "可能已切导量未恢复" in out and "7010" in out)

# H3:install / uninstall 是在执行机上建 / 删持久化任务,不加 --apply 只预览
TASKS.clear()
code, out = run_(WD.cmd_watchdog, argparse.Namespace(env="gold", action="install", apply=False))
check("watchdog install 不加 --apply → 不注册计划任务", not TASKS and "dry-run" in out)

# Ctrl-C:不留计划任务、心跳不停在 running
start_state()


def ctrl_c(a):
    raise KeyboardInterrupt


d.pipeline.cmd_run = ctrl_c
try:
    run_(AU.cmd_auto, auto_args(apply=True))
    interrupted = False
except KeyboardInterrupt:
    interrupted = True
d.pipeline.cmd_run = fake_cmd_run
check("Ctrl-C → 心跳写 paused,计划任务删掉", interrupted and WD.read("gold").get("status") == "paused"
      and TASKS[-1][0] == "/Delete")

# M4:同批次之后已写成功 / 同一单之后已有通知发出,旧的失败记录补写 / 补发会是过期信息
reset({"gold": {"records": [
    {"ts": 1, "ok": False, "row": {"batch_id": "gold-1", "status": "执行中"}, "detail": "x"},
    {"ts": 2, "ok": True, "row": {"batch_id": "gold-1", "status": "成功"}, "detail": "u"}]}})
ROWS.clear()
code, out = run_(REC.cmd_record, argparse.Namespace(env="gold", resend=True, apply=True))
check("Sheets:同批次之后已写成功 → 不补写旧的「执行中」", not ROWS and "跳过" in out)
reset({"gold": {"notices": [
    {"ts": 1, "kind": "pre", "mid": 1956, "ok": False, "title": "即将开始", "versions": "v", "content": "c"},
    {"ts": 2, "kind": "done", "mid": 1956, "ok": True, "title": "已放服", "versions": "v", "content": "c"}]}})
SENT.clear()
code, out = run_(N.cmd_notice, argparse.Namespace(env="gold", resend=True, apply=True))
check("钉钉:同一单之后已有通知发出 → 不补发过期的「即将开始」", not SENT and "跳过" in out)

# Feature: 盯盘取不到维护单(401 / 网络)持续 5 分钟 → 告警一次,恢复后重置
print("\n== 盯盘取数失败告警 ==")
reset({"gold": {"notice_pref": "auto"}})
SENT.clear()
seq = [(None, "401"), (None, "401"), (None, "401"), ({"x": 1}, None)]
P._detail_soft = lambda dd, env, mid: seq.pop(0)
P.STEP_POLL_INTERVAL = 0
P.ERR_ALERT_SECONDS = 0
P.B.drift_check = lambda env, tag, seen=None: None
d._fmt_progress = lambda o: ("进度", True)
code, out = run_(P.monitor_auto, d, "gold", 1957, 60, None)
check("401 持续 → 只告警一次,写明更新哪个凭据", sum("取不到进度" in t for t in SENT) == 1
      and "X3_IGAME_TOKEN_GOLD" in d.state_get("gold", "notices")[-1]["versions"])

WD.HB_FILE.unlink(missing_ok=True)
TMP.unlink(missing_ok=True)
# 2026-11-05 用户:群消息里的处置写可读判据(什么问题、大概怎么处理),命令行只留在终端
CLI = ("deploy_cli", "--env", "--apply", "--mark-ok", "--restore-flow", "audit ", "verify ")
leaked = [t.split("\n", 1)[0] + " ← " + next(c for c in CLI if c in t) for t in ALL_TEXT if any(c in t for c in CLI)]
check("群消息不含命令行(共核对 %d 条)" % len(ALL_TEXT), ALL_TEXT and not leaked)
for x in leaked:
    print("    " + x)
# HALT_GUIDE 按关键词匹配 pipeline 的 _halt 原因:pipeline 改措辞会悄悄落到兜底处置
import re
src = Path(P.__file__).read_text(encoding="utf-8")
halts = re.findall(r'\b_halt\(\s*"([^"]+)"', src)
calls = re.findall(r"\b_halt\(", src)
check("pipeline 的 _halt 原因都是字面串(f-string / 变量会让下面的关键词核对悄悄漏检)",
      len(calls) - 1 == len(halts))  # -1:def _halt( 本身
unguided = [h for h in halts if not any(k in h for k, _, _ in N.HALT_GUIDE)]
check("pipeline 每个中止原因都命中 HALT_GUIDE(共 %d 处)" % len(halts), halts and not unguided)
for x in unguided:
    print("    " + x)


def guide_key(reason):
    return next(k for k, _, _ in N.HALT_GUIDE if k in reason)


# review 2026-11-11 #3:只核「命中了某个关键词」不够,要命中对的那条(取不到 service 列表 ≠ 验活没通过)
want = {"起服失败": "起服失败", "盯盘时限": "盯盘时限", "已被中断": "被中断", "service 列表": "service 列表",
        "收尾验活未全通过": "验活"}
got = {w: next((guide_key(h) for h in halts if w in h), None) for w in want}
check("每个中止原因命中的是对应的处置条目", got == want)
_, body_, *_ = N.halt_message("gold", 1, next(h for h in halts if "service 列表" in h))
check("取不到 service 列表 → 处置是核对本单涉及的服,不是「核对没通过验活的服」",
      "维护单" in body_ and "没通过验活" not in body_)
print("\n" + ("ALL PASS" if allok else "HAS FAIL"))
sys.exit(0 if allok else 1)
