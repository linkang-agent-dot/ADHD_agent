"""Center/Map/Kvk 多服务 reload / verify-svc / release 分 key 离线测试(2026-10-23 gold 复盘:reload 只支持 Play)。

  S1 reload --service Center/Map/Kvk 默认 dry-run:只打印 GM payload,不发任何 HTTP
  S2 门禁:没有对应 release 记录 → exit 4;Center 只认自己的 release,Play release 不能顶替
  S3 --apply:Center/Kvk 发 61;Map 单服 serverIds=Play 服号;落 svc.<Type>,不碰 Play 的 release/allserver/canary_reload
  S4 Map 全服门禁:没有试水 / 试水未 verify / 观察不足 / md5 不一致 → exit 4
  S5 release --type CenterService 写 svc.CenterService.release,不覆盖 Play 的 release;oops-recap --type 同理
  S6 verify-svc Map --all-server:期望集−实际集,审核服 9999 豁免,缺服 FAIL;KVK 901~905 单列;
     聚合查询漏返回的服逐服复核
  S7 verify-svc Center 单服:通过 / md5 不符 FAIL
  S8 新 plan 清掉 svc.*(随 <env> 一起),保留 cprev_exclude
  S9 md5 非 32 位 hex / Map 参数互斥 → 拒绝
  S10 state 命令末尾按类型打 [svc] 摘要(审查 2026-10-23 第 1 条);无 svc 记录时不输出
  S11 Kvk 派发轮询只按 901~905 过滤;verify-svc Map 单服 Reload Start 找不到时提示 --server 要填 Play 服号
  S12 verify-svc 失败签名(2026-10-28 gold Map 2911 回放):成功行「ValidateHotfixAssembly finished」与他服
      「skill scene not match」不算失败;单服只查本服;全服只算期望集;「script md5 not match」/ reload[N] FAILED → FAIL;
      Kvk 报错对比只看 901~905(不被紧挨着的 Map 全服 warn 带偏)
  S13 「Thread[N:] maybe too busy」是 HOTFIX_NOISE(用户 2026-10-28 裁定):Map 全服 56 服各 1 条 → PASS
"""
import argparse
import contextlib
import io
import json
import re
import sys
import tempfile
import time
from pathlib import Path

import hotfix_cli as h

TMP = Path(tempfile.gettempdir()) / "_x3_svc_test_state.json"
h.STATE_FILE = TMP
h.BG.FREEZE_FILE = Path(tempfile.gettempdir()) / "_x3_svc_test_freeze.json"
_SAVED = {k: getattr(h, k) for k in ("curl_json", "igame_headers", "loki_query", "query_apps", "ka_post",
                                      "_enforce_build_freeze", "_build_history")}
_SAVED_SLEEP = time.sleep
time.sleep = lambda s: None
allok = True
now = int(time.time())
CMD5, MMD5 = "c1" * 16, "d2" * 16


def setstate(d):
    TMP.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def getstate():
    return json.loads(TMP.read_text(encoding="utf-8"))


def check(title, ok, detail=""):
    global allok
    allok &= bool(ok)
    print(("  [PASS] " if ok else "  [FAIL] ") + title + ("" if ok else "  " + detail))


def run(fn, ns):
    buf, code = io.StringIO(), None
    with contextlib.redirect_stdout(buf):
        try:
            fn(ns)
        except SystemExit as e:
            code = e.code
    return code, buf.getvalue()


def rns(svc, **kw):
    base = {"env": "gold", "md5": CMD5, "wait": 10, "remark": "t", "force": False, "force_reason": None,
            "all_server": False, "servers": None, "service": svc, "apply": False}
    return argparse.Namespace(**{**base, **kw})


PLAN = {"ts": now - 7200, "head": "9714f0198147", "base": "1393fa92dcdc", "tables": ["ActvOnline.bytes"],
        "service_type": "PlayService"}
PLAY_REL = {"ts": now - 3600, "status": "success", "servers": "all", "type": "PlayService", "host_n": 34,
            "host_m": 34, "server_ids": [], "recap_ok_ts": now - 3500}
