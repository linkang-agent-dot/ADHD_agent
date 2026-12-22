# pyright: reportOptionalSubscript=false, reportOptionalMemberAccess=false, reportOptionalIterable=false, reportOptionalCall=false, reportOperatorIssue=false, reportArgumentType=false, reportCallIssue=false
# 测试脚本:导入必须在 sys.path 设置之后;断言用 % 格式化、fixture 用 dict(env=...) 写法,
# 都与门禁脚本本身保持一致,不为风格改写(曾因逐条改写误改断言文案)。
# ruff: noqa
# 测试脚本大量操作 mock 返回的 Optional 结构(load_state() / re.search().group()),不为此加类型断言
"""门禁单元测试:网络全部 mock,不发任何 iGame / Loki 请求。

覆盖:
  1) run --resume 不带 --apply 零写请求
  2) 阶段完成与否实时问 iGame;轮次生命周期(单 active / abort 留痕 / 旧格式迁移 / 全 END 自动 done)
  3) gold 上 run 发单硬封(不认 --force)
  4) run 走 iGame 自动分批(batch_info):结果校验、逐批排时刻、只盯不 next
  5) run 接入 round:有轮次即为下一阶段(无参数),提交即登记,完成与否问 iGame
  6) interrupt 只允许在停服之前或启服成功之后
  7) argparse 层:文档里让人加的参数必须真的注册;log-ok 人工旁路必须 --note

运行:python test_gate.py    退出码 0 = 全过
"""
import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

import deploy_cli as d
import pipeline as p
import rounds as r
import verify as v


def _no_loki(*a, **k):
    raise AssertionError("未 mock 的 Loki 查询")


v.loki_query = v.loki_series = _no_loki  # 单测绝不打真实 Loki;需要的用例各自替换

import notice as _notice
import observe as _observe


def _no_dingtalk(argv):
    raise AssertionError("未 mock 的钉钉通知:单测绝不发真实群")


_notice._node = _no_dingtalk
import record as _record

_record._write = lambda row: {"url": "stub"}  # 绝不写真实 Sheets(put() 吞异常,抛错桩拦不住,只能换成假实现)
import kadmin as _kadmin
import pipeline as _pipeline

_kadmin.query_apps = lambda env: {}  # 验活的 kadmin 佐证一律「无容器」,不打真实 kadmin;需要的用例各自替换
_pipeline.LOKI_COOLDOWN = 0  # 熔断是模块级状态,用例之间不能互相影响
# 收尾的部署后监控在 test_closed_loop.py 测;这里的用例只关心门禁与验活,监控直接给 PASS
_observe.watch = lambda env, recs, stop_ts, serve_ts, checkpoints, **k: {"result": "PASS", "problems": []}

# ---- 假 kadmin:构建工作流开关 + 构建记录 ----
KA = {}  # active / hist_seq(每次查 history 弹一个,最后一个常驻)/ put_fail / puts


def ka_reset(active=1, hist=None, put_fail=None, exec_fail=None):
    KA.clear()
    KA.update(active=active, hist_seq=[hist or [kb(500, "success")]], put_fail=put_fail, puts=[],
              exec_fail=exec_fail, execs=[])


def kb(hid, status, branch="master"):
    return {"workflowExecuteHistoryId": hid, "status": status, "sign": branch, "commitId": "c%011d" % hid,
            "tasks": [{"createdAt": 1, "updatedAt": 2}]}


def fake_ka(path, body):
    if path.endswith("/query"):
        return {"success": True, "info": {"list": [{"id": 1345, "name": bg.BUILD_WORKFLOW["master"],
                                                     "activeStatus": KA["active"]}]}}
    if path.endswith("/execute"):
        KA["execs"].append(body["srcTarget"])
        if KA["exec_fail"]:
            return {"success": True, "info": {"nameStatus": [{"status": False}]}}
        return {"success": True, "info": {"nameStatus": [{"status": True, "workflowExecuteHistoryId": 900}]}}
    seq = KA["hist_seq"]
    return {"success": True, "info": {"list": seq.pop(0) if len(seq) > 1 else seq[0]}}


def fake_web_put(path, form):
    KA["puts"].append(form["activeStatus"])
    if KA["put_fail"]:
        return {"success": False, "error": KA["put_fail"]}
    KA["active"] = form["activeStatus"]
    return {"success": True}


def _no_kadmin(*a, **k):
    raise AssertionError("未 mock 的 kadmin 请求")


import base64 as _b64
import os as _os
import build_gate as bg


def fake_jwt(exp):
    return "x." + _b64.urlsafe_b64encode(json.dumps({"exp": exp}).encode()).decode().rstrip("=") + ".y"


REAL_WEB_PUT, REAL_CURL_JSON = bg._web_put, d.curl_json
bg._ka = bg._web_put = _no_kadmin
bg.WAIT_POLL = bg.REPLAY_WAIT = 0

# ---- 假 jolt:X3导配置 的最近构建(每次查弹一个,最后一个常驻)+ Jenkins 队列 ----
JOLT = {}


def jolt_reset(seq=None, queued=None, fail=None, hooks=None):
    """hooks = {第几次调用: fn}:在那次 jolt 查询时模拟「等待期间」别处发生的事。"""
    JOLT.clear()
    JOLT.update(seq=list(seq or [[]]), queued=queued or [], fail=fail, calls=0, hooks=dict(hooks or {}))


def jb(num, branch="master", result=None):
    return {"number": num, "result": result, "params": {"branch": branch}}


def fake_jolt(path, params):
    JOLT["calls"] += 1
    hook = JOLT["hooks"].pop(JOLT["calls"], None)
    if hook:
        hook()
    if JOLT["fail"]:
        raise RuntimeError(JOLT["fail"])
    if path == "/api/nodes":
        return {"instances": [{"jenkins": "default", "running": [], "queued": JOLT["queued"]}]}
    seq = JOLT["seq"]
    return {"builds": (seq.pop(0) if len(seq) > 1 else seq[0])[:params["limit"]]}


jolt_reset()
bg._jolt = fake_jolt
REAL_ASK_WAIT = bg._ask_wait
ASK = []  # 每次询问弹一个答案(True = 等);空 = 默认等
bg._ask_wait = lambda pend: ASK.pop(0) if ASK else True
HEADS = [{"master": "m0", "master_bugfix": "b0"}]  # 假远端:remote_heads() 返回 HEADS[0](None = ls-remote 失败)
REAL_REMOTE_HEADS = bg.remote_heads
bg.remote_heads = lambda: HEADS[0] and dict(HEADS[0])
_os.environ["X3_KADMIN_WEB_TOKEN"] = fake_jwt(int(time.time()) + 3 * 86400)


def kadmin_frozen(env, hid=500):
    """已冻结且 master = 构建 hid 的现场(假 kadmin + 本地记录)。"""
    bg._ka, bg._web_put = fake_ka, fake_web_put
    ka_reset(active=0, hist=[kb(hid, "success")])
    bg._rec_put({"wf_id": 1345, "wf_name": "wf", "tag": "master", "by_us": True, "ts": 1,
                 "holders": ["deploy:" + env], "build": {"hid": hid, "commit": "c%011d" % hid, "updated": 2}})

TMP = Path(tempfile.gettempdir()) / "_x3_deploy_gate_test_state.json"
d.STATE_FILE = TMP
FREEZE = Path(tempfile.gettempdir()) / "_x3_deploy_gate_test_freeze.json"
bg.FREEZE_FILE = FREEZE

allok = True


def setstate(obj):
    """状态文件与冻结记录一起重置(冻结记录在独立文件里)。"""
    TMP.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
    FREEZE.unlink(missing_ok=True)


def check(title, cond):
    global allok
    allok &= bool(cond)
    print(("  [PASS] " if cond else "  [FAIL] ") + title)


def exit_code(fn, *a):
    """跑 fn,返回 SystemExit 的 code;正常返回记为 None。"""
    try:
        fn(*a)
    except SystemExit as e:
        return e.code
    return None


def ns(**kw):
    base = dict(env="beta", apply=False, force=False, force_reason="")
    base.update(kw)
    return argparse.Namespace(**base)


# ---- 假网络:按路由返回,记录所有写请求 ----
WRITES = []
WRITE_ARGS = []  # (route, body, path_args)
DETAIL = {}  # mid -> 维护单详情 data


def platform_batches(body):
    """模拟 iGame 自动分批:服对为单元,按 batchLimit(service 数)切。"""
    ids = sorted(body["serverIds"].split(","), key=int)  # 数值序保证 play N 先于 map N+1
    units, used = [], set()
    for i in ids:
        if i in used:
            continue
        pair = [i, str(int(i) + 1)] if int(i) % 2 == 0 and str(int(i) + 1) in ids and int(i) < 900 else [i]
        used.update(pair)
        units.append(pair)
    out, cur = [], []
    for u in units:
        if cur and len(cur) + len(u) > body["batchLimit"]:
            out.append(cur)
            cur = []
        cur += u
    out.append(cur)
    tn = lambda i: "KvkMapService" if int(i) >= 900 else ("MapService" if int(i) % 2 else "PlayService")
    return [{"batchNum": k + 1, "batchType": 1, "serverIds": [{"id": i, "typeName": tn(i)} for i in b]}
            for k, b in enumerate(out)]


BATCH_FN = [platform_batches]  # 可替换成返回异常结果的版本


def fake_ark(env, route, body=None, method=None, path_args=None, timeout=40):
    if route == d.R_BATCH_INFO:  # POST 但只计算不落库,不算写请求
        return {"success": True, "data": BATCH_FN[0](body)}
    if route == d.R_BATCH_LIMIT_RANGE:
        return {"success": True, "data": {"min": 1, "max": 500, "defaultValue": 8}}
    if method != "GET":
        WRITES.append(route)
        WRITE_ARGS.append((route, body, path_args))
        return {"success": True, "data": {"id": 999}}
    if route == d.R_CURRENT:
        return {"success": True, "data": None}
    if route == d.R_DETAIL:
        return {"success": True, "data": DETAIL.get(str((path_args or {}).get("id")))}
    if route == d.R_SERVERS:
        return {"success": True, "data": {"c1": {
            "PlayService": [{"id": str(i), "typeName": "PlayService", "typeId": 1, "clusterName": "c1"}
                            for i in (330, 340, 350)],
            "MapService": [{"id": str(i), "typeName": "MapService", "typeId": 2, "clusterName": "c1"}
                           for i in (331, 341, 351)],
            "KvkMapService": [{"id": str(i), "typeName": "KvkMapService", "typeId": 3, "clusterName": "c1"}
                              for i in (902, 903)],
        }}}
    raise AssertionError("未 mock 的路由 " + route)


DETAIL_SEQ = []  # monitor_auto 逐轮取到的维护单详情(dict 或 "401")


def fake_curl_json(url, body=None, headers=None, method=None, timeout=40):
    if d.R_BATCH_NEXT in url:
        WRITES.append(url)
        return {"success": True}
    x = DETAIL_SEQ.pop(0)  # _detail_soft 直接走 curl_json
    return {"code": "401"} if x == "401" else {"success": True, "data": x}


d.ark = fake_ark
d.curl_json = fake_curl_json
d.igame_headers = lambda env: {}
d._load_dotenv = lambda override=False: None
p.STEP_POLL_INTERVAL = 0


def order(*batch_status, curr=None, nxt=None, serving=None):
    return {"batches": [{"id": i, "status": s, "servingTime": serving} for i, s in enumerate(batch_status)],
            "currBatchId": 0, "currBatchStatus": curr, "currBatchNextStatus": nxt}


def active(phases, **kw):
    r_ = {"id": "r1", "tag": "dev", "status": "active", "started": 1, "phases": phases}
    r_.update(kw)
    return r_


# =====================================================================
print("=== 1) _order_end_status:全批 END 才算结束 ===")
check("全部 10 → 结束", r._order_end_status(order(10, 10))[0] is True)
check("一批 10 一批 4 → 未结束", r._order_end_status(order(10, 4))[0] is False)
check("无批次 → 未结束", r._order_end_status(order())[0] is False)
check("data=None → 未结束", r._order_end_status(None)[0] is False)

print("\n=== 2) 阶段完成与否实时问 iGame,本地不存 end_ts ===")
NOW_MS = int(time.time() * 1000)
DETAIL["101"] = order(10, serving=NOW_MS - 600_000)  # 10 分钟前放服
DETAIL["102"] = order(4, curr=4)
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "101"}})]}})
rr = r._active("beta")
check("维护单全批 END → 阶段完成", bool(r._phase_done("beta", rr, "kvkmap-1")))
check("下一阶段 = kvkmap-2", r._next_phase("beta", rr) == "kvkmap-2")
bl = r._phase_blockers("beta", "kvkmap-2")
check("前序 END 但未验活 → kvkmap-2 被拦,提示 verify-phase",
      any("验活未通过" in w and "verify-phase" in h for w, h in bl))
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "101", "verified_ok_ts": 1}})]}})
check("前序 END 且已验活 → kvkmap-2 无阻塞", r._phase_blockers("beta", "kvkmap-2") == [])
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "102"}})]}})
rr = r._active("beta")
check("维护单停在「停服」→ 阶段未完成", not r._phase_done("beta", rr, "kvkmap-1"))
check("下一阶段仍是 kvkmap-1", r._next_phase("beta", rr) == "kvkmap-1")
check("前序未 END → kvkmap-2 被拦", any("尚未全批 END" in w for w, _ in r._phase_blockers("beta", "kvkmap-2")))

print("\n=== 3) 轮次生命周期:单 active、abort 留痕、旧格式迁移 ===")
rc = exit_code(r.cmd_round, ns(action="start", tag="dev", note=""))
check("已有 active → start 拒绝 exit 4", rc == d.GATE_EXIT)
rc = exit_code(r.cmd_round, ns(action="abort", reason=""))
check("abort 无 --reason → exit 1", rc == 1)
rc = exit_code(r.cmd_round, ns(action="abort", reason="测试作废"))
check("abort 带理由 → aborted 且无 active",
      rc is None and r._rounds("beta")[0]["status"] == "aborted" and not r._active("beta"))
rc = exit_code(r.cmd_round, ns(action="start", tag="dev", note=""))
check("作废后可以 start,历史保留两条",
      rc is None and r._active("beta").get("tag") == "dev" and len(r._rounds("beta")) == 2)
setstate({"beta": {"round": {"ts": 1, "tag": "old", "phases": {"kvkmap-1": {"end_ts": 1, "maintain_id": "101"}}}}})
lst = r._rounds("beta")
check("旧格式 state[round] → 迁移为一条 aborted 历史并删旧键",
      len(lst) == 1 and lst[0]["status"] == "aborted" and lst[0]["tag"] == "old"
      and not d.load_state()["beta"].get("round"))

print("\n=== 4) 六步全 END 且全部验活 → 轮次自动收尾 done ===")
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({k: {"maintain_id": "101"} for k in r.PHASE_KEYS})]}})
check("六步全 END 但未验活 → 不收尾,仍 active",
      not r._settle("beta", r._active("beta")) and r._active("beta")
      and r._unverified("beta", r._active("beta")) == r.PHASE_KEYS)
check("此时 run 不认 --force,exit 4(只能 verify-phase 或 abort)",
      exit_code(p.enforce_round_gate, d, ns(force=True, force_reason="x"), []) == d.GATE_EXIT)
setstate({"beta": {"rounds": [active({k: {"maintain_id": "101", "verified_ok_ts": 1} for k in r.PHASE_KEYS})]}})
check("_settle → done,且不再有 active",
      r._settle("beta", r._active("beta")) and r._rounds("beta")[0]["status"] == "done" and not r._active("beta"))

print("\n=== 5) run --resume 不带 --apply:不得发任何写请求 ===")
WRITES.clear()
DETAIL["658"] = order(4, curr=4, nxt=6)
run_args = ns(resume="658", servers=None, tag=None, total_timeout=5)
rc = exit_code(p.cmd_run, run_args)
check("dry-run 正常返回", rc is None)
check("零写请求(未触发 next)", WRITES == [])

print("\n=== 6) gold 发单硬封(不认 --force)===")
setstate({})
_gold_locked = d.GOLD_WRITE_LOCKED
d.GOLD_WRITE_LOCKED = True

WRITES.clear()
new_args = ns(env="gold", apply=True, resume=None, servers="330", tag="master", stop_in=4,
              maintain_min=5, countdown="", cover_min=0, clear_zombie=False, close_ops_alert=False,
              interval=0, batch_limit=None, force_update=False, command="", remark="",
              region="201", total_timeout=5)
rc = exit_code(p.cmd_run, new_args)
check("run --apply on gold → exit 4 且零写请求", rc == d.GATE_EXIT and WRITES == [])