CENTER_REL = dict(PLAY_REL, type="CenterService", servers="61", host_n=1, host_m=1)

posted = []


def _igame(url, **k):
    if "gm-operate/add" in url:
        posted.append(json.loads(k["body"]["gmCommand"][0]))
        return {"success": True, "data": {"id": 5960}}
    return {"data": {"contents": [{"status": 5, "executeTime": now}]}}


try:
    h.igame_headers = lambda env: {}
    h.curl_json = _igame
    h.loki_query = lambda *a, **k: []

    print("=== S1) 默认 dry-run:不发 HTTP ===")
    setstate({"gold": {"plan": PLAN, "release": PLAY_REL, "svc": {"CenterService": {"release": CENTER_REL}}}})

    def _boom(*a, **k):
        raise RuntimeError("dry-run 不该发 HTTP")

    h.curl_json = _boom
    code, out = run(h.cmd_reload, rns("Center"))
    check("S1 Center dry-run 打印 ReloadCenterServer / serverIds=61 且未提交",
          code is None and "ReloadCenterServer" in out and '"serverIds": "61"' in out and "[dry-run]" in out, out[-300:])
    code, out = run(h.cmd_reload, rns("Kvk", md5=MMD5))
    check("S1 Kvk dry-run 发给 Center 61(ReloadKvkServer)",
          code is None and "ReloadKvkServer" in out and '"serverIds": "61"' in out, out[-300:])
    code, out = run(h.cmd_reload, rns("Map", md5=MMD5, servers="2960"))
    check("S1 Map 单服 serverIds=Play 服号 2960(不是 Loki 的 2961)",
          code is None and "ReloadMapServer" in out and '"serverIds": "2960"' in out, out[-300:])
    h.curl_json = _igame

    print("\n=== S2) 门禁:Center 只认自己的 release ===")
    setstate({"gold": {"plan": PLAN, "release": PLAY_REL}})
    posted.clear()
    code, out = run(h.cmd_reload, rns("Center", apply=True))
    check("S2 只有 Play release → Center reload exit 4,未提交 GM", code == h.GATE_EXIT and not posted, f"{code} {out[-300:]}")
    setstate({"gold": {"plan": PLAN, "svc": {"CenterService": {"release": dict(CENTER_REL, status="pending")}}}})
    code, out = run(h.cmd_reload, rns("Center", apply=True))
    check("S2 Center release 未 success → exit 4", code == h.GATE_EXIT and not posted, out[-300:])
    setstate({"gold": {"plan": PLAN}})
    code, out = run(h.cmd_reload, rns("Map", md5=MMD5, servers="2960", apply=True))
    check("S2 Map 无 Play release → exit 4", code == h.GATE_EXIT and not posted, out[-300:])

    print("\n=== S3) --apply:落 svc.<Type>,不碰 Play 记录 ===")
    play_snapshot = {"plan": PLAN, "release": PLAY_REL,
                     "allserver": {"ts": now - 1000, "md5": "ee" * 16, "gm_id": 5962},
                     "canary_reload": {"epoch": now - 2000, "server": "2960", "md5": "ee" * 16, "gm_id": 5959}}
    setstate({"gold": dict(json.loads(json.dumps(play_snapshot)), svc={"CenterService": {"release": CENTER_REL}})})
    posted.clear()
    code, out = run(h.cmd_reload, rns("Center", apply=True))
    st = getstate()
    g = st["gold"]
    check("S3 Center apply:GM=ReloadCenterServer/61,svc.CenterService.allserver 落盘",
          code is None and posted == [{"cmd": "ReloadCenterServer", "args": [CMD5], "playerIds": "", "serverIds": "61"}]
          and g["svc"]["CenterService"]["allserver"]["md5"] == CMD5, f"{code} {posted} {out[-300:]}")
    check("S3 Play 的 release / allserver / canary_reload 原样不变",
          all(g[k] == play_snapshot[k] for k in ("release", "allserver", "canary_reload")), str(g)[:300])
    hist = st.get("_plan_history") or []
    check("S3 _plan_history 记 service_type=CenterService(c-prev --type CenterService 据此解释)",
          hist and hist[-1]["service_type"] == "CenterService" and hist[-1]["md5"] == CMD5, str(hist))

    setstate({"gold": {"plan": PLAN, "release": PLAY_REL}})
    posted.clear()
    code, out = run(h.cmd_reload, rns("Map", md5=MMD5, servers="2960", apply=True))
    g = getstate()
    check("S3 Map 单服 apply:serverIds=2960,svc.MapService.canary_reload 落盘,Play 无 canary_reload",
          code is None and posted and posted[0].get("serverIds") == "2960" and "allServer" not in posted[0]
          and g["gold"]["svc"]["MapService"]["canary_reload"]["server"] == "2960"
          and "canary_reload" not in g["gold"], f"{code} {posted} {out[-300:]}")
    notes = g.get("_reload_notes") or []
    check("S3 Map 单服自动登记 reload note,服号用 Loki serverid(2961)",
          notes and notes[-1]["service_type"] == "MapService" and notes[-1]["server"] == "2961", str(notes))

    print("\n=== S4) Map 全服门禁 ===")
    base = {"plan": PLAN, "release": PLAY_REL}
    cases = {
        "无试水": {},
        "试水未 verify": {"svc": {"MapService": {"canary_reload": {"epoch": now - 3000, "server": "2960", "md5": MMD5}}}},
        "观察不足": {"svc": {"MapService": {
            "canary_reload": {"epoch": now - 120, "server": "2960", "md5": MMD5},
            "verify": {"reload_epoch": now - 120, "result": "PASS"}}}},
        "md5 不一致": {"svc": {"MapService": {
            "canary_reload": {"epoch": now - 3000, "server": "2960", "md5": "aa" * 16},
            "verify": {"reload_epoch": now - 3000, "result": "PASS"}}}},
    }
    for name, extra in cases.items():
        setstate({"gold": dict(base, **extra)})
        posted.clear()
        code, out = run(h.cmd_reload, rns("Map", md5=MMD5, all_server=True, apply=True))
        check(f"S4 Map 全服:{name} → exit 4,未提交", code == h.GATE_EXIT and not posted, f"{code} {out[-300:]}")
        if name == "观察不足":
            check("S4 Map 观察不足:提示还需等待秒数,且点明从 Map 试水时刻单独起算",
                  "还需等待 480 秒" in out and "Map 试水时刻单独起算" in out, out[-400:])
    ok_state = {"svc": {"MapService": {
        "canary_reload": {"epoch": now - 3000, "server": "2960", "md5": MMD5},
        "verify": {"reload_epoch": now - 3000, "result": "PASS"}}}}
    setstate({"gold": dict(base, **ok_state)})
    posted.clear()
    code, out = run(h.cmd_reload, rns("Map", md5=MMD5, all_server=True, apply=True))
    check("S4 试水 PASS + 观察够 + md5 一致 → Map 全服放行(allServer)",
          code is None and posted and posted[0].get("allServer") is True, f"{code} {out[-300:]}")

    print("\n=== S5) release 按 type 分 key ===")
    h._enforce_build_freeze = lambda args: None
    h.query_apps = lambda env: [{"server_id": "61", "host": "gs005", "type": "CenterService", "status": "Run", "name": "n"}]
    latest = {"hid": 398932, "status": "success", "target": "master", "commit": "9714f0198147",
              "created": now - 4000, "finished": now - 3900}
    h._build_history = lambda limit=100: [latest]
    sub = []

    def _ka(env, path, body):
        if path.endswith("/execute"):
            sub.append(body)
            return {"info": {"nameStatus": [{"status": True, "workflowExecuteHistoryId": 398999}]}}
        return {"info": {"list": [{"status": "success", "tasks": [{"executeResult": "ok"}]}]}}

    h.ka_post = _ka
    setstate({"gold": {"plan": PLAN, "release": PLAY_REL}})
    cr = argparse.Namespace(env="gold", type="CenterService", servers="61", image_tag="master", apply=True,
                            no_wait=False, timeout=60, force=False, force_reason=None)
    code, out = run(h.cmd_release, cr)
    g = getstate()["gold"]
    check("S5 release --type CenterService 写 svc.CenterService.release,Play 的 release 原样",
          code is None and sub and g["release"] == PLAY_REL and g["svc"]["CenterService"]["release"]["status"] == "success"
          and g["svc"]["CenterService"]["release"]["type"] == "CenterService", f"{code} {g} {out[-300:]}")
    rs = h._check_release_ready("gold", need_all=True)
    check("S5 Center release 之后 Play 全服门禁不被它搅乱(不再报 type 不一致)",
          not any("不一致" in r for r in rs), str(rs))

    print("\n=== S6) verify-svc Map 全服覆盖率 ===")
    MAPS = [str(2001 + i * 10) for i in range(5)] + ["9999"] + list(h.KVK_SERVER_IDS)
    h.query_apps = lambda env: [{"server_id": s, "host": "h", "type": "MapService", "status": "Run", "name": "n"}
                                for s in MAPS]
    setstate({"gold": {"plan": PLAN, "svc": {"MapService": {"allserver": {"ts": now - 600, "md5": MMD5, "gm_id": 5963}}}}})

    def loki(finished, single=()):
        """single:聚合查询漏掉、只有按 serverid 单服查才返回的服(Loki 聚合静默少返回)。"""
        def _q(env, q, start, end, limit=500):
            one = re.search(r'serverid="(\w+)"', q)
            if "Reload Finished" in q and one:
                return [(now * 10**9, {"serverid": s}, "** Reload Finished, usedTime: 800ms")
                        for s in list(finished) + list(single) if s == one.group(1)]
            if "Reload Finished" in q:
                return [(now * 10**9, {"serverid": s}, "** Reload Finished, usedTime: 800ms") for s in finished]
            if "Reload Start" in q:
                return [(now * 10**9, {"serverid": s}, f"** Reload Start scriptMd5={MMD5} reloadTest=False") for s in finished]
            return []
        return _q

    vns = argparse.Namespace(env="gold", service="Map", server=None, all_server=True, md5=None, reload_epoch=0, since=900)
    h.loki_query = loki([s for s in MAPS if s not in ("9999",) and s not in h.KVK_SERVER_IDS])
    code, out = run(h.cmd_verify_svc, vns)
    check("S6 Map 全服:只缺审核服 9999 与 KVK(不在 Map 期望集)→ PASS", code is None and "result: PASS" in out, out[-400:])
    h.loki_query = loki(MAPS[:3])
    code, out = run(h.cmd_verify_svc, vns)
    check("S6 少 2 个服 → FAIL exit 2 并点名缺服", code == 2 and "缺 2 服" in out and MAPS[3] in out, out[-400:])
    check("S6 verify-svc 结果落 svc.MapService.verify,不写 Play 的 verify",
          getstate()["gold"]["svc"]["MapService"]["verify"]["result"] == "FAIL" and "verify" not in getstate()["gold"], "")
    h.loki_query = loki(MAPS[:3], single=MAPS[3:5])
    code, out = run(h.cmd_verify_svc, vns)
    check("S6 聚合查询漏 2 服、单服复核都有 Reload Finished → PASS(2026-10-28 gold 1461/2221)",
          code is None and "result: PASS" in out and "Reload Finished 5" in out, out[-400:])
    setstate({"gold": {"plan": PLAN, "svc": {"KvkMapService": {"allserver": {"ts": now - 600, "md5": MMD5}}}}})
    kns = argparse.Namespace(env="gold", service="Kvk", server=None, all_server=False, md5=None, reload_epoch=0, since=900)
    h.loki_query = loki(list(h.KVK_SERVER_IDS))
    code, out = run(h.cmd_verify_svc, kns)
    check("S6 Kvk 901~905 全部 Finished → PASS", code is None and "期望 5 服" in out and "result: PASS" in out, out[-400:])
    h.loki_query = loki(list(h.KVK_SERVER_IDS)[:3])
    code, out = run(h.cmd_verify_svc, kns)
    check("S6 Kvk 少 2 个 → FAIL", code == 2 and "缺 2 服" in out, out[-400:])

    print("\n=== S7) verify-svc Center 单服 ===")
    setstate({"gold": {"plan": PLAN, "svc": {"CenterService": {"allserver": {"ts": now - 600, "md5": CMD5}}}}})
    cns = argparse.Namespace(env="gold", service="Center", server=None, all_server=False, md5=None, reload_epoch=0, since=900)
    ep = now - 600

    def center_loki(md5):
        def _q(env, q, start, end, limit=500):
            if "level=~" in q or "not match" in q:  # 失败签名 / error 对比查询:干净
                return []
            return [
                (ep * 10**9, {"serverid": "61"}, f"** Reload Start scriptMd5={md5} reloadTest=False"),
                ((ep + 1) * 10**9, {"serverid": "61"}, "** ValidateHotfixAssembly finished"),
                ((ep + 2) * 10**9, {"serverid": "61"}, "** ReloadTable finished, 18 tables reloaded"),
                ((ep + 2) * 10**9, {"serverid": "61"}, "ReloadAllLoadedCfgByFilenames: ActvOnline.bytes,Reward.bytes"),
                ((ep + 3) * 10**9, {"serverid": "61"}, "** TryLoadHotfixAssembly: load success"),
                ((ep + 4) * 10**9, {"serverid": "61"}, "** Reload Finished, usedTime: 900ms"),
                ((ep + 8) * 10**9, {"serverid": "61"}, "reload[3] success"),
            ]
        return _q

    h.loki_query = center_loki(CMD5)
    code, out = run(h.cmd_verify_svc, cns)
    check("S7 Center 61 reload 序列完整 → PASS,并列出载入的表", code is None and "result: PASS" in out and "ActvOnline.bytes" in out, out[-500:])
    h.loki_query = center_loki("ff" * 16)
    code, out = run(h.cmd_verify_svc, cns)
    check("S7 Loki 里的 md5 与 state 不符 → FAIL(找不到 Reload Start)", code == 2 and "未找到" in out, out[-400:])

    print("\n=== S8) 新 plan 清掉 svc.*,保留 cprev_exclude ===")
    setstate({"gold": {"plan": PLAN, "release": PLAY_REL, "cprev_exclude": {"ts": now, "servers": ["2300"]},
                       "svc": {"CenterService": {"release": CENTER_REL}}}})
    pns = argparse.Namespace(env="gold", base=None, head="bbb", repo=None, tables="", hotfix_changed=True,
                             degraded_ack="", type="PlayService", note="新一轮", amend_tables=None, amend_reason=None)
    code, out = run(h.cmd_plan, pns)
    g = getstate()["gold"]
    check("S8 新一轮 plan:svc 随 <env> 清空(旧 Center release 不能放行新一轮),cprev_exclude 保留",
          code is None and "svc" not in g and g.get("cprev_exclude"), f"{code} {sorted(g)} {out[-200:]}")

    print("\n=== S9) 参数校验 ===")
    setstate({"gold": {"plan": PLAN}})
    code, _ = run(h.cmd_reload, rns("Center", md5="deadbeef"))
    check("S9 md5 非 32 位 hex → 拒绝", code not in (None, 0))
    code, _ = run(h.cmd_reload, rns("Map", md5=MMD5))
    check("S9 Map 既无 --servers 也无 --all-server → 拒绝", code not in (None, 0))
    code, _ = run(h.cmd_reload, rns("Map", md5=MMD5, servers="2960", all_server=True))
    check("S9 Map --servers 与 --all-server 同给 → 拒绝", code not in (None, 0))
    code, _ = run(h.cmd_reload, rns("Center", servers="2960"))
    check("S9 Center 指定非 61 的 --servers → 拒绝", code not in (None, 0))

    print("\n=== S10) state 命令的 [svc] 摘要 ===")
    setstate({"gold": {"plan": PLAN, "release": PLAY_REL,
                       "svc": {"CenterService": {"release": CENTER_REL,
                                                 "allserver": {"ts": now - 600, "md5": CMD5, "gm_id": 5960},
                                                 "verify": {"ts": now - 300, "result": "PASS"}},
                               "MapService": {"canary_reload": {"epoch": now - 900, "server": "2960", "md5": MMD5}}}}})
    code, out = run(h.cmd_state, argparse.Namespace(env="gold"))
    check("S10 Center 行含 release / reload / verify-svc PASS",
          code is None and "[svc] CenterService:" in out and "release success" in out and "gm=5960" in out
          and "verify-svc PASS" in out, out[-500:])
    check("S10 Map 行含试水服 2960,且标 verify-svc 未验", "[svc] MapService: 试水 2960" in out and "verify-svc ✗ 未验" in out, out[-500:])
    setstate({"gold": {"plan": PLAN, "release": PLAY_REL}})
    code, out = run(h.cmd_state, argparse.Namespace(env="gold"))
    check("S10 没有 svc 记录 → 不打 [svc] 行", code is None and "[svc]" not in out, out[-300:])

    print("\n=== S11) Kvk 派发轮询 / verify-svc 误传 Loki serverid 的提示 ===")
    sel = []

    def _loki_sel(env, q, start, end, limit=500):
        sel.append(q)
        return [(now * 10**9, {"serverid": "901"}, f"** Reload Start scriptMd5={MMD5} reloadTest=False")]

    def _igame_pending(url, **k):
        if "gm-operate/add" in url:
            return {"success": True, "data": {"id": 5964}}
        return {"data": {"contents": [{"status": None, "executeTime": None}]}}

    setstate({"gold": {"plan": PLAN, "release": PLAY_REL}})
    h.curl_json, h.loki_query = _igame_pending, _loki_sel
    code, out = run(h.cmd_reload, rns("Kvk", md5=MMD5, apply=True))
    check("S11 Kvk 轮询按 serverid=~901|902|903|904|905 + module=MapService 过滤(不把 Map 全服记录算进去)",
          code is None and sel and 'serverid=~"901|902|903|904|905"' in sel[0] and 'module="MapService"' in sel[0],
          f"{code} {sel[:1]} {out[-200:]}")
    h.curl_json = _igame
    setstate({"gold": {"plan": PLAN, "svc": {"MapService": {"canary_reload": {"epoch": now - 600, "server": "2960",
                                                                             "md5": MMD5}}}}})
    h.loki_query = lambda *a, **k: []
    mv = argparse.Namespace(env="gold", service="Map", server="2961", all_server=False, md5=None, reload_epoch=0, since=900)
    code, out = run(h.cmd_verify_svc, mv)
    check("S11 --server 误填 Loki serverid 2961 → 提示要填 Play 服号并指出会查 2962",
          code == 2 and "要填 Play 服号" in out and "2962" in out, out[-400:])
    print("\n=== S12) verify-svc 失败签名只认真实失败行(2026-10-28 gold Map 2911 回放)===")

    def fake_loki(pool):
        """按查询串真过滤日志池 [(秒, labels, line)]:选择器 k="v" / k=~"v",管道 |= "s" / |~ "re" / |~ `re`。
        S7 那类按关键字分派的 stub 测不出查询本身写错。"""
        def _q(env, q, start, end, limit=500):
            sel, _, pipe = q.partition("}")
            conds = re.findall(r'(\w+)(=~|=)"([^"]*)"', sel)
            stages = re.findall(r'\|([=~]) (?:"((?:[^"\\]|\\.)*)"|`([^`]*)`)', pipe)
            out = []
            for t, labels, line in pool:
                if not start <= t <= end:
                    continue
                if any(k not in ("env", "type") and not (
                        labels.get(k) is not None
                        and (re.fullmatch(v, labels[k]) if op == "=~" else labels[k] == v))
                       for k, op, v in conds):
                    continue
                ok = True
                for op, dq, bq in stages:
                    pat = bq or dq.replace("\\\\", "\\")
                    ok &= (pat in line) if op == "=" else bool(re.search(pat, line))
                if ok:
                    out.append((t * 10**9, labels, line))
            return out[:limit]
        return _q

    GMD5, ep = "6b7cbf5c50539d2273a38654364858f0", now - 600
    M = lambda sid: {"module": "MapService", "serverid": sid}
    ok_2911 = [
        (ep, M("2911"), f"** Reload Start scriptMd5={GMD5} reloadTest=False"),
        (ep, M("2911"), "** CopyFiles finished, usedTime: 30ms"),
        (ep + 1, M("2911"), "** ValidateHotfixAssembly finished, usedTime: 14ms"),
        (ep + 1, M("2911"), "ReloadAllLoadedCfgByFilenames: DebtRecycle.bytes"),
        (ep + 1, M("2911"), "** ReloadTable finished, 1 tables reloaded"),
        (ep + 1, M("2911"), "** TryLoadHotfixAssembly: load success"),
        (ep + 1, M("2911"), "** Reload Finished, usedTime: 818ms"),
        (ep + 20, M("2911"), "reload[2] success"),
    ]
    noise = [(ep + 30, M(s), "GetTroopSkillCfgIDs skill scene not match, skillCfgID:1050101")
             for s in ("2871", "1911", "2771")]
    other_fail = [(ep + 40, M("2871"), "reload[1] FAILED")]  # 未参与本次单服 reload 的他服,不能记到 2911 头上
    setstate({"gold": {"plan": PLAN, "svc": {"MapService": {"canary_reload": {"epoch": ep, "server": "2910",
                                                                             "md5": GMD5}}}}})
    mv = argparse.Namespace(env="gold", service="Map", server="2910", all_server=False, md5=None, reload_epoch=0, since=900)
    h.loki_query = fake_loki(ok_2911 + noise + other_fail)
    code, out = run(h.cmd_verify_svc, mv)
    check("S12 Map 2910→2911 成功序列 + 他服 skill scene not match / reload FAILED → PASS",
          code is None and "result: PASS" in out and "失败签名" not in out and "DebtRecycle.bytes" in out, out[-600:])
    h.loki_query = fake_loki(ok_2911[:2] + [(ep + 1, M("2911"), f"ValidateHotfixAssembly: script md5 not match {GMD5} {'ab' * 16}")]
                             + noise)
    code, out = run(h.cmd_verify_svc, mv)
    check("S12 2911 出现 script md5 not match → FAIL,失败签名点名 2911",
          code == 2 and "失败签名 [2911]" in out and "result: FAIL" in out, out[-600:])

    MAPS = [str(2001 + i * 10) for i in range(5)] + ["9999"] + list(h.KVK_SERVER_IDS)
    h.query_apps = lambda env: [{"server_id": s, "host": "h", "type": "MapService", "status": "Run", "name": "n"}
                                for s in MAPS]
    exp = MAPS[:5]
    seq_all = [r for s in exp for r in (
        (ep, M(s), f"** Reload Start scriptMd5={GMD5} reloadTest=False"),
        (ep + 1, M(s), "** ValidateHotfixAssembly finished, usedTime: 12ms"),
        (ep + 1, M(s), "** Reload Finished, usedTime: 700ms"))]
    setstate({"gold": {"plan": PLAN, "svc": {"MapService": {"allserver": {"ts": ep, "md5": GMD5}}}}})
    vns = argparse.Namespace(env="gold", service="Map", server=None, all_server=True, md5=None, reload_epoch=0, since=900)
    h.loki_query = fake_loki(seq_all + [(ep + 30, M("2001"), "GetTroopSkillCfgIDs skill scene not match, skillCfgID:1")]
                             + [(ep + 40, M("901"), "reload[4] FAILED")])
    code, out = run(h.cmd_verify_svc, vns)
    check("S12 Map 全服:成功行 / skill scene not match 不算失败,期望集外的 KVK 901 FAILED 不计入 → PASS",
          code is None and "result: PASS" in out and "失败签名" not in out, out[-600:])
    h.loki_query = fake_loki(seq_all + [(ep + 40, M("2011"), "reload[3] FAILED")])
    code, out = run(h.cmd_verify_svc, vns)
    check("S12 Map 全服:期望集内 2011 reload[3] FAILED → FAIL", code == 2 and "失败签名 [2011]" in out, out[-600:])

    # Kvk 紧跟 Map 全服(gold 02:31:13 → 02:31:42):报错对比只看 901~905,Map 服 reload 后的 warn 不算 Kvk 的
    kvk_seq = [r for s in h.KVK_SERVER_IDS for r in (
        (ep, M(s), f"** Reload Start scriptMd5={GMD5} reloadTest=False"),
        (ep + 1, M(s), "** Reload Finished, usedTime: 700ms"))]
    # 用业务 warn:maybe too busy 已进 HOTFIX_NOISE,用它测不出报错对比的范围
    warn = lambda sid, n, line="GetTroopSkillCfgIDs skill scene not match, skillCfgID:1": [
        (ep + 10 + i, dict(M(sid), level="warn"), line) for i in range(n)]
    setstate({"gold": {"plan": PLAN, "svc": {"KvkMapService": {"allserver": {"ts": ep, "md5": GMD5}}}}})
    kns = argparse.Namespace(env="gold", service="Kvk", server=None, all_server=False, md5=None, reload_epoch=0, since=900)
    h.loki_query = fake_loki(kvk_seq + warn("2001", 56))
    code, out = run(h.cmd_verify_svc, kns)
    check("S12 Kvk:Map 服 2001 的 56 条 warn 不进 Kvk 报错对比 → PASS", code is None and "result: PASS" in out, out[-600:])
    h.loki_query = fake_loki(kvk_seq + warn("901", 6))
    code, out = run(h.cmd_verify_svc, kns)
    check("S12 Kvk:901 自己新增 6 条 warn → 仍按报错对比 FAIL", code == 2 and "报错对比" in out, out[-600:])

    print("\n=== S13) reload 的 tick 尖峰 warn 是 HOTFIX_NOISE(用户 2026-10-28 裁定;gold Map 全服 56 服各 1 条) ===")
    MAPS56 = [str(1001 + i * 10) for i in range(56)]
    h.query_apps = lambda env: [{"server_id": s, "host": "h", "type": "MapService", "status": "Run", "name": "n"}
                                for s in MAPS56]
    seq56 = [r for s in MAPS56 for r in (
        (ep, M(s), f"** Reload Start scriptMd5={GMD5} reloadTest=False"),
        (ep + 1, M(s), "** Reload Finished, usedTime: 700ms"))]
    busy = [r for s in MAPS56 for r in warn(s, 1, "Thread[1:] maybe too busy, cur tick usedTime: 208 ms")]
    setstate({"gold": {"plan": PLAN, "svc": {"MapService": {"allserver": {"ts": ep, "md5": GMD5}}}}})
    h.loki_query = fake_loki(seq56 + busy)
    code, out = run(h.cmd_verify_svc, vns)
    check("S13 Map 全服 56 服各 1 条 maybe too busy(基线 0)→ PASS,不进报错对比",
          code is None and "result: PASS" in out and "maybe too busy" not in out, out[-600:])
    h.loki_query = fake_loki(seq56 + [r for s in MAPS56 for r in warn(s, 1)])
    code, out = run(h.cmd_verify_svc, vns)
    check("S13 对照:同分布的业务 warn → 仍按报错对比 FAIL", code == 2 and "报错对比" in out, out[-600:])
finally:
    time.sleep = _SAVED_SLEEP
    for k, v in _SAVED.items():
        setattr(h, k, v)
    TMP.unlink(missing_ok=True)

print("\n==== 总结:%s ====" % ("全部通过" if allok else "有用例未通过"))
sys.exit(0 if allok else 1)