WRITES.clear()
rc = exit_code(p.cmd_run, ns(env="gold", apply=True, resume="658", servers=None, tag=None, total_timeout=5))
check("run --resume --apply on gold → exit 4 且零写请求", rc == d.GATE_EXIT and WRITES == [])
d.GOLD_WRITE_LOCKED = _gold_locked

print("\n=== 7) iGame 自动分批:结果校验 ===")
recs = p.expand_servers(d, "beta", ["330", "340"])
check("330,340 展开为 4 个 service(各带 map)", len(recs) == 4)
check("正常分批通过校验", len(p.fetch_batches(d, "beta", recs, 2)) == 2)

BATCH_FN[0] = lambda body: [{"batchNum": 1, "batchType": 1, "serverIds": [
    {"id": "330", "typeName": "PlayService"}, {"id": "341", "typeName": "MapService"}]},
    {"batchNum": 2, "batchType": 1, "serverIds": [
    {"id": "340", "typeName": "PlayService"}, {"id": "331", "typeName": "MapService"}]}]
check("平台把服对拆进两批 → 拒绝提交(exit 1)", exit_code(p.fetch_batches, d, "beta", recs, 8) == 1)
BATCH_FN[0] = lambda body: platform_batches(body)[:1]
check("平台返回少了 service → 拒绝提交(exit 1)", exit_code(p.fetch_batches, d, "beta", recs, 2) == 1)
BATCH_FN[0] = platform_batches

print("\n=== 8) 逐批排时刻(对照前端 setConfigData)===")
def run_new(servers, **kw):
    a = dict(env="beta", apply=True, resume=None, servers=servers, tag="dev", stop_in=4,
             maintain_min=2, interval=0, batch_limit=2, countdown="", cover_min=0, clear_zombie=False,
             close_ops_alert=False, force_update=False, command="", remark="",
             region="201", total_timeout=5)
    a.update(kw)
    return ns(**a)

recs3 = p.expand_servers(d, "beta", ["330", "340", "350"])
bs = p.fetch_batches(d, "beta", recs3, 2)
pl = p.build_payload(d, "beta", recs3, bs, run_new("", countdown="5,1"))
b = pl["batches"]
M = 60 * 1000
check("3 批", len(b) == 3 and pl["batchNumber"] == 3)
check("第 1 批:stop = notify + 5 分钟倒计时", b[0]["stopTime"] - b[0]["notifyTime"] == 5 * M)
check("每批 serving = stop + 2 分钟", all(x["servingTime"] - x["stopTime"] == 2 * M for x in b))
check("间隔 0:下一批 stop = 上一批 serving", all(b[k + 1]["stopTime"] == b[k]["servingTime"] for k in range(2)))
check("首批时间取整到分钟", b[0]["notifyTime"] % M == 0)
check("servers = 各批 batchServers 拼接", len(pl["servers"]) == 6)
check("默认自动模式", pl["autoProcess"] == 1)
check("类型顺序 map 先 play 后", pl["serverTypeNameOrder"] == "MapService,PlayService")
pf2 = p.build_payload(d, "beta", recs3, bs, run_new("", force_update=True))
check("强更:所有批次 servingTime = 最后一批", len({x["servingTime"] for x in pf2["batches"]}) == 1)

print("\n=== 9) run 多服 ===")
WRITES.clear()
rc = exit_code(p.cmd_run, run_new("330,340,350", apply=False))
check("多服 dry-run → 正常返回且零写请求", rc is None and WRITES == [])

print("\n=== 9b) run 接入 round:有轮次即为下一阶段,不用也不能指定 ===")
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({})]}})
WRITES.clear()
rc = exit_code(p.cmd_run, run_new("902", apply=False))
check("有 active 轮次 → 自动作为 kvkmap-1,放行到 dry-run,零写", rc is None and WRITES == [])
rc = exit_code(p.cmd_run, run_new("902", apply=False, tag="master"))
check("tag 与轮次不一致 → exit 1", rc == 1 and WRITES == [])
DETAIL["103"] = order(10, serving=NOW_MS)  # 刚放服
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({k: {"maintain_id": "103"} for k in ("kvkmap-1", "kvkmap-2", "center", "canary")})]}})
rc = exit_code(p.cmd_run, run_new("330", apply=False))
check("下一阶段 full,canary 刚放服未满 5 分钟且未 log-ok → exit 4", rc == d.GATE_EXIT and WRITES == [])
rc = exit_code(p.cmd_run, run_new("330", apply=False, force=True, force_reason="彩排"))
check("--force --force-reason 越过 → 放行并留痕", rc is None and bool(d.load_state().get("_force_log")))
setstate({})
rc = exit_code(p.cmd_run, run_new("330", apply=False))
check("没开 round → 普通部署,放行", rc is None)

print("\n=== 10) 自动模式盯盘:只盯不 next ===")
def od(*sts, status=6, exc=None, nxt=None):
    return {"status": status, "autoException": 1 if exc else 0, "autoExceptionDetail": exc,
            "currBatchNextStatus": nxt, "batches": [{"id": i, "batchNumber": i + 1, "status": x}
                                                     for i, x in enumerate(sts)]}
WRITES.clear()
DETAIL_SEQ[:] = [od(1, 1), "401", od(11, 1, exc="kadmin URL 未配置", nxt=4), od(6, 1), od(10, 10)]
rc = exit_code(p.monitor_auto, d, "beta", 700, 60)
check("401 与平台异常都不退出,盯到全批 END", rc is None and DETAIL_SEQ == [])
check("全程零 next 调用", WRITES == [])
DETAIL_SEQ[:] = [od(4, 1), od(4, 1, status=7)]
check("维护单被中断 → 停止(exit 2)", exit_code(p.monitor_auto, d, "beta", 700, 60) == 2)

print("\n=== 11) interrupt 窗口:停服前 / 启服成功后才放行 ===")
LOKI_OK = [True]
REAL_VERIFY_SERVICES, REAL_VERIFY_DETAIL = p.verify_services, p.verify_detail
p.verify_services = lambda d_, env, recs, since, grace=None, allow_kadmin=True: (
    LOKI_OK[0] and (VS_KADMIN.append(allow_kadmin) or True), ["  (mock loki %s)" % LOKI_OK[0]])
VS_KADMIN = []
p.verify_detail = lambda d_, env, recs, since, grace=None: {
    str(x["id"]): ("ok" if LOKI_OK[0] else "missing", "  (mock loki %s)" % LOKI_OK[0]) for x in recs}
def iorder(st, servers=True):
    b = {"id": 0, "status": st, "stopTime": 1000}
    if servers:
        b["batchServers"] = [{"serverId": "330", "serverTypeName": "PlayService"}]
    return {"batches": [b], "currBatchId": 0, "currBatchStatus": st, "currBatchNextStatus": None}
setstate({})
for st, name in ((4, "停服"), (13, "备份数据库"), (5, "清理僵尸玩家"), (6, "启动服务器")):
    DETAIL["800"] = iorder(st); WRITES.clear()
    rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=True))
    check("批次在「%s」→ 拒绝 exit 4 零写" % name, rc == d.GATE_EXIT and WRITES == [])
for st, name in ((1, "未开始"), (2, "聊天广播"), (3, "停服前保护罩")):
    DETAIL["800"] = iorder(st); WRITES.clear()
    rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=True))
    check("批次在「%s」→ 放行并真发中断" % name, rc is None and WRITES == [d.R_INTERRUPT])
DETAIL["800"] = iorder(7); WRITES.clear(); LOKI_OK[0] = True
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=True))
check("「测试」+ Loki 全起 → 放行", rc is None and WRITES == [d.R_INTERRUPT])
LOKI_OK[0] = False; WRITES.clear()
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=True))
check("「测试」但 Loki 缺锚点 → 拒绝 exit 4 零写", rc == d.GATE_EXIT and WRITES == [])
DETAIL["800"] = iorder(7, servers=False); WRITES.clear(); LOKI_OK[0] = True
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=True))
check("启服后但维护单无 batchServers → 无法验活,拒绝", rc == d.GATE_EXIT and WRITES == [])
DETAIL["800"] = iorder(4); WRITES.clear()
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=True, force=True, force_reason="演练"))
check("停服中 + --force --force-reason → 放行并留痕", rc is None and WRITES == [d.R_INTERRUPT]
      and bool(d.load_state().get("_force_log")))
DETAIL["800"] = iorder(4); WRITES.clear()
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="演练中断", apply=False))
check("停服中 dry-run 同样被拦(门禁在 --apply 之前)", rc == d.GATE_EXIT and WRITES == [])

print("\n=== 12) 轮次内 run 提交成功后自动登记阶段 → 维护单 ===")
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({})]}})
WRITES.clear()
LOKI_OK[0] = True
DETAIL_SEQ[:] = [od(10)]
rc = exit_code(p.cmd_run, run_new("902", apply=True))
ph = r._active("beta").get("phases", {})
check("提交后 phases[kvkmap-1].maintain_id = 999(fake submit 返回的 id)",
      rc is None and str(ph.get("kvkmap-1", {}).get("maintain_id")) == "999")
check("只发了一次 submit,零 next", WRITES == [d.R_SUBMIT])
check("收尾验活通过 → phases[kvkmap-1].verified_ok_ts 已写", bool(ph.get("kvkmap-1", {}).get("verified_ok_ts")))

setstate({"beta": {"rounds": [active({})]}})
WRITES.clear(); LOKI_OK[0] = False
DETAIL_SEQ[:] = [od(10)]
rc = exit_code(p.cmd_run, run_new("902", apply=True))
ph = r._active("beta").get("phases", {})
check("收尾验活失败 → exit 2,已登记单但不写 verified_ok_ts",
      rc == 2 and str(ph.get("kvkmap-1", {}).get("maintain_id")) == "999"
      and not ph.get("kvkmap-1", {}).get("verified_ok_ts"))
LOKI_OK[0] = True
DETAIL["999"] = iorder(10)
DETAIL_SEQ[:] = [od(10)]
rc = exit_code(p.cmd_run, ns(resume="999", apply=True, servers=None, tag=None, total_timeout=5))
check("run --resume --apply 续跑验活通过 → 补写 verified_ok_ts",
      rc is None and bool(r._active("beta")["phases"]["kvkmap-1"].get("verified_ok_ts")))

print("\n=== 13) argparse 层:文档里让人加的参数必须真的注册了 ===")
P = d.build_parser()
def parses(argv):
    try:
        return P.parse_args(argv)
    except SystemExit:
        return None
a = parses(["run", "--env", "beta", "--tag", "dev", "--servers", "330", "--force", "--force-reason", "彩排"])
check("run 接受 --force --force-reason(铁律 7 / gate_die 提示的越过方式)", a is not None and a.force and a.force_reason == "彩排")
check("run 没有 --phase / --no-round(一个 env 只做一件事)",
      parses(["run", "--env", "beta", "--tag", "dev", "--servers", "330", "--phase", "full"]) is None
      and parses(["run", "--env", "beta", "--tag", "dev", "--servers", "330", "--no-round"]) is None)
a = parses(["interrupt", "--env", "beta", "--id", "1", "--force", "--force-reason", "演练", "--apply"])
check("interrupt 接受 --force --force-reason --apply", a is not None and a.force and a.apply)
a = parses(["round", "abort", "--env", "beta", "--reason", "x"])
check("round abort --reason 可解析", a is not None and a.reason == "x")
check("round 不再有 done 子动作", parses(["round", "done", "--env", "beta"]) is None)
check("没有 next 子命令", parses(["next", "--env", "beta"]) is None)

print("\n=== 14) round log-ok 人工旁路必须留理由 ===")
r._DETAIL_CACHE.clear()
DETAIL["101"] = order(10, serving=NOW_MS - 600_000)
setstate({"beta": {"rounds": [active({k: {"maintain_id": "101"} for k in ("kvkmap-1", "kvkmap-2", "center", "canary")})]}})
rc = exit_code(r.cmd_round, ns(action="log-ok", note=""))
check("log-ok 无 --note → exit 1 且未标记", rc == 1 and not r._active("beta").get("canary_log_ok_ts"))
rc = exit_code(r.cmd_round, ns(action="log-ok", note="逐条看过 12 条 error,均为历史噪声"))
check("log-ok 带 --note → 标记并留痕", rc is None and (r._active("beta").get("canary_log_note") or "").startswith("人工:"))

print("\n=== 15) 阶段 ↔ 服范围校验(phase_server_problems)===")
def rec(i, t):
    return {"id": str(i), "typeName": t}
P_, M_, K_, C_ = "PlayService", "MapService", "KvkMapService", "CenterService"
RR = {"canary_server": "340", "flow_server": "350"}
psp = r.phase_server_problems
check("kvkmap 全是 KvkMapService → 通过", psp("beta", RR, "kvkmap-1", [rec(902, K_)]) == [])
check("kvkmap 混入 PlayService → 拦", psp("beta", RR, "kvkmap-2", [rec(902, K_), rec(330, P_)]) != [])
check("center 全是 CenterService → 通过", psp("beta", RR, "center", [rec(910, C_)]) == [])
check("center 混入 KvkMap → 拦", psp("beta", RR, "center", [rec(910, C_), rec(902, K_)]) != [])
check("canary 未登记验证服 → 拦", any("验证服未登记" in w for w, _ in psp("beta", {}, "canary", [rec(341, M_), rec(340, P_)])))
check("canary 恰好是登记的服(map+play)→ 通过", psp("beta", RR, "canary", [rec(341, M_), rec(340, P_)]) == [])
check("canary 多带了一个服 → 拦", psp("beta", RR, "canary", [rec(341, M_), rec(340, P_), rec(331, M_), rec(330, P_)]) != [])
check("canary 只有 play 半边 → 拦", psp("beta", RR, "canary", [rec(340, P_)]) != [])
check("full 含验证服的 map 半边 → 拦", psp("beta", RR, "full", [rec(331, M_), rec(330, P_), rec(341, M_)]) != [])
check("full 含导量服 → 拦", psp("beta", RR, "full", [rec(351, M_), rec(350, P_)]) != [])
check("full 未登记导量服 → 拦", any("导量服未登记" in w for w, _ in psp("beta", {"canary_server": "340"}, "full", [rec(330, P_)])))
check("full 不含两者 → 通过", psp("beta", RR, "full", [rec(331, M_), rec(330, P_)]) == [])
check("flow 恰好是导量服 → 通过", psp("beta", RR, "flow", [rec(351, M_), rec(350, P_)]) == [])
check("flow 给成别的服 → 拦", psp("beta", RR, "flow", [rec(341, M_), rec(340, P_)]) != [])

print("\n=== 16) 轮次内 run 按阶段校验 --servers ===")
DONE_V = {"maintain_id": "101", "verified_ok_ts": 1}
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({k: dict(DONE_V) for k in ("kvkmap-1", "kvkmap-2", "center")},
                                     canary_server="340", flow_server="350")]}})
WRITES.clear()
check("canary 阶段 --servers 330(不是登记的 340)→ exit 4 零写",
      exit_code(p.cmd_run, run_new("330", apply=False)) == d.GATE_EXIT and WRITES == [])
check("canary 阶段 --servers 340 → 放行", exit_code(p.cmd_run, run_new("340", apply=False)) is None)
check("canary 阶段 --servers 330 + --force --force-reason → 放行并留痕",
      exit_code(p.cmd_run, run_new("330", apply=False, force=True, force_reason="演练")) is None
      and "canary" in d.load_state()["_force_log"][-1]["what"])
setstate({"beta": {"rounds": [active({k: dict(DONE_V) for k in ("kvkmap-1", "kvkmap-2")})]}})
check("center 阶段给 KvkMap 服 → exit 4", exit_code(p.cmd_run, run_new("902", apply=False)) == d.GATE_EXIT)

print("\n=== 17) round attach:登记网页上发的维护单 ===")
def web_order(svcs, status=10, ver="dev", stop_ms=None):
    stop_ms = stop_ms or NOW_MS - 600_000
    return {"serverVersion": ver, "firstBatchStopTime": stop_ms,
            "batches": [{"id": 0, "status": status, "stopTime": stop_ms, "servingTime": stop_ms + 120_000,
                         "batchServers": [{"serverId": str(i), "serverTypeName": t} for i, t in svcs]}]}
DETAIL["701"] = web_order([(902, K_)])
DETAIL["702"] = web_order([(330, P_)])
DETAIL["703"] = web_order([(903, K_)], ver="master")
def attach(mid, env="beta", **kw):
    return exit_code(r.cmd_round, ns(env=env, action="attach", id=mid, **kw))
def phases(env="beta"):
    return r._active(env).get("phases", {})
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({})]}})
WRITES.clear()
check("attach 不加 --apply → 只打印,不登记", attach("701") is None and phases() == {})
check("attach --apply → 登记为 kvkmap-1,零 iGame 写请求",
      attach("701", apply=True) is None and str(phases()["kvkmap-1"]["maintain_id"]) == "701"
      and phases()["kvkmap-1"].get("attached") and WRITES == [])
check("同一张单重复 attach → exit 1", attach("701", apply=True) == 1)
check("kvkmap-2 attach PlayService 单(且 kvkmap-1 未验活)→ exit 4 不登记",
      attach("702", apply=True) == d.GATE_EXIT and "kvkmap-2" not in phases())
check("tag 与本轮不一致 → exit 1", attach("703", apply=True) == 1)
check("取不到 batchServers 的单 → exit 4(不认 force)",
      attach("7999", apply=True, force=True, force_reason="x") == d.GATE_EXIT)
setstate({"gold": {"rounds": [active({})]}})
check("gold 上 attach 只写本地,不受 GOLD_WRITE_LOCKED 影响",
      attach("701", env="gold", apply=True) is None and str(phases("gold")["kvkmap-1"]["maintain_id"]) == "701"
      and WRITES == [])
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "102"}})]}})
check("下一阶段已登记未 END 的单 → exit 4 不替换",
      attach("701", apply=True) == d.GATE_EXIT and str(phases()["kvkmap-1"]["maintain_id"]) == "102")
check("--force --force-reason → 替换并留痕",
      attach("701", apply=True, force=True, force_reason="原单已中断,网页重发") is None
      and str(phases()["kvkmap-1"]["maintain_id"]) == "701")

setstate({"beta": {"rounds": [active({}, started=int(time.time()))]}})
check("旧单(首批停服早于本轮开始)→ exit 4 不登记(gold tag 恒 master,区分不了新旧单)",
      attach("701", apply=True) == d.GATE_EXIT and phases() == {})
DETAIL["704"] = web_order([(903, K_)], stop_ms=NOW_MS - 700_000)
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "701", "verified_ok_ts": 1}})]}})
check("首批停服早于前序阶段放服 → exit 4", attach("704", apply=True) == d.GATE_EXIT and "kvkmap-2" not in phases())
DETAIL["705"] = web_order([(903, K_)], stop_ms=NOW_MS)
check("本轮新发的单 → 登记", attach("705", apply=True) is None and str(phases()["kvkmap-2"]["maintain_id"]) == "705")

print("\n=== 18) round verify-phase:已 END 阶段补 Loki 验活 ===")
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "701"}})]}})
LOKI_OK[0] = False
check("Loki 缺锚点 → exit 2 不登记",
      exit_code(r.cmd_round, ns(action="verify-phase")) == 2 and not phases()["kvkmap-1"].get("verified_ok_ts"))
LOKI_OK[0] = True
check("Loki 全起 → 登记 verified_ok_ts",
      exit_code(r.cmd_round, ns(action="verify-phase")) is None and phases()["kvkmap-1"].get("verified_ok_ts"))
check("验活后 kvkmap-2 无阻塞", r._phase_blockers("beta", "kvkmap-2") == [])
setstate({"beta": {"rounds": [active({k: {"maintain_id": "701"} for k in r.PHASE_KEYS})]}})
check("六步全 END,verify-phase 全通过 → 轮次收尾 done",
      exit_code(r.cmd_round, ns(action="verify-phase")) is None and r._rounds("beta")[0]["status"] == "done")

print("\n=== 19) verify:error 扫描覆盖 play+map;--mark-ok 窗口锚定 canary 单 ===")
import verify as v
FST = NOW_MS - 300_000
DETAIL["720"] = web_order([(341, M_), (340, P_)], stop_ms=FST)
ANCHOR_AT = [FST + 10_000]
QUERIES = []
def fake_loki(env, q, start, end, limit=500, **kw):
    QUERIES.append((q, start))
    if 'level="error"' in q:
        return [(NOW_MS * 1_000_000, {"serverid": "341"}, "NullReference at Foo 12")]
    off = 0 if v.ANCHOR_STOP in q else 5_000
    return [((ANCHOR_AT[0] + off) * 1_000_000, {"module": "m"}, "anchor")]
v.loki_query = fake_loki
def vargs(**kw):
    a = dict(server=None, since=600, limit=500, mark_ok=True, accept_errors=True)
    a.update(kw)
    return ns(**a)
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({**{k: dict(DONE_V) for k in ("kvkmap-1", "kvkmap-2", "center")},
                                      "canary": {"maintain_id": "720"}}, canary_server="340")]}})
rc = exit_code(v.cmd_verify, vargs())
qe = [q for q, _ in QUERIES if 'level="error"' in q]
check("--mark-ok 锚点晚于 canary 停服 → 标记通过", rc is None and r._active("beta").get("canary_log_ok_ts"))
check("有 error 靠 --accept-errors 放行 → canary_log_note 留痕条数(复盘能区分机器放行)",
      "1 条 error 人工看过放行(--accept-errors)" in r._active("beta").get("canary_log_note", ""))
last_force = (d.load_state().get("_force_log") or [{}])[-1]
check("--accept-errors 同时进 _force_log(note 会被下一次 --mark-ok 覆盖,_force_log 不会)",
      last_force.get("env") == "beta" and "--accept-errors" in last_force.get("what", ""))
check("error 扫描用 serverid=~\"340|341\"", len(qe) == 1 and 'serverid=~"340|341"' in qe[0])
check("所有查询窗口起点 = canary 首批停服 - 60s", {s for _, s in QUERIES} == {FST // 1000 - 60})
r._active("beta").pop("canary_log_ok_ts", None)
setstate({"beta": {"rounds": [active({**{k: dict(DONE_V) for k in ("kvkmap-1", "kvkmap-2", "center")},
                                      "canary": {"maintain_id": "720"}}, canary_server="340")]}})
ANCHOR_AT[0] = FST - 40_000
check("锚点早于 canary 停服时刻(更早的重启)→ exit 4 不标记",
      exit_code(v.cmd_verify, vargs()) == d.GATE_EXIT and not r._active("beta").get("canary_log_ok_ts"))
check("--mark-ok 查的不是登记的验证服 → exit 1", exit_code(v.cmd_verify, vargs(server="330")) == 1)
QUERIES.clear()
check("不带 --mark-ok 窗口仍按 --since", exit_code(v.cmd_verify, vargs(mark_ok=False, server="330")) is None
      and QUERIES and all(abs(s - (time.time() - 600)) < 10 for _, s in QUERIES))

print("\n=== 20) 盯盘总超时默认按时刻表推算 ===")
t = p.auto_timeout([{"servingTime": NOW_MS + 3_600_000}, {"servingTime": NOW_MS + 600_000}])
check("最后一批放服 1h 后 → 约 1h + 30min 余量", abs(t - (3600 + p.MONITOR_MARGIN_SECONDS)) <= 5)
check("拿不到 servingTime → 回退 3600", p.auto_timeout([]) == p.MONITOR_FALLBACK_SECONDS)
setstate({})
check("--total-timeout 不给时 dry-run 正常", exit_code(p.cmd_run, run_new("330", apply=False, total_timeout=None)) is None)

print("\n=== 21) argparse:新增参数已注册 ===")
a = parses(["round", "attach", "--env", "gold", "--id", "701", "--apply"])
check("round attach --id --apply 可解析", a is not None and a.id == "701" and a.apply)
check("round verify-phase 可解析", parses(["round", "verify-phase", "--env", "gold"]) is not None)
a = parses(["run", "--env", "beta", "--tag", "dev", "--servers", "330"])
check("run --total-timeout 默认 None(按时刻表推算)", a is not None and a.total_timeout is None)

print("\n=== 22) 盯盘逐批验活:批次过「启动服务器」就查 Loki,Start Failed 立即停 ===")
import re as _re
SVC = {}   # serverid -> ok / failed / missing / fail_then_ok / late(第 2 次查询起才有 Success,模拟采集迟到)
UP = set()  # 对端打过 OnServiceUp ServiceID: <sid> 的 sid
LQ = []
CALLS = {}
def fake_loki_batch(env, q, start, end, limit=500, **kw):
    if "OnServiceUp" in q:
        peer = _re.search(r'serverid="(\d+)"', q).group(1)
        sid = _re.search(r'ServiceID: (\d+)', q).group(1)
        line = "OnServiceUp, ServerID: x, ServiceType: x, ServiceID: %s" % sid
        return [(NOW_MS * 1_000_000, {"serverid": peer}, line)] if sid in UP else []
    sids = tuple(_re.search(r'serverid=~"([\d|]+)"', q).group(1).split("|"))
    LQ.append(sids)
    rows = []
    for sid in sids:
        CALLS[sid] = CALLS.get(sid, 0) + 1
        ok = (NOW_MS * 1_000_000, {"serverid": sid}, "******** Server Start Success ********")
        bad = ((NOW_MS - 30_000) * 1_000_000, {"serverid": sid}, "******** Server Start Failed ******** InitReload md5")
        mode = SVC.get(sid, "ok")
        if mode == "late":
            mode = "ok" if CALLS[sid] >= 2 else "missing"
        rows += {"ok": [ok], "failed": [bad], "missing": [], "fail_then_ok": [bad, ok]}[mode]
    return sorted(rows, key=lambda x: x[0])
v.loki_query = fake_loki_batch
def obs(*specs, status=6):
    tn = lambda i: "MapService" if int(i) % 2 else "PlayService"
    return {"status": status, "autoException": 0, "batches": [
        {"id": k, "batchNumber": k + 1, "status": st, "stopTime": NOW_MS - 120_000,
         "batchServers": [{"serverId": s, "serverTypeName": tn(s)} for s in ids]}
        for k, (st, ids) in enumerate(specs)]}
B1, B2 = ["331", "330"], ["341", "340"]
WRITES.clear(); LQ.clear(); SVC.clear(); SVC["331"] = "failed"
DETAIL_SEQ[:] = [obs((7, B1), (1, B2))]
check("第 1 批到「测试」且 331 Start Failed → 立即停(exit 2),不等后续批次,零写",
      exit_code(p.monitor_auto, d, "beta", 1924, 60) == 2 and WRITES == [] and DETAIL_SEQ == [])
LQ.clear(); SVC.clear()
DETAIL_SEQ[:] = [obs((7, B1), (4, B2)), obs((10, B1), (10, B2))]
check("两批都起服成功 → 盯到全批 END", exit_code(p.monitor_auto, d, "beta", 1924, 60) is None)
check("每批一次 Loki 查询(serverid=~ 整批),已确认的批不重复查", LQ == [("331", "330"), ("341", "340")])
LQ.clear(); SVC.clear(); SVC["331"] = "failed"
DETAIL_SEQ[:] = [obs((4, B1)), obs((4, B1), status=7)]
check("批次还在「停服」不查 Loki(没到启服后)", exit_code(p.monitor_auto, d, "beta", 1924, 60) == 2 and LQ == [])
SVC.clear(); SVC["331"] = "fail_then_ok"
DETAIL_SEQ[:] = [obs((10, B1))]
check("先 Failed 后被重试拉起(最近一条是 Success)→ 不停", exit_code(p.monitor_auto, d, "beta", 1924, 60) is None)
SVC.clear(); SVC["331"] = "missing"
_grace = p.BATCH_VERIFY_GRACE
p.BATCH_VERIFY_GRACE = 0
DETAIL_SEQ[:] = [obs((7, B1)), obs((10, B1))]
check("缺 Start Success 但无 Start Failed → 宽限后只告警不停(采集迟到)",
      exit_code(p.monitor_auto, d, "beta", 1924, 60) is None)
p.BATCH_VERIFY_GRACE = _grace
SVC.clear()

print("\n=== 23) interrupt 必须带 --reason(iGame 接口必填)===")
setstate({})
DETAIL["800"] = iorder(1); WRITES.clear(); WRITE_ARGS.clear()
check("interrupt 无 --reason → exit 1 零写", exit_code(d.cmd_interrupt, ns(id="800", reason="", apply=True)) == 1
      and WRITES == [])
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="第3批起服失败 止损", apply=True))
route, body, pa = WRITE_ARGS[-1] if WRITE_ARGS else (None, None, {})
check("reason 同时走 query(urlencode)与 body", rc is None and route == d.R_INTERRUPT and "?reason={reason}" in route
      and pa.get("reason") == "%E7%AC%AC3%E6%89%B9%E8%B5%B7%E6%9C%8D%E5%A4%B1%E8%B4%A5%20%E6%AD%A2%E6%8D%9F"
      and body == {"reason": "第3批起服失败 止损"})
a = parses(["interrupt", "--env", "gold", "--id", "1924", "--reason", "x", "--apply"])
check("interrupt --reason 可解析", a is not None and a.reason == "x")

print("\n=== 24) recover:拉起已从可维护列表消失的下线服 ===")
hb = {"1910": "hA", "1920": "hA", "1930": "hB", "1940": "hA"}
check("同宿主机不同批,每批不超过上限",
      p.plan_recover_batches(["1910", "1920", "1930", "1940"], hb, 2) == [["1910", "1930"], ["1920"], ["1940"]])
check("上限 4 也不把同宿主机放进一批",
      all(len({hb[x] for x in bt}) == len(bt) for bt in p.plan_recover_batches(list(hb), hb, 4)))
HOSTS = {"1910": "x3-prod-gs-030-sv-x3a3", "1911": "x3-prod-gs-030-sv-x3a3",
         "1920": "x3-prod-gs-030-sv-x3a3", "1921": "x3-prod-gs-030-sv-x3a3",
         "1930": "x3-prod-gs-031-sv-x3a3", "1931": "x3-prod-gs-031-sv-x3a3",
         "1940": "x3-prod-gs-032-sv-x3a3", "1941": "x3-prod-gs-033-sv-x3a3"}
def fake_series(env, match, start, end):
    sid = _re.search(r'serverid="(\d+)"', match).group(1)
    return [{"host": HOSTS[sid], "serverid": sid}] if sid in HOSTS else []
v.loki_series = fake_series
def rec_args(servers, **kw):
    a = dict(servers=servers, tag="master", per_batch=4, stop_in=4, maintain_min=2, interval=0, cluster=None,
             loki_days=7, remark="", region="201", total_timeout=5, apply=False)
    a.update(kw)
    return ns(**a)
WRITES.clear()
check("服还在可维护列表 → exit 1(走 run)", exit_code(p.cmd_recover, rec_args("330")) == 1 and WRITES == [])
check("给了 map 端奇数服号 → exit 1", exit_code(p.cmd_recover, rec_args("1911")) == 1)
check("play/map 宿主机不一致 → exit 1 不提交", exit_code(p.cmd_recover, rec_args("1910,1940")) == 1 and WRITES == [])
check("Loki 查不到宿主机 → exit 1 不提交", exit_code(p.cmd_recover, rec_args("1910,1950")) == 1 and WRITES == [])
check("dry-run → 正常返回且零写", exit_code(p.cmd_recover, rec_args("1910,1920,1930")) is None and WRITES == [])
WRITE_ARGS.clear(); LOKI_OK[0] = True
DETAIL_SEQ[:] = [od(10)]
WRITES.clear()
check("tag=master 未冻结构建 → recover --apply exit 4 且零写",
      exit_code(p.cmd_recover, rec_args("1910,1920,1930", apply=True)) == d.GATE_EXIT and WRITES == [])
kadmin_frozen("beta")
rc = exit_code(p.cmd_recover, rec_args("1910,1920,1930", apply=True))
pl = WRITE_ARGS[-1][1] if WRITE_ARGS else {"batches": []}
bsv = [[x["serverId"] for x in b["batchServers"]] for b in pl["batches"]]
check("--apply → 只发一次 submit,盯盘到 END", rc is None and WRITES == [d.R_SUBMIT])
check("1910/1920 同宿主机分进两批,每个服 map 先 play 后", bsv == [["1911", "1910", "1931", "1930"], ["1921", "1920"]])
s0 = pl["batches"][0]["batchServers"][0] if pl["batches"] else {}
check("recs 手工构造:classifyKey = Loki host,containerName = <集群>_<类型>_<id>,dbCluster 空",
      s0.get("classifyKey") == "x3-prod-gs-030-sv-x3a3" and s0.get("containerName") == "c1_MapService_1911"
      and s0.get("dbCluster") == "" and s0.get("hostName") == "gs030")
check("recover 完成且无轮次 → 自动恢复构建触发,清掉冻结记录",
      KA["puts"] == [1] and KA["active"] == 1 and not bg.frozen_for("beta"))
kadmin_frozen("beta")
WRITE_ARGS.clear(); DETAIL_SEQ[:] = [od(10)]
exit_code(p.cmd_recover, rec_args("1910,1910,1930", apply=True))
pl = WRITE_ARGS[-1][1] if WRITE_ARGS else {"batches": []}
check("--servers 重复服号去重,同一服不会在一张单里重启两次",
      [x["serverId"] for b in pl["batches"] for x in b["batchServers"]] == ["1911", "1910", "1931", "1930"])
DETAIL["990"] = {"batches": [{"id": 0, "batchNumber": 1, "status": 10}]}
DETAIL_SEQ[:] = [od(10)]
setstate({})
check("续跑取不到 service 列表 → exit 2,不报「所有 service 已确认」",
      exit_code(p.cmd_run, ns(resume="990", apply=True, servers=None, tag=None, total_timeout=5)) == 2)
check("recover 可解析", parses(["recover", "--env", "gold", "--servers", "1910", "--tag", "master", "--apply"]) is not None)

print("\n=== 25) 收尾验活:宽限重查 + 对端 OnServiceUp 旁证 + verify-phase --accept-missing ===")
p.verify_services, p.verify_detail = REAL_VERIFY_SERVICES, REAL_VERIFY_DETAIL
v.loki_query = fake_loki_batch
p.VERIFY_RECHECK_INTERVAL = 0
PAIR = [rec(2301, M_), rec(2300, P_)]
def vs(recs, grace=None):
    return p.verify_services(d, "gold", recs, NOW_MS / 1000 - 600, grace)
SVC.clear(); UP.clear(); CALLS.clear(); SVC["2301"] = "late"
ok_, lines_ = vs(PAIR)
check("首查缺锚点、宽限内重查补到(采集迟到)→ 通过", ok_ and CALLS["2301"] == 2)
p.BATCH_VERIFY_GRACE = 0
SVC.clear(); UP.clear(); SVC["2301"] = "missing"; UP.add("2301")
ok_, lines_ = vs(PAIR)
check("宽限后仍缺、对端 2300 有 OnServiceUp ServiceID: 2301 → 通过并标「佐证」",
      ok_ and any("佐证" in x and "2301" in x for x in lines_))
SVC.clear(); UP.clear(); SVC["2301"] = "missing"
check("宽限后仍缺、无旁证 → 不通过", vs(PAIR)[0] is False)
SVC.clear(); UP.clear(); SVC["2301"] = "failed"; UP.add("2301")
check("最近一条是 Start Failed,即使对端有 OnServiceUp → 仍失败", vs(PAIR)[0] is False)
SVC.clear(); UP.clear(); SVC["902"] = "missing"; UP.add("902")
check("KvkMap 缺锚点 → 不走对端旁证,失败", vs([rec(902, K_)])[0] is False)

SVC.clear(); UP.clear(); SVC["2301"] = "missing"
DETAIL["995"] = web_order([(2301, M_), (2300, P_)])
DETAIL_SEQ[:] = [od(10)]
setstate({"beta": {"rounds": [active({"kvkmap-1": {"maintain_id": "995"}})]}})
check("run 收尾:缺锚点且无旁证 → exit 2,不写 verified",
      exit_code(p.cmd_run, ns(resume="995", apply=True, servers=None, tag=None, total_timeout=5)) == 2
      and not phases()["kvkmap-1"].get("verified_ok_ts"))
check("verify-phase:同样 exit 2 不写 verified",
      exit_code(r.cmd_round, ns(action="verify-phase", accept_missing="", note="")) == 2
      and not phases()["kvkmap-1"].get("verified_ok_ts"))

p.BATCH_VERIFY_GRACE = 1000
SVC.clear(); CALLS.clear(); SVC["330"] = "late"
DETAIL["800"] = iorder(7); WRITES.clear()
rc = exit_code(d.cmd_interrupt, ns(id="800", reason="止损", apply=True))
check("interrupt 门禁 grace=0:不等宽限、只查一次(缺锚点即拦)", rc == d.GATE_EXIT and CALLS.get("330") == 1 and WRITES == [])
p.BATCH_VERIFY_GRACE = 0

def vp(**kw):
    a = dict(action="verify-phase", accept_missing="", note="")
    a.update(kw)
    return exit_code(r.cmd_round, ns(**a))
SVC.clear(); UP.clear(); SVC["2301"] = "missing"
check("--accept-missing 不带 --note → exit 1", vp(accept_missing="2301") == 1)
SVC["2301"] = "failed"
check("--accept-missing 指定的 sid 实为 Start Failed → 拒绝 exit 1 不登记",
      vp(accept_missing="2301", note="看过") == 1 and not phases()["kvkmap-1"].get("verified_ok_ts"))
SVC["2301"] = "missing"
check("--accept-missing 指定的 sid 实为 ok → 拒绝(不盲签)", vp(accept_missing="2300,2301", note="看过") == 1)
n_force = len(d.load_state().get("_force_log") or [])
rc = vp(accept_missing="2301", note="2300 17:30:45 打 OnServiceUp ServiceID: 2301,且重回 servers 列表")
ph1 = phases()["kvkmap-1"]
check("--accept-missing 合法 → 写 verified、verified_note、_force_log",
      rc is None and ph1.get("verified_ok_ts") and "2301" in ph1.get("verified_note", "")
      and len(d.load_state().get("_force_log") or []) == n_force + 1)
a = parses(["round", "verify-phase", "--env", "gold", "--accept-missing", "2301", "--note", "x"])
check("round verify-phase --accept-missing --note 可解析", a is not None and a.accept_missing == "2301")
p.BATCH_VERIFY_GRACE = _grace
SVC.clear(); UP.clear()

print("\n=== 26) 镜像构建冻结:关自动触发 → 等在途构建 → 最后一个成功才放行 → 部署完成恢复 ===")
bg._ka, bg._web_put = fake_ka, fake_web_put


def bargs(action, **kw):
    a = dict(action=action, tag="master", wait_timeout=60)
    a.update(kw)
    return ns(**a)


setstate({})
ka_reset(active=1, hist=[kb(501, "executing"), kb(500, "success")])
check("freeze dry-run → 零开关请求、不落记录",
      exit_code(bg.cmd_build, bargs("freeze")) is None and KA["puts"] == [] and not bg._rec())

# Given 自动触发开着,一个 master 构建在跑、一个在排队  When freeze --apply  Then 关触发、等两个都结束、确认最后一个
ka_reset(active=1)
KA["hist_seq"] = [[kb(502, "init"), kb(501, "executing"), kb(500, "success")],
                  [kb(502, "executing"), kb(501, "success"), kb(500, "success")],
                  [kb(502, "success"), kb(501, "success"), kb(500, "success")]]
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
fz = bg.frozen_for("beta")
check("在途 / 排队构建跑完 → 确认最后一个 master 构建 502,自动触发已关",
      rc is None and KA["puts"] == [0] and KA["active"] == 0 and fz.get("build", {}).get("hid") == 502
      and fz.get("by_us") is True)
check("门禁:冻结且未变 → 通过", bg.problems("beta", "master") == [])
check("门禁:tag=dev 不受管", bg.problems("beta", "dev") is None)
KA["active"] = 1
check("门禁:有人重新打开了自动触发 → 拦", any("重新打开" in x for x in bg.problems("beta", "master")))
KA["active"] = 0
KA["hist_seq"] = [[kb(503, "executing"), kb(502, "success")]]
check("门禁:冻结后有人手动发了构建 → 拦", any("在跑" in x for x in bg.problems("beta", "master")))
KA["hist_seq"] = [[kb(503, "success"), kb(502, "success")]]
check("门禁:master 已被别的构建覆盖 → 拦", any("已不是冻结时确认的构建 502" in x for x in bg.problems("beta", "master")))
check("门禁:gold 没冻结(冻结按 env 记)→ 拦", bg.problems("gold", "master") == [
    "gold 没有确认过的 master 构建(没跑 build freeze --apply,或上次没成功收尾)"])

# Given 最后一个 master 构建失败  Then 中断部署(exit 2)并恢复自动触发,不留冻结记录
setstate({})
ka_reset(active=1)
KA["hist_seq"] = [[kb(601, "executing"), kb(600, "success")], [kb(601, "failure"), kb(600, "success")]]
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
check("最后一个构建失败 → exit 2,自动触发关了又恢复,无冻结记录",
      rc == 2 and KA["puts"] == [0, 1] and KA["active"] == 1 and not bg._rec())

# Given token 缺失  Then 不动开关、提醒人手工关;人手工关掉后重跑 → 接着走,且仍由本次部署负责恢复
setstate({})
ka_reset(active=1)
_tok = _os.environ.pop("X3_KADMIN_WEB_TOKEN")
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
check("token 缺失 → exit 4,零开关请求,记录 by_us=True(恢复归本次部署)",
      rc == d.GATE_EXIT and KA["puts"] == [] and bg._rec().get("by_us") is True)
KA["active"] = 0  # 操作人按提示在 kadmin 页面关掉
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
check("人工关闭后重跑 → 通过,确认构建,by_us 仍为 True",
      rc is None and KA["puts"] == [] and bg.frozen_for("beta").get("build") and bg._rec().get("by_us") is True)
rc = exit_code(bg.cmd_build, bargs("thaw", apply=True))
check("恢复时 token 仍缺 → exit 2,提醒人手工打开,记录保留", rc == 2 and KA["active"] == 0 and bg.frozen_for("beta"))
KA["active"] = 1  # 操作人手工打开
rc = exit_code(bg.cmd_build, bargs("thaw", apply=True))
check("人工打开后重跑 thaw → 只清记录,不发开关请求", rc is None and KA["puts"] == [] and not bg._rec())
_os.environ["X3_KADMIN_WEB_TOKEN"] = fake_jwt(int(time.time()) + 3600)
setstate({})
ka_reset(active=1)
check("token 1 小时内到期(撑不到部署完成)→ exit 4,零开关请求",
      exit_code(bg.cmd_build, bargs("freeze", apply=True)) == d.GATE_EXIT and KA["puts"] == [])
_os.environ["X3_KADMIN_WEB_TOKEN"] = _tok

setstate({})
ka_reset(active=1, put_fail="权限不足")
check("kadmin 拒绝关闭(权限不足)→ exit 4,开关仍开",
      exit_code(bg.cmd_build, bargs("freeze", apply=True)) == d.GATE_EXIT and KA["active"] == 1)

setstate({})
ka_reset(active=0)
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
check("冻结前就是关的(不是本次部署关的)→ by_us=False", rc is None and bg._rec().get("by_us") is False)
bg.release("beta")
check("…部署完成后不替人打开", KA["puts"] == [] and KA["active"] == 0 and not bg._rec())

# 两个 env 共用同一个工作流:最后一个释放的才打开
setstate({})
ka_reset(active=1)
exit_code(bg.cmd_build, bargs("freeze", apply=True))
exit_code(bg.cmd_build, bargs("freeze", apply=True, env="gold"))
bg.release("beta")
check("beta 先完成 → gold 仍依赖,保持关闭", KA["active"] == 0 and bg.frozen_for("gold") and not bg.frozen_for("beta"))
bg.release("gold")
check("gold 也完成 → 恢复", KA["active"] == 1 and not bg._rec())


def status_out():
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc_ = exit_code(bg.cmd_build, bargs("status"))
    return rc_, buf.getvalue()


# Given 自动触发关着、没有任何冻结记录(gold 2026-11-17 15:2x 实例)  When build status  Then 警告疑似泄漏,不让人直接 thaw
setstate({})
ka_reset(active=0, hist=[kb(500, "success")])
rc, out = status_out()
check("自动触发关 + 无冻结记录 → status 警告疑似泄漏、要人工确认后去 kadmin 打开",
      rc is None and "疑似泄漏" in out and "kadmin" in out and KA["puts"] == [])
ka_reset(active=1, hist=[kb(500, "success")])
rc, out = status_out()
check("自动触发开 + 无冻结记录 → 不报警", rc is None and "疑似泄漏" not in out)

# run 接入
setstate({})
ka_reset(active=1)
WRITES.clear()
rc = exit_code(p.cmd_run, run_new("330", tag="master"))
check("run tag=master 未冻结 → --apply exit 4 且零写", rc == d.GATE_EXIT and WRITES == [])
rc = exit_code(p.cmd_run, run_new("330", tag="master", apply=False))
check("…dry-run 只打印门禁告警,正常返回", rc is None and WRITES == [])
kadmin_frozen("beta")
r._DETAIL_CACHE.clear()
st = d.load_state(); st["beta"] = {"rounds": [active({}, tag="master")]}; d.save_state(st)
DETAIL_SEQ[:] = [od(10)]
rc = exit_code(p.cmd_run, run_new("902", tag="master"))
check("轮次第 1 阶段完成、轮次未收尾 → 不恢复自动触发", rc is None and KA["puts"] == [] and bg.frozen_for("beta"))
exit_code(r.cmd_round, ns(action="abort", reason="测试"))
check("round abort → 冻结保留(只提醒),由人决定 thaw", bg.frozen_for("beta") and KA["puts"] == [])
st = d.load_state(); st["beta"] = {}; d.save_state(st)
DETAIL_SEQ[:] = [od(10)]
rc = exit_code(p.cmd_run, run_new("330", tag="master"))
check("无轮次的单张 run 完成 → 自动恢复", rc is None and KA["puts"] == [1] and not bg._rec())

print("\n=== 27) 恢复后补触发:冻结期间被拦的推送要出构建;判断不了就无条件补一次 master ===")


def freeze_then(heads_at_freeze, heads_at_thaw, hist_at_thaw=None, exec_fail=None):
    """冻结(取 HEAD 快照)→ 冻结期间推送(改 HEAD)→ thaw;返回 thaw 退出码。"""
    setstate({})
    ka_reset(active=1, exec_fail=exec_fail)
    HEADS[0] = heads_at_freeze
    exit_code(bg.cmd_build, bargs("freeze", apply=True))
    HEADS[0] = heads_at_thaw
    if hist_at_thaw:
        KA["hist_seq"] = [hist_at_thaw]
    return exit_code(bg.cmd_build, bargs("thaw", apply=True))


H0 = {"master": "m0", "master_bugfix": "b0"}
rc = freeze_then(H0, dict(H0))
check("冻结期间没推送 → 恢复后不补构建", rc is None and KA["active"] == 1 and KA["execs"] == [])
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b0"})
check("冻结期间推了 master → 恢复后补触发一次 master", rc is None and KA["execs"] == ["master"])
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b1"})
check("两个分支都推了 → 两个都补", rc is None and KA["execs"] == ["master", "master_bugfix"])
rc = freeze_then(None, {"master": "m1", "master_bugfix": "b0"})
check("冻结时 ls-remote 失败 → 恢复后无条件补一次 master", rc is None and KA["execs"] == ["master"])
rc = freeze_then(H0, None)
check("恢复时 ls-remote 失败 → 同样无条件补一次 master", rc is None and KA["execs"] == ["master"])
mb = kb(700, "executing")
mb["commitId"] = "m1"
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b0"}, hist_at_thaw=[mb, kb(500, "success")])
check("恢复后 kadmin 已自己补了构建(在途)→ 不重复触发", rc is None and KA["execs"] == [])
mb = kb(701, "success")
mb["commitId"] = "m1"
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b0"}, hist_at_thaw=[mb])
check("新 HEAD 已有构建(有人手工点过)→ 不重复触发", rc is None and KA["execs"] == [])
mb = kb(702, "executing")
mb["commitId"] = "m0"
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b0"}, hist_at_thaw=[mb, kb(500, "success")])
check("在途的是旧 commit(不是新 HEAD)→ 仍补触发,不漏", rc is None and KA["execs"] == ["master"])
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b0"}, exec_fail=True)
check("补触发失败 → thaw exit 2(打印手工步骤),自动触发已开,记录与 HEAD 快照保留且标 rebuild_pending",
      rc == 2 and KA["execs"] == ["master"] and KA["active"] == 1 and bg._rec().get("rebuild_pending")
      and bg._rec().get("heads") == H0)
check("补构建未完成时 freeze 拒绝(exit 4,不认 force),避免覆盖 HEAD 快照",
      exit_code(bg.cmd_build, bargs("freeze", apply=True)) == d.GATE_EXIT)
KA["exec_fail"] = None
rc = exit_code(bg.cmd_build, bargs("thaw", apply=True))
check("排除原因后重跑 thaw → 只补构建(不再开关),记录清掉",
      rc is None and KA["execs"] == ["master", "master"] and KA["puts"] == [0, 1] and not bg._rec())
_ka_ok = bg._ka
bg._ka = lambda path, body: (d.die("kadmin 返回 success=false") if path.endswith("/execute") else _ka_ok(path, body))
rc = freeze_then(H0, {"master": "m1", "master_bugfix": "b0"})
check("execute 接口报错(success=false → die)→ 不静默,走手工步骤,thaw exit 2",
      rc == 2 and bg._rec().get("rebuild_pending"))
bg._ka = _ka_ok

setstate({})
ka_reset(active=1)
HEADS[0] = dict(H0)
exit_code(bg.cmd_build, bargs("freeze", apply=True))
check("freeze 落盘关闭前的 HEAD 快照", bg._rec().get("heads") == H0)
HEADS[0] = {"master": "m9", "master_bugfix": "b0"}
exit_code(bg.cmd_build, bargs("freeze", apply=True, env="gold"))
check("第二个 env 加入沿用首次快照(不用加入时刻的 HEAD,否则漏掉中间被拦的推送)", bg._rec().get("heads") == H0)
bg.release("beta"); bg.release("gold")
check("最后一个 env 释放时才补构建", KA["execs"] == ["master"])
HEADS[0] = dict(H0)

setstate({})
ka_reset(active=0)
exit_code(bg.cmd_build, bargs("freeze", apply=True))
HEADS[0] = {"master": "m1", "master_bugfix": "b0"}
bg.release("beta")
check("开关不归本次部署(冻结前就是关的)→ 不开也不补构建", KA["execs"] == [] and KA["puts"] == [])
HEADS[0] = dict(H0)

print("\n=== 28) review 修正:ls-remote 不卡、盯盘复核、attach 门禁、dry-run 降级、去噪音 ===")
import contextlib
import io
import subprocess as _sp
import threading


def out_of(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc_ = exit_code(fn, *a)
    return rc_, buf.getvalue()


SEEN = {}


def fake_run(cmd, **kw):
    SEEN.update(kw)
    if SEEN.get("raise"):
        raise _sp.TimeoutExpired(cmd, 60)
    return _sp.CompletedProcess(cmd, 0, b"m1\trefs/heads/master\nb1\trefs/heads/master_bugfix\n", b"")


_real_run = bg.subprocess.run
bg.subprocess.run = fake_run
_os.environ.pop("GIT_SSH_COMMAND", None)
heads = REAL_REMOTE_HEADS()
check("ls-remote:stdin=DEVNULL、GIT_SSH_COMMAND 带 BatchMode=yes(经 env= 传,不改全局)",
      heads == {"master": "m1", "master_bugfix": "b1"} and SEEN.get("stdin") is _sp.DEVNULL
      and SEEN["env"]["GIT_SSH_COMMAND"] == "ssh -o BatchMode=yes" and "GIT_SSH_COMMAND" not in _os.environ)
_os.environ["GIT_SSH_COMMAND"] = "ssh -i k"
REAL_REMOTE_HEADS()
check("已有 GIT_SSH_COMMAND(自定义 key)→ 在其后追加 BatchMode,不覆盖",
      SEEN["env"]["GIT_SSH_COMMAND"] == "ssh -i k -o BatchMode=yes")
_os.environ.pop("GIT_SSH_COMMAND")
SEEN["raise"] = True
check("ls-remote 超时 → None(恢复时按约定无条件补 master)", REAL_REMOTE_HEADS() is None)
bg.subprocess.run = _real_run

kadmin_frozen("beta")
KA["hist_seq"] = [[kb(500, "success")], [kb(500, "success")], [kb(501, "success"), kb(500, "success")]]
DETAIL_SEQ[:] = [od(4, 1), od(10, 4), od(10, 10)]
_dc, CALLS_DC = bg.drift_check, []
bg.drift_check = lambda *a: CALLS_DC.append(a) or _dc(*a)
rc, out = out_of(p.monitor_auto, d, "beta", 700, 60, "master")
check("盯盘:开盘 + 每批进入停服各复核一次(1 + 2 批)", len(CALLS_DC) == 3)
check("第 2 批停服前 master 被覆盖 → 大声告警但不中断,盯到 END",
      rc is None and out.count("构建冻结复核不通过") == 1 and "已不是冻结时确认的构建 500" in out)
DETAIL_SEQ[:] = [od(10)]
bg._ka = _no_kadmin
check("tag=dev 盯盘不查 kadmin(kadmin 桩一调就抛)", exit_code(p.monitor_auto, d, "beta", 700, 60, "dev") is None)
bg._ka = fake_ka
bg.drift_check = _dc
DETAIL["704"] = dict(order(10), serverVersion="master", autoProcess=1, firstBatchStopTime=NOW_MS)
DETAIL["704"]["batches"][0]["batchServers"] = [{"serverId": "330", "serverTypeName": "PlayService"}]
setstate({})
bg._ka = fake_ka
ka_reset(active=1)
DETAIL_SEQ[:] = [od(10)]
p.verify_services = lambda *a, **k: (True, [])
rc, out = out_of(p.cmd_run, ns(resume="704", apply=True, servers=None, tag=None, total_timeout=5))
check("run --resume:入口按维护单 tag 复核,未冻结 → 告警不中断", rc is None and "构建冻结复核不通过" in out)
p.verify_services = REAL_VERIFY_SERVICES

r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({}, tag="master")]}})
WRITES.clear()
check("round attach tag=master 未冻结 → --apply exit 4 不登记", attach("703", apply=True) == d.GATE_EXIT
      and phases() == {})
rc, out = out_of(r.cmd_round, ns(env="beta", action="attach", id="703"))
check("…dry-run 只告警", rc is None and "构建门禁未满足" in out)
kadmin_frozen("beta")
check("冻结且未变 → attach 放行并登记", attach("703", apply=True) is None and "kvkmap-1" in phases())

setstate({})
kadmin_frozen("beta")  # 有冻结记录才会去 kadmin 复核
bg._ka = lambda path, body: d.die("curl failed(28)")
rc, out = out_of(p.cmd_run, run_new("330", tag="master", apply=False))
check("kadmin 不通:tag=master dry-run 降级为告警,照常出预览", rc is None and "构建门禁查不了" in out)
WRITES.clear()
check("…--apply 仍硬拦(非 0 退出、零写)", exit_code(p.cmd_run, run_new("330", tag="master")) not in (None, 0)
      and WRITES == [])
bg._ka = fake_ka
rc, out = out_of(p.cmd_run, run_new("330", apply=False))
check("tag=dev 不再打印「不受构建门禁管」", rc is None and "构建门禁" not in out)

setstate({})
kadmin_frozen("beta")
fz = bg._rec()
fz["rebuild_pending"] = True
bg._rec_put(fz)
rc, out = out_of(d.cmd_state, ns())
check("state:rebuild_pending 时报「自动触发已恢复,被拦的构建还没补上」,不再说「自动触发关闭」",
      rc is None and "自动触发已恢复,但冻结期间被拦的构建还没补上:build thaw --env beta --apply 重试" in out
      and "自动触发关闭" not in out)
fz.pop("rebuild_pending")
bg._rec_put(fz)
rc, out = out_of(d.cmd_state, ns())
check("state:正常冻结中仍报「自动触发关闭」", rc is None and "自动触发关闭" in out)
bg._rec_put(None)

check("build freeze 可解析", parses(["build", "freeze", "--env", "gold", "--apply"]) is not None)
check("recover --force 可解析(构建门禁可越过)",
      parses(["recover", "--servers", "1910", "--tag", "master", "--force", "--force-reason", "x"]) is not None)

print("\n=== 29) 与 x3-svr-hotfix 共用一份冻结记录:开关只有一个,最后一个持有者才打开 ===")
# Given hotfix 冻结在先(开关归它恢复),deploy 随后加入  When deploy 先收尾  Then 开关保持关闭,hotfix 仍持有
setstate({})
ka_reset(active=0)
bg._rec_put({"wf_id": 1345, "wf_name": "wf", "tag": "master", "by_us": True, "ts": 1, "heads": dict(H0),
             "holders": ["hotfix:gold"], "build": {"hid": 500, "commit": "c%011d" % 500, "updated": 2}})
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
check("deploy 加入 hotfix 的冻结 → 沿用 by_us 与 HEAD 快照,两方同时持有",
      rc is None and bg._rec().get("by_us") is True and bg._rec().get("heads") == H0
      and bg._rec().get("holders") == ["deploy:beta", "hotfix:gold"])
bg.auto_release("beta")
check("deploy 收尾 → 开关保持关闭,只剩 hotfix:gold", KA["puts"] == [] and bg._rec().get("holders") == ["hotfix:gold"])
bg._rec_put(dict(bg._rec(), rebuild_pending=True))
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
check("别的工具的补构建没完成 → freeze 拒绝,提示用对方的命令重试",
      rc == d.GATE_EXIT and "hotfix_cli.py build thaw --env gold --apply" in out)
bg._rec_put(None)

print("\n=== 30) state 汇总最近一次部署的人工放行(收尾复盘的输入)===")
# Given 轮次开始前有一条旧 force、开始后有一条,阶段人工确认 missing,验证服日志人工放行
# When state  Then 只列本轮的 force,连同 verified_note / 人工日志放行一起列出
T0 = int(time.time()) - 3600
setstate({"_force_log": [{"ts": T0 - 600, "what": "旧部署 force", "reason": "上一轮"},
                         {"ts": T0 + 60, "what": "run 轮次门禁:full", "reason": "本轮理由"},
                         {"ts": T0 + 900, "what": "beta verify-phase full 人工确认 missing 351", "reason": "对端佐证"}],
          "beta": {"rounds": [active({"full": {"maintain_id": "9", "verified_note": "人工确认 missing 351:对端佐证"}},
                                     id="r30", status="done", started=T0, ended=T0 + 1800,
                                     canary_log_note="人工:Loki 挂了,网页看过")]}})
rc, out = out_of(d.cmd_state, ns())
check("轮次范围:列本轮 force,不列轮次开始前的", rc is None and "本轮理由" in out and "上一轮" not in out)
check("列出阶段人工确认 missing 与验证服日志人工放行",
      "verify-phase full 人工确认 missing 351 —— 对端佐证" in out and "人工:Loki 挂了,网页看过" in out)
check("标出轮次 id 与状态", "轮次 r30(done)" in out)
# Given 同一时段 dev 也 force 过(_force_log 顶层共用)  Then beta 的块不列 dev 的;没带 env 的旧记录照列
st = d.load_state()
orig_flog = list(st["_force_log"])
st["_force_log"] += [{"ts": T0 + 120, "env": "dev", "what": "run 轮次门禁:full", "reason": "dev 的理由"},
                     {"ts": T0 + 180, "env": "beta", "what": "存在 error 仍标记 log-ok", "reason": "beta 的理由"}]
d.save_state(st)
rc, out = out_of(d.cmd_state, ns())
check("_force_log 按 env 过滤:不列别的 env 的 force,列本 env 与无 env 旧记录",
      "dev 的理由" not in out and "beta 的理由" in out and "本轮理由" in out)
st["_force_log"] = []
d.save_state(st)
d._log_bypass(argparse.Namespace(env="beta", force_reason="r"), "--force", "x")
check("_log_bypass 留痕带 env", d.load_state()["_force_log"][-1].get("env") == "beta")
st = d.load_state()
st["_force_log"] = orig_flog
d.save_state(st)
# Given 轮次结束后又单发了一张单  Then 范围换成这张单,不再带上一轮的放行
st = d.load_state()
st["beta"]["submit"] = {"id": 77, "tag": "dev", "ts": T0 + 2400}
d.save_state(st)
rc, out = out_of(d.cmd_state, ns())
check("轮次后单发 run:范围 = 维护单 77,不列上一轮 force 与日志放行",
      "维护单 77" in out and "本轮理由" not in out and "Loki 挂了" not in out and "无:没有 --force" in out)
# Given 单发的单是 3 天前提交的,提交前几秒 run --apply --force 留了痕  Then 范围锚定提交时刻,不是「近 24h」
OLD = int(time.time()) - 3 * 86400
setstate({"_force_log": [{"ts": OLD - 5, "what": "run 构建门禁", "reason": "单发理由"}],
          "beta": {"submit": {"id": 78, "tag": "dev", "ts": OLD}}})
rc, out = out_of(d.cmd_state, ns())
check("单发 run 的范围锚定提交时刻(含提交前同一条命令的 force)", "维护单 78" in out and "单发理由" in out)
# Given 机器放行(verify --mark-ok 无 error)  Then 不算人工放行
setstate({"beta": {"rounds": [active({}, id="r31", started=T0,
                                     canary_log_note="verify server=340 canary 单 720 停服起")]}})
rc, out = out_of(d.cmd_state, ns())
check("机器放行的日志检查不计入,整块报「无」", "verify server=340" not in out and "无:没有 --force" in out)

print("\n=== 31) 冻结前等 master 导表(X3导配置)结束:它的推送被拦,确认的构建就只有代码没有配套配置 ===")
NOW_JMS = int(time.time() * 1000)
jolt_reset(seq=[[jb(1193), jb(1192, result="ABORTED"), jb(1191, "dev", "SUCCESS")]],
           queued=[{"task": "X3导配置", "in_queue_since": NOW_JMS - 60000},
                   {"task": "X3导配置", "in_queue_since": NOW_JMS - 7 * 3600 * 1000},
                   {"task": "x3-serverbuild2", "in_queue_since": NOW_JMS - 60000}])
pend = bg.exports("master")
check("master 在跑的导表 + 排队的导表(分支未知,算上)都列出;排队超 6 小时的视为卡死、别的 job 不算",
      len(pend) == 2 and "#1193" in pend[0] and "排队" in pend[1])
jolt_reset(seq=[[jb(1194, "dev")]])
check("只有 dev 分支导表在跑 → master 不用等", bg.exports("master") == [])
# Given jolt 带出排队项参数(2026-10-30)  Then 别的分支的排队项与 master 冻结无关
jolt_reset(seq=[[]], queued=[{"task": "X3导配置", "in_queue_since": NOW_JMS - 60000,
                             "params": {"branch": "dev"}}])
check("排队的是 dev 导表 → master 不用等(不再因为分支未知一律算上)", bg.exports("master") == [])
jolt_reset(seq=[[]], queued=[{"task": "X3导配置", "in_queue_since": NOW_JMS - 60000,
                             "params": {"branch": "master"}}])
pend = bg.exports("master")
check("排队的就是 master 导表 → 列出并标注分支", len(pend) == 1 and pend[0].startswith("排队中(master,"))
# Given master 导表卡住,期间 dev 导表又跑完了一串  Then 仍能看到在跑的 master(只取最新几条会把它挤出窗口)
jolt_reset(seq=[[jb(1300 - i, "dev", "SUCCESS") for i in range(25)] + [jb(1200)]])
check("master 导表卡住、其后 25 条 dev 导表已跑完 → 仍列出在跑的 master #1200",
      bg.exports("master") == ["#1200 执行中"])
jolt_reset(queued=[{"task": "X3导配置"}])
pend = bg.exports("master")
check("排队项缺 in_queue_since → 按在排计入(往等的方向保守),不当成卡死",
      len(pend) == 1 and "已排 ?" in pend[0])

# Given 自动触发开着、master 导表 #1193 在跑  When freeze --apply  Then 等它结束后才关开关,再照常确认构建
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193)], [jb(1193, result="SUCCESS")]])
_put, AT_PUT = fake_web_put, []
bg._web_put = lambda path, form: AT_PUT.append(len(JOLT["seq"])) or _put(path, form)
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg._web_put = _put
check("导表在跑 → 等到结束才关开关,随后正常冻结",
      rc is None and AT_PUT == [1] and KA["puts"] == [0] and bg.frozen_for("beta").get("build")
      and "等 master 导表" in out)

# Given 导表在跑  When 询问时操作人选「不等」  Then 只问一次,立刻关开关,告警本次构建不含该导表
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193)], [jb(1193, result="SUCCESS")]])
ASK[:] = [False]
AT_PUT.clear()
bg._web_put = lambda path, form: AT_PUT.append(len(JOLT["seq"])) or _put(path, form)
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg._web_put = _put
check("选「不等」→ 不轮询导表,立刻关开关并告警,照常冻结",
      rc is None and AT_PUT == [2] and KA["puts"] == [0] and "不含" in out and bg.frozen_for("beta").get("build"))


class _Stdin:
    def __init__(self, line=None):
        self.line = line

    def readline(self):
        if self.line is None:
            time.sleep(5)  # 没人回答
            return ""
        return self.line


_stdin, _ask_to = sys.stdin, bg.ASK_TIMEOUT
bg.ASK_TIMEOUT = 0.2
for line, want, title in (("n\n", False, "输入 n → 不等"), ("\n", True, "直接回车 → 默认等"),
                          ("", True, "stdin 已关(EOF)→ 默认等"), ("y\n", True, "输入 y → 等"),
                          (None, True, "超时没人回答 → 默认等")):
    sys.stdin = _Stdin(line)
    t0 = time.time()
    got = out_of(lambda: ASK.append(REAL_ASK_WAIT(["#1193 执行中"])))[1] and ASK.pop()
    check("询问:" + title, got is want and time.time() - t0 < 2)
sys.stdin = None
check("询问:没有 stdin(pythonw)→ 默认等", REAL_ASK_WAIT(["#1193 执行中"]) is True)
sys.stdin, bg.ASK_TIMEOUT = _stdin, _ask_to

# Given 等导表期间 hotfix 冻结了 gold(登记 holder、关开关、取 HEAD 快照)  When 本次等完写记录
# Then 两个 holder 都在,沿用对方的快照与 by_us(写回等待前读到的旧记录会把对方覆盖掉)
H_HOTFIX = {"master": "mh", "master_bugfix": "bh"}


def hotfix_freezes():
    bg._rec_put({"wf_id": 1345, "wf_name": "wf", "tag": "master", "by_us": True, "ts": 1, "heads": dict(H_HOTFIX),
                 "holders": ["hotfix:gold"], "build": None})
    KA["active"] = 0


setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193)], [jb(1193, result="SUCCESS")]], hooks={3: hotfix_freezes})
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
fz = bg._rec()
check("等导表期间别的工具加入冻结 → 等完重读记录,holders 不丢、沿用对方 HEAD 快照与 by_us",
      rc is None and fz.get("holders") == ["deploy:beta", "hotfix:gold"] and fz.get("heads") == H_HOTFIX
      and fz.get("by_us") is True and fz.get("build"))
check("…对方已关开关 → 本次不再发关闭请求", KA["puts"] == [])

setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]],
           hooks={1: lambda: bg._rec_put({"tag": "master", "holders": ["hotfix:gold"], "rebuild_pending": True})})
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
check("等导表期间别处进入「补构建未完成」→ 等完复查,照样拒绝(exit 4),开关没动",
      rc == d.GATE_EXIT and KA["puts"] == [] and bg._rec().get("holders") == ["hotfix:gold"])

# Given 导表结束时 master HEAD 变了(机器人推了产物)  Then 确认 kadmin 已有这个 HEAD 的构建再关开关;
# 等不到就告警「本次构建可能不含该配置」(不静默);HEAD 没变(导表没推东西)就不等
def heads_to(sha):
    return lambda: HEADS.__setitem__(0, {"master": sha, "master_bugfix": "b0"})


robot = kb(510, "init")
robot["commitId"] = "m1"
setstate({})
ka_reset(active=1)
KA["hist_seq"] = [[robot, kb(500, "success")], [kb(510, "success"), kb(500, "success")]]
KA["hist_seq"][1][0]["commitId"] = "m1"
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]], hooks={3: heads_to("m1")})
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
check("导表推了 m1 且 kadmin 已登记它的构建 → 关开关、等它跑完,确认的就是含配置的 510",
      rc is None and KA["puts"] == [0] and bg.frozen_for("beta")["build"]["hid"] == 510 and "可能不含" not in out)
HEADS[0] = dict(H0)

setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]], hooks={3: heads_to("m1")})
_rt, bg.REPLAY_TIMEOUT = bg.REPLAY_TIMEOUT, 0
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg.REPLAY_TIMEOUT = _rt
check("导表推了 m1 但 kadmin 迟迟没有它的构建 → 大声告警可能不含该配置,不静默(仍照常冻结)",
      rc is None and "可能不含" in out and "m1" in out and KA["puts"] == [0])
HEADS[0] = dict(H0)

# Given 已看到 HEAD 变成 m1,之后 ls-remote 抖动拿不到 HEAD  Then 不放弃核对,等到上限照样告警(报看到过的 m1)
HEAD_SEQ = [dict(H0), {"master": "m1", "master_bugfix": "b0"}, None]
_rh = bg.remote_heads
bg.remote_heads = lambda: HEAD_SEQ.pop(0) if len(HEAD_SEQ) > 1 else HEAD_SEQ[0]
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]])
_rt, bg.REPLAY_TIMEOUT = bg.REPLAY_TIMEOUT, 0.3
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg.REPLAY_TIMEOUT, bg.remote_heads = _rt, _rh
check("看到推送后 ls-remote 瞬时失败 → 不静默放弃,等到上限仍告警可能不含(带 m1)",
      rc is None and "可能不含" in out and "m1" in out)

HEAD_SEQ = [dict(H0), None]
bg.remote_heads = lambda: HEAD_SEQ.pop(0) if len(HEAD_SEQ) > 1 else HEAD_SEQ[0]
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]])
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg.remote_heads = _rh
check("导表结束时拿不到 HEAD(还没看到推送)→ 说明没法核对,不静默", rc is None and "核对不了" in out)

setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]])
_rt, bg.REPLAY_TIMEOUT = bg.REPLAY_TIMEOUT, 0
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg.REPLAY_TIMEOUT = _rt
check("导表结束但 HEAD 没变(没推东西)→ 不找构建、不告警", rc is None and "可能不含" not in out)

setstate({})
ka_reset(active=1, hist=[kb(520, "executing"), kb(500, "success")])
jolt_reset()
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True, wait_timeout=0))
check("在途构建等超时 → exit 3(开关保持关闭,重跑接着等),不与「构建失败已恢复」的 exit 2 混用",
      rc == bg.PENDING_EXIT and KA["active"] == 0 and bg.frozen_for("beta") and "保持关闭" in out)

setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)]])
_timeout, bg.EXPORT_WAIT_TIMEOUT = bg.EXPORT_WAIT_TIMEOUT, 0
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
bg.EXPORT_WAIT_TIMEOUT = _timeout
check("导表一直没结束 → 超时 exit 3(还在跑,区别于 exit 2 构建失败),开关没动、不落冻结记录(重跑接着等)",
      rc == bg.PENDING_EXIT == 3 and KA["puts"] == [] and KA["active"] == 1 and not bg._rec())

setstate({})
ka_reset(active=1)
jolt_reset(fail="curl failed(7)")
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
check("jolt 不通 → --apply exit 4,开关没动、不落冻结记录", rc == d.GATE_EXIT and KA["puts"] == [] and not bg._rec())
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True, force=True, force_reason="人工看过 Jenkins 无 master 导表"))
check("…人工确认后 --force --force-reason 越过,照常冻结并留痕",
      rc is None and KA["puts"] == [0] and bg.frozen_for("beta").get("build")
      and d.load_state()["_force_log"][-1]["reason"] == "人工看过 Jenkins 无 master 导表")
rc, out = out_of(bg.cmd_build, bargs("status"))
check("status:jolt 不通只告警,照常出 kadmin 现状", rc is None and "导表" in out and "查不了" in out and "工作流" in out)
rc, out = out_of(bg.cmd_build, bargs("freeze"))
check("freeze dry-run:同样只告警", rc is None and "查不了" in out)
jolt_reset(seq=[[jb(1193)]])
rc, out = out_of(bg.cmd_build, bargs("status"))
check("status:列出在跑的 master 导表", rc is None and "#1193" in out)

# Given 自动触发已经是关的、还没确认过构建  Then 等也没用(推送照样被拦):不等,告警
setstate({})
ka_reset(active=0)
jolt_reset(seq=[[jb(1193)]])
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
check("开关已关 + 导表在跑 → 不等,告警其推送会被拦、本次构建不含它",
      rc is None and JOLT["calls"] <= 2 and "会被拦" in out and bg.frozen_for("beta").get("build"))
jolt_reset()
check("build freeze --force --force-reason 可解析",
      parses(["build", "freeze", "--env", "gold", "--apply", "--force", "--force-reason", "x"]) is not None)
bg._ask_wait = REAL_ASK_WAIT  # 本节 freeze 用例全部用桩,不读真实 stdin(管道开着时会白等 ASK_TIMEOUT)

print("\n=== 40) 2026-10-29 gold 1956 盯盘盲区与卡死:Loki 熔断 / 批次停留告警 / 时限顺延 / kadmin 佐证 ===")
# Given Loki 一直失败  Then 连续失败后熔断:冷却期内直接判「查不了」,不再逐次重试把盯盘拖住
LQN = []


def loki_down(*a, **k):
    LQN.append(1)
    raise RuntimeError("loki 返回非 JSON: b''")


v.loki_query = loki_down
p.LOKI_COOLDOWN = 600
p._LOKI["down_until"] = 0
r1 = p.start_outcomes(d, "beta", [{"id": "331", "typeName": "MapService"}], time.time() - 60)
n1 = len(LQN)
r2 = p.start_outcomes(d, "beta", [{"id": "331", "typeName": "MapService"}], time.time() - 60)
check("Loki 连续失败 → 判 error 并熔断;熔断期内不再查", r1["331"][0] == "error" and n1 == p.LOKI_RETRY
      and len(LQN) == n1 and "熔断" in r2["331"][1])
p._LOKI["down_until"] = 0
p.LOKI_COOLDOWN = 0
v.loki_query = fake_loki_batch

# Given kadmin 有容器  Then Map 容器名用 Play 服号;Run 且本单后部署 = ok,部署早于本单 = stale,非 Run = down
NOWS = int(time.time())
APPS = {("PlayService", "2570"): {"name": "default_PlayService_2570", "status": "Run", "deploy_ts": NOWS, "host": "gs024"},
        ("MapService", "2571"): {"name": "default_MapService_2571", "status": "Run", "deploy_ts": NOWS - 7200, "host": "gs024"},
        ("PlayService", "2160"): {"name": "default_PlayService_2160", "status": "Down", "deploy_ts": NOWS, "host": "gs017"}}
ks = _kadmin.status("gold", [{"id": "2570", "typeName": "PlayService"}, {"id": "2571", "typeName": "MapService"},
                             {"id": "2160", "typeName": "PlayService"}, {"id": "2161", "typeName": "MapService"}],
                    NOWS - 300, APPS)
check("kadmin:应用名用 service 自己的 id(2571 → default_MapService_2571,不是 Docker 容器名的 2570)",
      _kadmin.app_key({"id": "2571", "typeName": "MapService"}) == ("MapService", "2571"))
check("kadmin:Run + 本单后部署 = ok;部署早于本单 = stale;非 Run = down;没容器 = absent",
      ks["2570"][0] == "ok" and ks["2571"][0] == "stale" and ks["2160"][0] == "down" and ks["2161"][0] == "absent"
      and "gs024" in ks["2570"][1])

# Given Loki 查不了  When 收尾验活  Then kadmin Run + 本单后部署作佐证(标明仅容器层);kadmin 也不行仍是 ✗
_kadmin.query_apps = lambda env: APPS
v.loki_query = loki_down
p.LOKI_COOLDOWN = 600
p._LOKI["down_until"] = 0
det = p.verify_detail(d, "gold", [{"id": "2570", "typeName": "PlayService"}, {"id": "2571", "typeName": "MapService"}],
                      NOWS - 300, grace=0)
check("Loki 查不了 + kadmin ok → 验活通过,标明 kadmin 佐证、要 audit --loki 复核",
      det["2570"][0] == "ok" and "kadmin 佐证" in det["2570"][1] and "audit --loki" in det["2570"][1])
check("Loki 查不了 + kadmin 没重新部署 → 仍 ✗,写明原因", det["2571"][0] == "error" and "没重新部署" in det["2571"][1])
p._LOKI["down_until"] = 0
p.LOKI_COOLDOWN = 0
v.loki_query = fake_loki_batch
_kadmin.query_apps = lambda env: {}

# Given 一批停在「停服」不进「启动服务器」  Then 超过停留上限即告警一次,列出没起的 service(逐批验活此时还没触发)
STUCKS, OVERTIME = [], []
_notice.on_batch_stuck = lambda env, mid, no, step, minutes, n_ok, bad: STUCKS.append((no, step, n_ok, bad))
_notice.on_overtime = lambda env, mid, progress: OVERTIME.append(progress)
REAL_LIMIT = p._stuck_limit
p._stuck_limit = lambda o: 0
SVC.clear()
SVC["331"] = "missing"
DETAIL_SEQ[:] = [obs((4, B1)), obs((4, B1)), obs((4, B1)), obs((10, B1))]
rc = exit_code(p.monitor_auto, d, "beta", 1956, 600)
check("同一批停在「停服」超限 → 告警一次(不重复),列出没起的 331", rc is None and len(STUCKS) == 1
      and STUCKS[0][1] == d.BATCH_STATUS[4] and any(x.startswith("331") for x in STUCKS[0][3]))
p._stuck_limit = REAL_LIMIT
check("停留上限:每批维护 × 3,且盖过倒计时,不低于 6 分钟",
      p._stuck_limit({"batchMaintainTime": 2}) == 360 and p._stuck_limit({"batchMaintainTime": 2, "countdownInterval": [10]}) == 840)

# Given 到了预计时限仍未全批 END  Then 不退出:告警一次并顺延;顺延用完才停,并说明这是盯盘时限
SVC.clear()
DETAIL_SEQ[:] = [obs((4, B1)), obs((10, B1))]
rc = exit_code(p.monitor_auto, d, "beta", 1956, 0)
check("时限到 → 顺延继续盯到 END,告警一次", rc is None and len(OVERTIME) == 1)
p.MONITOR_EXTEND_MAX = 0
DETAIL_SEQ[:] = [obs((4, B1))]
rc, out = out_of(p.monitor_auto, d, "beta", 1956, 0)
check("顺延用完 → exit 2,说明是盯盘时限、不代表部署失败,给出 audit 命令",
      rc == 2 and "盯盘时限用尽" in out and "不代表部署失败" in out and "audit --env beta --mid 1956" in out)
p.MONITOR_EXTEND_MAX = 4

print("\n=== 41) freeze:显式 --export-wait 不读 stdin;只剩分支未知的排队导表不无限等(2026-10-29 gold 开关 9 分钟没关)===")
ASKED = []
bg._ask_wait = lambda pend: ASKED.append(pend) or True
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]])
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True, export_wait="no"))
check("--export-wait no → 不问、不等,立刻关开关并告警不含该导表",
      rc is None and not ASKED and "选了不等" in out and KA["puts"] == [0])
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[jb(1193)], [jb(1193)], [jb(1193, result="SUCCESS")]])
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True, export_wait="yes"))
check("--export-wait yes → 不问,等导表结束才关;等待时醒目标注开关尚未关闭",
      rc is None and not ASKED and "开关尚未关闭" in out and KA["puts"] == [0] and bg.frozen_for("beta").get("build"))
setstate({})
ka_reset(active=1)
jolt_reset(seq=[[]], queued=[{"task": "X3导配置", "in_queue_since": NOW_JMS - 60000}])
bg.UNKNOWN_QUEUE_WAIT = 0
rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True, export_wait="yes"))
check("只剩分支未知的排队导表 → 等满上限仍没开跑即放行并告警,照常冻结",
      rc is None and "按非 master 导表放行" in out and KA["puts"] == [0])
bg.UNKNOWN_QUEUE_WAIT = 300
check("build freeze --export-wait yes|no 可解析",
      parses(["build", "freeze", "--env", "gold", "--export-wait", "no"]).export_wait == "no")
bg._ask_wait = REAL_ASK_WAIT

print("\n=== 42) 可用性:--servers auto / 提交中标记 / show --json --brief ===")
# Given 轮次下一阶段是 full,已登记验证服与导量服  When run --servers auto  Then 全量 = 业务服 − 验证服 − 导量服(不含审核服)
REAL_SIDS, REAL_NEXT = r._server_ids, r._next_phase
r._server_ids = lambda env, raw=None: ({"KvkMapService": [{"id": "901"}, {"id": "902"}, {"id": "903"}],
                                        "CenterService": [{"id": "61"}]},
                                       [{"base": b} for b in ("1170", "2660", "3020", "3040")], [{"base": "9998"}])
setstate({"beta": {"rounds": [{"id": "r", "status": r.ROUND_ACTIVE, "tag": "dev", "phases": {},
                               "canary_server": "2660", "flow_server": "3040", "closed_loop": True}]}})
r._next_phase = lambda env, rr: "full"
rc, out = out_of(lambda: print(",".join(p._auto_servers(d, "beta"))))
check("--servers auto(full)→ 1170,3020,不含验证服 2660 / 导量服 3040 / 审核服 9998", "1170,3020" in out and "2660" not in out.split("\n")[-2])
r._next_phase = lambda env, rr: "kvkmap-1"
check("--servers auto(kvkmap-1)→ 均分第 1 批 901,902", p._auto_servers(d, "beta") == ["901", "902"])
setstate({})
check("--servers auto 不在轮次内 → exit 1", exit_code(p._auto_servers, d, "beta") == 1)
r._server_ids, r._next_phase = REAL_SIDS, REAL_NEXT

# Given 提交请求发出、单号还没回  Then round status 显示「提交中」而不是 ✗;单号回来后覆盖
setstate({"beta": {"rounds": [{"id": "r", "status": r.ROUND_ACTIVE, "tag": "dev", "phases": {}, "closed_loop": True}]}})
r.record_submitting("beta", "kvkmap-1")
check("提交前登记「提交中」", r._active("beta")["phases"]["kvkmap-1"].get("submitting_ts"))
r.record_submit("beta", "kvkmap-1", 1952)
check("单号回来后覆盖成维护单 id", r._active("beta")["phases"]["kvkmap-1"] == {"maintain_id": 1952,
      "submitted": r._active("beta")["phases"]["kvkmap-1"]["submitted"]})

# Given 维护单详情很长且含 dbCluster  When show --json  Then 合法、完整的 JSON(敏感字段打码);--brief 只列状态
REAL_ARK = d.ark
BIG = {"status": 8, "autoException": 0, "dbCluster": "mysql://u:p@h", "batches": [
    {"batchNumber": i + 1, "status": 10, "stopTime": NOW_MS, "servingTime": NOW_MS,
     "batchServers": [{"serverId": str(s), "dbCluster": "x"} for s in range(40)]} for i in range(16)]}
d.ark = lambda env, route, body=None, method=None, path_args=None, timeout=40: {"success": True, "data": BIG}
rc, out = out_of(d.cmd_show, ns(id="1956", json=True, brief=False))
try:
    js = json.loads(out)
    good = "mysql://" not in out and len(js["detail"]["batches"]) == 16
except ValueError:
    good = False
check("show --json:合法完整 JSON,敏感字段打码", rc is None and good)
rc, out = out_of(d.cmd_show, ns(id="1956", json=False, brief=True))
check("show --brief:单级状态 + 16 批逐批一行", rc is None and sum(ln.startswith("  第 ") for ln in out.splitlines()) == 16
      and "{" not in out)
d.ark = REAL_ARK

print("\n=== 43) 审查修复(2026-10-29):verify 扫描失败不放行 / kadmin 佐证口径 / 熔断不白等 / 状态文件 ===")
# H2:error 扫描失败时 errs=None,旧代码照样标 log-ok
def loki_err_fail(env, q, start, end, limit=500, **kw):
    if 'level="error"' in q:
        raise RuntimeError("loki 超时")
    off = 0 if v.ANCHOR_STOP in q else 5_000
    return [((FST + 10_000 + off) * 1_000_000, {"module": "m"}, "anchor")]


v.loki_query = loki_err_fail
r._DETAIL_CACHE.clear()
setstate({"beta": {"rounds": [active({**{k: dict(DONE_V) for k in ("kvkmap-1", "kvkmap-2", "center")},
                                      "canary": {"maintain_id": "720"}}, canary_server="340")]}})
check("verify --mark-ok:error 扫描失败 → exit 4 不标记(查不了不等于没有)",
      exit_code(v.cmd_verify, vargs(accept_errors=False)) == d.GATE_EXIT and not r._active("beta").get("canary_log_ok_ts"))

# H4:Loki 正常但没锚点时,kadmin「容器在跑」不能顶替 Start Success;只在 Loki 查不了时佐证
v.loki_query = lambda *a, **k: []
_kadmin.query_apps = lambda env: APPS
det = p.verify_detail(d, "gold", [{"id": "2570", "typeName": "PlayService"}], NOWS - 300, grace=0)
check("Loki 正常但无锚点 + kadmin Run → 仍 ✗(附 kadmin 信息供 --accept-missing)",
      det["2570"][0] == "missing" and "kadmin" in det["2570"][1])
check("interrupt 门禁调验活时不认 kadmin 佐证", False in VS_KADMIN)

# 文档 7:熔断中再等也查不了,不该白等宽限
v.loki_query = loki_down
p._LOKI["down_until"] = time.time() + 600
t0 = time.time()
p.verify_detail(d, "gold", [{"id": "2570", "typeName": "PlayService"}], NOWS - 300, grace=120)
check("Loki 熔断中 → 验活不等 120s 宽限,直接走 kadmin", time.time() - t0 < 5)
p._LOKI["down_until"] = 0
v.loki_query = fake_loki_batch
_kadmin.query_apps = lambda env: {}

# M5:坏 JSON 不能静默当空(下一次写入会清空轮次与 force 留痕);写入是原子替换
TMP.write_text("{坏了", encoding="utf-8")
check("状态文件坏了 → exit 1,不当成空", exit_code(d.load_state) == 1)
bg.FREEZE_FILE.write_text("5", encoding="utf-8")
check("冻结记录不是 JSON 对象 → exit 1(不静默按空记录继续、丢别的 env 的 holder)", exit_code(bg._rec) == 1)
FREEZE.unlink(missing_ok=True)
setstate({})
d.save_state({"beta": {"x": 1}})
check("save_state 原子替换,不留临时文件", d.load_state() == {"beta": {"x": 1}}
      and not list(TMP.parent.glob(TMP.name + ".*.tmp")))

print("\n=== 44) interrupt 启服后:验本单所有已启服批次,不只当前批次 ===")
# Given 第 1 批已放服但 330 没起来,iGame 仍推进到第 2 批「测试」  When interrupt
# Then 拒绝:中断不回滚,只验当前批次会放行,330 就一直停着
from unittest.mock import patch

VS_CALLS, BAD = [], set()


def fake_vs(d_, env, recs, since, grace=None, allow_kadmin=True):
    ids = [str(x["id"]) for x in recs]
    VS_CALLS.append((ids, since, allow_kadmin))
    return not (set(ids) & BAD), ["  (mock %s)" % ",".join(ids)]


def morder(*sts, curr):
    bs = [{"id": i, "batchNumber": i + 1, "status": s, "stopTime": (i + 1) * 1000,
           "batchServers": [{"serverId": str(330 + 10 * i), "serverTypeName": "PlayService"}]}
          for i, s in enumerate(sts)]
    return {"batches": bs, "currBatchId": curr, "currBatchStatus": sts[curr], "currBatchNextStatus": None}


setstate({})
with patch.object(p, "verify_services", fake_vs):
    DETAIL["801"] = morder(10, 7, 1, curr=1)
    BAD.add("330"); VS_CALLS.clear(); WRITES.clear()
    rc = exit_code(d.cmd_interrupt, ns(id="801", reason="止损", apply=True))
    check("第 1 批 330 没起来、当前第 2 批正常 → 拒绝 exit 4 零写", rc == d.GATE_EXIT and WRITES == [])
    check("…第 1、2 批各按自己的 stopTime 验且都不认 kadmin 佐证,未开始的第 3 批不验",
          VS_CALLS == [(["330"], 1.0, False), (["340"], 2.0, False)])
    BAD.clear(); VS_CALLS.clear(); WRITES.clear()
    rc = exit_code(d.cmd_interrupt, ns(id="801", reason="止损", apply=True))
    check("已启服批次全起来 → 放行并真发中断", rc is None and WRITES == [d.R_INTERRUPT])
    DETAIL["802"] = morder(10, 7, 4, curr=1)
    VS_CALLS.clear(); WRITES.clear()
    rc = exit_code(d.cmd_interrupt, ns(id="802", reason="止损", apply=True))
    check("当前批次已启服、但第 3 批在停服中 → 拒绝 exit 4 零写,不去验活",
          rc == d.GATE_EXIT and WRITES == [] and VS_CALLS == [])
    rc = exit_code(d.cmd_interrupt, ns(id="802", reason="止损", apply=True, force=True, force_reason="演练"))
    check("…--force --force-reason 越过并留痕,已启服批次照验",
          rc is None and WRITES == [d.R_INTERRUPT] and [c[0] for c in VS_CALLS] == [["330"], ["340"]]
          and "停服→启服之间" in (d.load_state().get("_force_log") or [{}])[-1].get("what", ""))

print("\n=== 45) run --servers:单给 MapService 不能生成只停启 map 的单 ===")
ids_ = lambda recs: [x["id"] for x in recs]
setstate({})
WRITES.clear()
check("单给 map 331 → exit 1", exit_code(p.expand_servers, d, "beta", ["331"]) == 1)
check("…run dry-run 同样被拦、零写", exit_code(p.cmd_run, run_new("331", apply=False)) == 1 and WRITES == [])
check("331 与配对的 330 一起给 → 通过,map 先 play 后、去重",
      ids_(p.expand_servers(d, "beta", ["331", "330"])) == ["331", "330"])
check("只给 330 → 照旧自动带上 331", ids_(p.expand_servers(d, "beta", ["330"])) == ["331", "330"])
check("KvkMap 单节点不受影响", ids_(p.expand_servers(d, "beta", ["902"])) == ["902"])
check("续跑(pair_maps=False)单给 map → 不拦", ids_(p.expand_servers(d, "beta", ["331"], pair_maps=False)) == ["331"])
DETAIL["803"] = od(10)
DETAIL["803"]["autoProcess"] = 1
rc = exit_code(p.cmd_run, ns(resume="803", servers="331", tag=None, total_timeout=5))
check("run --resume --servers 331(网页单本就只有 map)dry-run → 不拦", rc is None and WRITES == [])
_ark0 = d.ark


def ark_orphan(env, route, *a, **kw):
    r_ = _ark0(env, route, *a, **kw)
    if route == d.R_SERVERS:
        r_["data"]["c1"]["MapService"].append({"id": "361", "typeName": "MapService", "typeId": 2, "clusterName": "c1"})
    return r_


d.ark = ark_orphan
check("孤立 map(没有配对 play)→ 按单个部,不拦", ids_(p.expand_servers(d, "beta", ["361"])) == ["361"])
d.ark = _ark0

print("\n=== 46) 冻结记录跨进程互斥:读改写在锁内,等导表 / 等在途构建不占锁 ===")
# Given 开关开着  When freeze 等在途构建期间,另一方 thaw 清掉了冻结记录并打开了开关
# Then 不把等待前读到的旧记录写回来(否则开关是开的、记录却说冻结着,门禁照样放行)
REAL_WAIT = bg._wait


def thawed_while_waiting(tag, timeout):
    bg._rec_put(None)
    KA["active"] = 1
    return REAL_WAIT(tag, timeout)


setstate({})
ka_reset(active=1)
jolt_reset()
HEADS[0] = dict(H0)
with patch.object(bg, "_wait", thawed_while_waiting):
    rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
check("等在途构建期间记录被 thaw 清掉 → exit 1 提示重跑,不把旧记录写回来",
      rc == 1 and not bg._rec() and "重跑 build freeze" in out)

# Given master 导表在跑、随后还有构建在途  When freeze --apply
# Then 两段长等待(导表 40 分钟 / 在途构建 30 分钟)都不占锁,只有「读记录 → 落盘 → 关开关」在锁内
DEPTH = {}


def wait_probe(tag, timeout):
    DEPTH["build"] = bg._LOCK_DEPTH
    return REAL_WAIT(tag, timeout)


def put_probe(path, form):
    DEPTH["put"] = bg._LOCK_DEPTH
    return fake_web_put(path, form)


setstate({})
ka_reset(active=1)
KA["hist_seq"] = [[kb(501, "executing"), kb(500, "success")], [kb(501, "executing"), kb(500, "success")],
                  [kb(501, "success"), kb(500, "success")]]
jolt_reset(seq=[[jb(1193)], [jb(1193, result="SUCCESS")]], hooks={1: lambda: DEPTH.update(export=bg._LOCK_DEPTH)})
with patch.object(bg, "_wait", wait_probe), patch.object(bg, "_web_put", put_probe):
    rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True, export_wait="yes"))
check("等导表、等在途构建都不占锁;关开关在锁内",
      rc is None and DEPTH == {"export": 0, "build": 0, "put": 1} and bg.frozen_for("beta")["build"]["hid"] == 501)
jolt_reset()

CHILD = r'''
import sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import build_gate as bg
bg.FREEZE_FILE = Path(sys.argv[2])
with bg._locked():
    rec = bg._rec()
    print("locked", flush=True)
    time.sleep(float(sys.argv[3]))
    rec["holders"] = sorted(set(rec.get("holders") or []) | {"hotfix:gold"})
    bg._rec_put(rec)
'''


def hotfix_joins(secs=1.0):
    """另一个进程拿锁 → 先读记录 → 睡 secs 秒(模拟 freeze 里的网络调用)→ 加入 hotfix:gold 写回。"""
    pr = _sp.Popen([sys.executable, "-c", CHILD, str(Path(bg.__file__).resolve().parent), str(bg.FREEZE_FILE),
                    str(secs)], stdout=_sp.PIPE, text=True)
    box = []
    t = threading.Thread(target=lambda: box.append(pr.stdout.readline().strip()), daemon=True)
    t.start()
    t.join(10)
    if not box:
        pr.kill()
        raise AssertionError("子进程 10s 内没拿到锁:锁可能泄漏(_locked 没解锁)")
    return pr, box[0] == "locked"


setstate({})
ka_reset(active=1)
pr, got = hotfix_joins()
t0 = time.time()
rc = exit_code(bg.cmd_build, bargs("freeze", apply=True))
waited = time.time() - t0
pr.wait(10)
check("另一进程持锁期间 freeze → 等它写完(≥0.5s)再合并,两个持有者都在、构建已确认",
      got and pr.returncode == 0 and rc is None and waited >= 0.5
      and bg._rec().get("holders") == ["deploy:beta", "hotfix:gold"] and bg._rec().get("build"))
KA["puts"].clear()
bg._rec_put({**bg._rec(), "holders": ["deploy:beta"]})
pr, got = hotfix_joins()
rs = bg.release("beta")
pr.wait(10)
check("另一进程持锁加入期间 beta 收尾 → 判为还有持有者(kept),开关保持关闭",
      got and pr.returncode == 0 and rs == "kept" and KA["active"] == 0 and KA["puts"] == []
      and bg._rec().get("holders") == ["hotfix:gold"])
with bg._locked():
    with bg._locked():
        nested = bg._LOCK_DEPTH == 2
check("同进程嵌套加锁可重入、退出后归零", nested and bg._LOCK_DEPTH == 0)

# Given 本工具关的开关、beta 是最后一个持有者  When release 补构建(ls-remote / 等 15s / execute 可达数分钟)
# Then 补构建不占锁(rebuild_pending 已落盘挡住新 freeze),办妥后进锁清记录
setstate({})
ka_reset(active=1)
exit_code(bg.cmd_build, bargs("freeze", apply=True))
RB = {}


def rebuild_probe(env, rec, just_enabled):
    RB.update(depth=bg._LOCK_DEPTH, pending=bg._rec().get("rebuild_pending"))
    return True


with patch.object(bg, "rebuild", rebuild_probe):
    rs = bg.release("beta")
check("补构建在锁外跑、期间 rebuild_pending 已落盘;办妥后清记录",
      rs == "restored" and RB == {"depth": 0, "pending": True} and not bg._rec() and KA["active"] == 1)

# Given 补构建期间记录已被别处清掉并开了新一轮冻结  When 补构建办妥  Then 不删别人的新记录
setstate({})
ka_reset(active=1)
exit_code(bg.cmd_build, bargs("freeze", apply=True))
NEW = {"tag": "master", "holders": ["hotfix:gold"], "by_us": True}
with patch.object(bg, "rebuild", lambda env, rec, just_enabled: bg._rec_put(NEW) or True):
    rs = bg.release("beta")
check("补构建期间记录换成了新一轮冻结 → 不误删", rs == "restored" and bg._rec() == NEW)
bg._rec_put(None)

# Given 另一窗口正在读冻结记录(Windows 上 os.replace 会撞 PermissionError)  When 写记录  Then 短暂重试后写成
REAL_REPLACE, HITS = _os.replace, []


def busy_once(src, dst):
    HITS.append(1)
    if len(HITS) == 1:
        raise PermissionError(32, "being used by another process")
    REAL_REPLACE(src, dst)


with patch.object(bg.os, "replace", busy_once):
    bg._rec_put({"tag": "master", "holders": ["deploy:beta"]})
check("os.replace 撞读方占用 → 重试后写成", len(HITS) == 2 and bg._rec().get("holders") == ["deploy:beta"])
PathCls, HITS = type(bg._freeze_file()), []
REAL_UNLINK = PathCls.unlink


def unlink_busy_once(self, missing_ok=False):
    HITS.append(1)
    if len(HITS) == 1:
        raise PermissionError(32, "being used by another process")
    REAL_UNLINK(self, missing_ok=missing_ok)


with patch.object(PathCls, "unlink", unlink_busy_once):
    bg._rec_put(None)
check("删记录撞读方占用 → 重试后删掉(thaw 不崩在最后一步)", len(HITS) == 2 and not bg._rec())

# Given 等导表期间别处进入「补构建未完成」  When 进锁重读被门禁拒绝(exit 4)  Then 锁已释放,下一个进程立刻能拿到
setstate({})
ka_reset(active=1)
with patch.object(bg, "_wait_exports", lambda tag, args: bg._rec_put(
        {"tag": "master", "holders": ["hotfix:gold"], "rebuild_pending": True}) or True):
    rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
pr, got = hotfix_joins(0)
pr.wait(10)
check("锁内门禁拒绝 → exit 4,锁已释放(另一进程立刻拿到)",
      rc == d.GATE_EXIT and bg._LOCK_DEPTH == 0 and got and pr.returncode == 0 and KA["puts"] == [])

# Given 另一进程一直占着锁  When 等到 LOCK_TIMEOUT  Then exit 1 说清去查哪个进程,不无限等
setstate({})
pr, got = hotfix_joins(1.5)
with patch.object(bg, "LOCK_TIMEOUT", 0.2), patch.object(bg, "LOCK_POLL", 0.05):
    rc, out = out_of(bg.release, "beta")
pr.wait(10)
check("等锁超时 → exit 1,提示先确认没有别的 deploy / hotfix 进程卡住",
      got and rc == 1 and bg._LOCK_DEPTH == 0 and ".lock" in out and "deploy / hotfix" in out)
setstate({})

print("\n=== 47) 请求参数保护与 Kadmin 失败文案(真实函数,HTTP mock) ===")


def curl_unquote(s):
    """curl 配置文件引号串的解码(\\\\ \\" \\n \\r \\t),用来验证转义可逆。"""
    out_, it = [], iter(s[1:-1])
    for c in it:
        if c == "\\":
            n = next(it)
            c = {"n": "\n", "r": "\r", "t": "\t"}.get(n, n)
        out_.append(c)
    return "".join(out_)


# Given 带 iGame token / clientId 的请求、超过 Windows 命令行上限的 payload  When curl_json
# Then 凭据与 payload 只经 stdin 的 curl 配置传入,进程参数(进程列表可见)里没有
with patch.object(d.subprocess, "run") as run:
    run.return_value = _sp.CompletedProcess([], 0, b'{"success":true}', b'')
    payload = {"text": '中文\\path\n\t"quote"' * 4000}
    result = REAL_CURL_JSON("https://example.invalid/api?reason=a%20b", body=payload,
                            headers={"Authorization": "Bearer test-private-token", "clientId": "test-private-client"},
                            method="PUT")
    argv, cfg = run.call_args.args[0], run.call_args.kwargs["input"].decode("utf-8")
    opts = dict(ln.split(" = ", 1) for ln in cfg.splitlines() if not ln.startswith("header"))
    check("凭据及超过 Windows 参数上限的 payload 经 stdin,不进进程参数",
          result == {"success": True} and len(cfg) > 32767 and argv[-2:] == ["-K", "-"]
          and "test-private" not in " ".join(argv) and "example.invalid" not in " ".join(argv)
          and 'header = "Authorization: Bearer test-private-token"' in cfg
          and 'header = "clientId: test-private-client"' in cfg)
    check("curl 配置一项一行(值内换行已转义),含 url、方法、JSON 类型",
          len(cfg.splitlines()) == 6 and opts.get("url") == '"https://example.invalid/api?reason=a%20b"'
          and opts.get("request") == '"PUT"' and 'header = "Content-Type: application/json"' in cfg)
    check("body 转义可逆:按 curl 引号规则解码后就是原 JSON",
          json.loads(curl_unquote(opts.get("data-binary", '""'))) == payload)
    run.return_value = _sp.CompletedProcess([], 0, b'{"ok":1}', b'')
    REAL_CURL_JSON("https://example.invalid/get")
    cfg = run.call_args.kwargs["input"].decode("utf-8")
    check("无 body 的 GET:不带 data-binary / Content-Type / request", cfg == 'url = "https://example.invalid/get"\n')
    check("Windows 上带 --ssl-revoke-best-effort(吊销检查离线时 curl 不退 60),与 hotfix 一致",
          ("--ssl-revoke-best-effort" in run.call_args.args[0]) == (sys.platform == "win32"))

for failure in ("401 请登录", "403 权限不足", "服务返回非 JSON"):
    setstate({})
    ka_reset(active=1)
    web_mock = patch.object(bg, "_web_put", return_value={"success": False, "error": failure})
    if "非 JSON" in failure:
        web_mock = patch.object(bg, "_web_put", side_effect=RuntimeError(failure))
    with web_mock:
        before_writes = len(WRITES)
        rc, out = out_of(bg.cmd_build, bargs("freeze", apply=True))
    check(f"{failure} → freeze 拒绝,提示 Inner 人工处理,没有 iGame 写请求",
          rc == d.GATE_EXIT and "需要操作人手工关闭" in out and "Inner" in out
          and KA["active"] == 1 and len(WRITES) == before_writes)

with patch.dict(_os.environ, {"X3_KADMIN_WEB_TOKEN": fake_jwt(int(time.time()) + 86400)}), \
        patch.object(bg.subprocess, "run", return_value=_sp.CompletedProcess([], 0, b'<html>login page</html>', b'')):
    rc, out = out_of(REAL_WEB_PUT, "/workflow/active", {"id": 1345, "activeStatus": 0})
check("真实前端响应非 JSON → 让人核对服务 / SSO 错误及登录态,不断言「多半是 token 过期」",
      rc is not None and "SSO" in out and "login page" in out and "多半是 token 过期" not in out)

# Given 凭据齐全、token 未到期  When check-env PASS  Then 说明它没验权限(2026-10-29 gold:PASS 之后 freeze 仍可能因权限失败)
with patch.dict(_os.environ, {"X3_IGAME_TOKEN_BETA": "t" * 20, "X3_IGAME_CLIENTID_BETA": "c" * 20}):
    rc, out = out_of(d.cmd_check_env, ns(env="beta"))
check("check-env PASS 时注明只查存在性与有效期、不验读写权限,并指出各自怎么验",
      rc is None and "result: PASS" in out and "不联网验证" in out and "build status" in out and "回读" in out)
setstate({})

print("\n=== W) 镜像预热:构建门禁之后、排时刻表之前;失败不拦部署 ===")
# 契约来自 iGame 前端 mirror-warm-up 组件(2026-11-17 igame-dev bundle);dev 实测 POST 500 时平台已落一条永远「预热中」的记录
import warmup as wu

CLOCK = [0.0]
_real_time = time.time
time.time = lambda: _real_time() + CLOCK[0]
wu.SLEEP = lambda s: CLOCK.__setitem__(0, CLOCK[0] + 120)  # 每轮询一次,时钟前进 2 分钟
WU = {}


def wu_reset(post=None, polls=None, running=None):
    WU.clear()
    WU.update(calls=[], running=running or [], polls=list(polls or [wst("END_WARM_UP", 2, 2)]),
              post=post or {"success": True, "data": wst("WARMING_UP", 0, 2)})
    CLOCK[0] = 0.0


def wst(status, ok_n, total, tag="dev"):
    return {"id": 7, "imageTag": tag, "status": status, "successCount": ok_n, "totalCount": total,
            "opsUrl": "https://ops/x/7"}


def ark_wu(env, route, body=None, method=None, path_args=None, timeout=40):
    if route.startswith("/maintain_image/"):
        WU["calls"].append((route, method, body))
        if route == wu.R_WARMUP_LIST:
            return {"success": True, "data": WU["running"]}
        if route == wu.R_WARMUP:
            WRITES.append(route)
            return WU["post"]
        seq = WU["polls"]
        got = seq.pop(0) if len(seq) > 1 else seq[0]
        return {"success": False, "code": "500", "message": "boom"} if got is None else {"success": True, "data": got}
    resp = fake_ark(env, route, body, method, path_args, timeout)
    if route == d.R_SERVERS:  # 330/340 各在一台宿主机,350 没有 hostName(dev 上 393/402 个 service 都是这样)
        for arr in resp["data"]["c1"].values():
            for x in arr:
                x["hostName"] = "" if x["id"] in ("350", "351") else "gs-%d" % (int(x["id"]) // 10 * 10)
    return resp


def submitted():
    return next(b for rt, b, _ in WRITE_ARGS if rt == d.R_SUBMIT)


def wu_run(servers="330,340,350", **kw):
    WRITES.clear()
    WRITE_ARGS.clear()
    return out_of(p.cmd_run, run_new(servers, **kw))


_ark0, _follow0 = d.ark, p._follow
d.ark, p._follow = ark_wu, (lambda *a, **k: None)  # 只测「预热 → 提交」这一段,盯盘验活在别的用例
setstate({})

# Given 330/340 有宿主机、350 没有,dev 已有一条 8 个月前的僵尸预热记录
# When run --apply  Then 先预热两台主机,等到 END_WARM_UP,再按预热结束时刻排时刻表提交,维护单带 warmUpId
wu_reset(running=[{"id": 3, "imageTag": "dev", "status": "WARMING_UP", "successCount": 0, "totalCount": 1,
                   "opsUrl": None, "createdAt": int(_real_time() * 1000) - 240 * 86400_000, "createdByName": "某人"}],
         polls=[wst("WARMING_UP", 1, 2), wst("END_WARM_UP", 2, 2)])
t0 = _real_time()
rc, out = wu_run()
body = next(b for rt, _, b in WU["calls"] if rt == wu.R_WARMUP)
check("有宿主机 → 先预热后提交(WRITES = warmUp, submit)", rc is None and WRITES == [wu.R_WARMUP, d.R_SUBMIT])
check("预热请求 = {imageTag, hostNames 去重, serverIds 全部 service}",
      body["imageTag"] == "dev" and body["hostNames"] == ["gs-330", "gs-340"] and len(body["serverIds"]) == 6)
check("维护单带 warmUpId = 预热记录 id", submitted().get("warmUpId") == 7)
check("时刻表按预热结束重排:首批停服 ≥ 预热耗时 4 分钟 + --stop-in 4 分钟",
      submitted()["firstBatchStopTime"] >= int(t0 + 240 + 240) // 60 * 60 * 1000)
check("列出已有的进行中预热并标出疑似僵尸记录,不因它拦住", "进行中" in out and "僵尸" in out)
check("报出没有 hostName 不在预热范围的 service", "350" in out and "hostName" in out)

# Given 所选 service 都没有 hostName  Then 不发任何预热请求,不带 warmUpId(前端同样提示「主机数量为 0,无法预热」)
wu_reset()
rc, out = wu_run("350")
check("没有宿主机 → 跳过预热,零预热请求,不带 warmUpId",
      rc is None and WU["calls"] == [] and WRITES == [d.R_SUBMIT] and "warmUpId" not in submitted())

# Given 预热接口 500(dev 实测:运维 rpc_proxy 404,平台已落一条永远「预热中」的记录)
wu_reset(post={"success": False, "code": "500", "message": "404 Not Found: Cannot POST /api/rpc_proxy/system"})
rc, out = wu_run()
check("预热发起失败 → 告警后照常提交,不带 warmUpId(残留记录不能当预热成功)",
      rc is None and WRITES == [wu.R_WARMUP, d.R_SUBMIT] and "warmUpId" not in submitted()
      and "预热发起失败" in out and "rpc_proxy" in out)

# Given 预热一直没结束  When 超过 --warmup-wait  Then 带 warmUpId 继续(网页上预热中也能提交并带 id)
wu_reset(polls=[wst("WARMING_UP", 1, 2)])
rc, out = wu_run(warmup_wait=4)
check("等待超时 → 告警并带 warmUpId 继续", rc is None and submitted().get("warmUpId") == 7 and "仍未结束" in out)

# Given 预热结束但只有部分主机成功
wu_reset(polls=[wst("END_WARM_UP", 1, 2)])
rc, out = wu_run()
check("部分主机失败 → 告警 1/2 并带 warmUpId 继续", rc is None and submitted().get("warmUpId") == 7 and "1/2" in out)

# Given 平台回的预热记录 tag 与本次 tag 不一致(前端只在 imageTag == serverVersion 时带 id)
wu_reset(post={"success": True, "data": wst("WARMING_UP", 0, 2, tag="other")})
rc, out = wu_run()
check("预热记录 tag 不一致 → 不带 warmUpId", rc is None and "warmUpId" not in submitted())

# Given dry-run  Then 只读:打印预热计划,不发起预热
wu_reset()
rc, out = wu_run(apply=False)
check("dry-run → 打印预热主机,零写请求", rc is None and WRITES == [] and "gs-330" in out
      and all(rt != wu.R_WARMUP for rt, _, _ in WU["calls"]))

# Given 构建门禁拒绝(master 未冻结等)  Then 不能先预热:master 是覆盖式 tag,门禁前预热可能把旧镜像拉进主机缓存
wu_reset()
with patch.object(p.B, "enforce", side_effect=SystemExit(d.GATE_EXIT)):
    rc, out = wu_run()
check("构建门禁拒绝 → exit 4 且零预热请求", rc == d.GATE_EXIT and WU["calls"] == [] and WRITES == [])

wu_reset()
rc, out = wu_run(warmup="off")
check("--warmup off → 不预热、不带 warmUpId", rc is None and WU["calls"] == [] and "warmUpId" not in submitted())

a = d.build_parser().parse_args(["run", "--env", "beta", "--tag", "dev", "--servers", "330"])
check("run 默认 --warmup auto、--warmup-wait 10", a.warmup == "auto" and a.warmup_wait == 10)

# Given dev(预热 POST 必 500,每次都会在平台留一条永远「预热中」的记录,挡住同事在网页上点预热)
# Then auto = dev 不预热、beta/gold 预热;显式 --warmup on 仍可在 dev 上试
check("--warmup auto:dev 关,beta/gold 开;显式 on/off 照办",
      [wu.enabled(e, ns(warmup="auto")) for e in ("dev", "beta", "gold")] == [False, True, True]
      and wu.enabled("dev", ns(warmup="on")) and not wu.enabled("gold", ns(warmup="off")))
wu_reset()
rc, out = wu_run(warmup="auto")
check("beta + auto → 照常预热", rc is None and submitted().get("warmUpId") == 7)

# Given 超时时记录 0 进度且无运维链接(dev 僵尸记录的样子)  Then 不带 warmUpId:平台怎么用这个 id 还没确认,别把卡死的带进去
wu_reset(post={"success": True, "data": dict(wst("WARMING_UP", 0, 2), opsUrl=None)},
         polls=[dict(wst("WARMING_UP", 0, 2), opsUrl=None)])
rc, out = wu_run(warmup_wait=4)
check("超时且 0 进度、无运维链接 → 不带 warmUpId", rc is None and "warmUpId" not in submitted() and "卡住" in out)

# Given 进度查询接口一直失败  Then 打出失败,超时时说明查了几次失败,分得清「平台没回」和「预热慢」
wu_reset(polls=[None])
rc, out = wu_run(warmup_wait=4)
check("进度查询失败 → 打一行失败原因,超时汇总失败次数",
      out.count("查预热进度失败") == 1 and "boom" in out and "查询失败 2 次" in out)

# Given 平台回 END_WARM_UP 但 totalCount 为 0
wu_reset(polls=[wst("END_WARM_UP", 0, 0)])
rc, out = wu_run()
check("结束但无主机计数 → 不报「0/0 台成功」,仍带 warmUpId",
      "0/0 台" not in out and "主机数" in out and submitted().get("warmUpId") == 7)

# Given 本次跳过预热  Then state 的 warmup 键记本次跳过,不留上一次的结果误导复盘
wu_reset()
wu_run()
wu_run("350")
check("跳过预热 → state 记本次跳过原因", "跳过" in d.state_get("beta", "warmup")["result"])

PA = []
out_of(wu._show_running, ns(ark=lambda env, route, **k: (PA.append(k["path_args"]), {"success": True, "data": []})[1],
                            ok=d.ok), "beta", "a/b c")
check("查进行中预热的 tag 做 URL 编码", PA == [{"tag": "a%2Fb%20c"}])

d.ark, p._follow = _ark0, _follow0
time.time = _real_time
setstate({})

TMP.unlink(missing_ok=True)
FREEZE.unlink(missing_ok=True)
FREEZE.with_name(FREEZE.name + ".lock").unlink(missing_ok=True)
print("\n" + ("ALL PASS" if allok else "HAS FAIL"))
sys.exit(0 if allok else 1)
