#!/usr/bin/env python3
"""x3-svr-deploy 的部署后自动监控与收尾:记线上版本 → 恢复构建 → 完成通知 → 检查点监控 → 结论通知。

收尾验活(Server Start Success)只证明进程起来了。这里在放服后第 5/15/30 分钟各看一次:
  - error 对比停服前 30 分钟基线:新增签名或激增 ≥3 倍才算问题(线上常驻报错不算);warn 只打印不判定
  - 放服后登录:停服前有人登录、按比例应有登录却一个都没有的服 = 起了但玩家进不来
判读口径沿用 x3-svr-hotfix observe-gate(签名归一化、触顶对半拆窗口),差别是这里只报不拦:部署已完成,
没有下一步可拦,发现问题由人决定修复路径(热更修复 / 再发版)。

子命令:observe(手动重跑 / 会话断了补跑,范围取最近一次部署记录)。
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

import build_gate as B
import notice as N
import record as REC
import rounds as R
import verify as V

DEFAULT_CHECKPOINTS = "5,15,30"
BASELINE_SECONDS = 1800
NEW_ERR_MIN = 5  # 基线没有的 error 签名:≥5 条,或 ≥2 个 service 都出现,才算问题(单条偶发不报)
SURGE_X = 3
LOGIN_BASELINE_SECONDS = 3600
LOGIN_EXPECT_MIN = 5  # 按停服前 1 小时去重玩家数折算,本检查点应有 ≥5 个玩家却是 0 才算没人进得来
LOGIN_CHECK_FROM_MIN = 15  # 太早查登录:低活服 5 分钟内本来就可能没人上线
LOKI_LIMIT = 1000
BISECT_MIN_SECONDS = 30
# KVK 跑的是 Map 进程,Loki module 仍是 MapService(同 x3-svr-hotfix SVC_LOKI_MODULE)
LOKI_MODULE = {"KvkMapService": "MapService"}


def signature(line):
    """去掉玩家标识、GUID、数字后的签名,同类报错并成一类(同 hotfix 收尾核查 ②)。"""
    s = re.sub(r"ID\[\d+\]-Name\[[^\]]*\]-UID\[\d+\]", "<PLAYER>", line)
    s = re.sub(r"[0-9a-fA-F]{8}-[0-9a-fA-F-]{20,}", "", s)
    s = re.sub(r"\d+", "N", s)
    return re.sub(r"\s+", " ", s).strip()[:200]


def _bisect(env, q, start, end):
    """触顶即对半拆窗口(Loki 静默截断,hotfix 隐患 #40)。返回 (rows, 拆到最小窗口仍触顶)。"""
    rows = V.loki_query(env, q, start, end, limit=LOKI_LIMIT)
    if len(rows) < LOKI_LIMIT:
        return rows, False
    if end - start <= BISECT_MIN_SECONDS:
        return rows, True
    mid = (start + end) // 2
    a, ta = _bisect(env, q, start, mid)
    b, tb = _bisect(env, q, mid, end)
    return a + b, ta or tb


def collect(env, recs, start, end):
    """窗口内本次部署 service 的 error/warn,按签名聚类。返回 ({sig: {cnt, err, svcs, sample}}, 总条数, 是否截断)。"""
    by_module = {}
    for r in recs:
        m = LOKI_MODULE.get(r.get("typeName"), r.get("typeName"))
        by_module.setdefault(m, set()).add(str(r.get("id")))
    clusters, total, trunc = {}, 0, False
    for m, ids in by_module.items():
        q = '{env="%s", type="app/v1", module="%s", serverid=~"%s", level=~"error|warn|warning"}' % (
            V.LOKI[env]["env_label"], m, "|".join(sorted(ids)))
        rows, t = _bisect(env, q, int(start), int(end))
        total, trunc = total + len(rows), trunc or t
        for _, stream, line in rows:
            sig = signature(line)
            if not sig:
                continue
            c = clusters.setdefault(sig, {"cnt": 0, "err": False, "svcs": set(), "sample": line})
            c["cnt"] += 1
            c["err"] = c["err"] or stream.get("level") == "error"
            c["svcs"].add(str(stream.get("serverid")))
    return clusters, total, trunc


def diagnose(base, obs, base_s, obs_s):
    """只判 error 级:基线没有且(≥NEW_ERR_MIN 条或 ≥2 个 service),或相对基线速率 ≥SURGE_X 倍且 ≥NEW_ERR_MIN 条。"""
    out = []
    for sig, c in obs.items():
        if not c["err"]:
            continue
        b = base.get(sig)
        if not b:
            if c["cnt"] >= NEW_ERR_MIN or len(c["svcs"]) >= 2:
                out.append({"kind": "new", "cnt": c["cnt"], "nsvc": len(c["svcs"]), "sample": c["sample"][:300]})
        elif c["cnt"] >= NEW_ERR_MIN and c["cnt"] / obs_s >= SURGE_X * b["cnt"] / base_s:
            out.append({"kind": "surge", "cnt": c["cnt"], "nsvc": len(c["svcs"]), "sample": c["sample"][:300],
                        "base": b["cnt"]})
    return sorted(out, key=lambda p: -p["cnt"])


# BI user_login 每行按 | 分段,第 5 段是 role id(4 号下标)。2026-11-12 拿 prod 原文两行核过:
#   1090|2026-11-12 07:53:58.305000|2010|7707190127388786691|1813026|...
#   1090|2026-11-12 07:54:39.593000|2010|7707190303482445826|1810545|...
# 与任务卡里 15:53 1813026 / 15:54 1810545 对得上;同窗口按次数 6 次、按 role 去重 3 个玩家也对得上。
# 段位错位(线上打点顺序变了)会让不同玩家并成同一个 → 去重数偏小甚至恒空,所以 login_counts 里有兜底。
LOGIN_PAT = "<_>|<_>|<sid>|<_>|<role>|<_>"
LOGIN_PAT_COUNT = "<_>|<_>|<sid>|<_>"


def _login_vec(env, ids, end, window, dedup=True):
    """查 Loki 的登录指标,返回 {sid: 值}。dedup=True 数去重玩家,False 只数登录次数。
    只查这几服(sid=~):role 展开后系列数 ≈ 玩家数,不过滤会把全服玩家都算进这个查询。"""
    lk = V.LOKI[env]
    label, win = lk["env_label"], int(window)
    pat = LOGIN_PAT if dedup else LOGIN_PAT_COUNT
    sel = f'| pattern "{pat}" | sid=~"{"|".join(sorted(ids))}"'
    inner = f'count_over_time({{env="{label}", type="bi/v1", tbName="user_login"}} {sel} [{win}s])'
    q = f'count by (sid) (sum by (sid, role) ({inner}))' if dedup else f'sum by (sid) ({inner})'
    r = subprocess.run(["curl", "-s", "--max-time", "120", "-G", f"{lk['addr']}/loki/api/v1/query",
                        "-H", f"X-Scope-OrgID: {lk['org']}", "--data-urlencode", "query=" + q,
                        "--data-urlencode", f"time={int(end)}000000000"], check=False, capture_output=True)
    try:
        d = json.loads(r.stdout.decode("utf-8", errors="replace"))
    except ValueError:
        raise RuntimeError("loki 登录查询返回非 JSON: %r" % r.stdout[:200])
    if d.get("status") != "success":
        raise RuntimeError("loki 登录查询失败: %s" % json.dumps(d)[:200])
    return {item.get("metric", {}).get("sid", ""): int(float(item.get("value", [0, "0"])[1]))
            for item in d.get("data", {}).get("result", [])
            if item.get("metric", {}).get("sid", "") in ids}


def login_counts(env, recs, end, window):
    """各 Play 服在 [end-window, end] 的登录**玩家数**(BI user_login,同 hotfix query_login_activity)。
    按去重玩家不按登录次数:同一玩家断线重连会打多条 user_login,按次数把到达率算高
    (2026-11-12 服 2010:停服前 1 小时 6 次登录只有 3 个玩家)。先 sum by(sid, role) 把 fileTime 分片并回
    同一个玩家,再 count by(sid) 数玩家;只用 count_over_time 只能数条数。role 是每行第 5 个字段。"""
    ids = {str(r.get("id")) for r in recs if r.get("typeName") == "PlayService"}
    if not ids:
        return {}
    out, why = None, ""
    try:
        out = _login_vec(env, ids, end, window)
    except RuntimeError as e:
        if "maximum number of series" not in str(e):
            raise
        # 展开 role 后系列数 = 玩家数,大窗口 / 多服会触 Loki 单查询 500 系列上限
        why = "去重查询触 Loki 500 系列上限"
    if out:
        return out
    # 去重查询没结果:可能真没人登录,也可能是 role 段位和线上行对不上(那样 base / after 都恒空,
    # 登录检查会被无声关掉 = 漏报)。旧口径有数就说明是后者 → 退回数登录次数,并让人看见。
    cnt = _login_vec(env, ids, end, window, dedup=False)
    if cnt:
        reason = why or "去重查询无结果(BI user_login 行格式变了?role 不在第 5 段)"
        print(f"  ⚠ {reason}:按次数有 {len(cnt)} 个服有登录,登录检查退回数登录次数(次数 ≥ 玩家数,base 会高估 → 可能误报低活服)", flush=True)
    return cnt


def silent_servers(base_logins, after_logins, cp_min):
    """停服前 1 小时有登录玩家、折算到放服后窗口应有 ≥LOGIN_EXPECT_MIN 个,放服后却是 0 的服。
    cp_min 是窗口分钟数,或 {sid: 分钟}(各 service 从自己的放服时刻算)。"""
    def minutes(sid):
        return cp_min.get(sid, 0) if isinstance(cp_min, dict) else cp_min
    return sorted(sid for sid, n in base_logins.items()
                  if n * minutes(sid) / 60 >= LOGIN_EXPECT_MIN and not after_logins.get(sid))


def logins_since_serve(env, recs, end, serve_ts):
    """各 Play 服从自己所在批次的放服时刻(rec["serve_ts"],没有则取 serve_ts)到 end 的登录数,以及各自窗口分钟数。
    多张单的轮次里早放服的服若按最后一张单的放服时刻算,低活服会在短窗口低谷里被误判没人登录
    (2026-10-29 用当天 gold 部署补跑:2030 15:31 放服,按 17:23 起算 30 分钟 0 登录,实际全天每小时 4~21 次)。"""
    groups = {}
    for r in recs:
        if r.get("typeName") == "PlayService":
            groups.setdefault(int(min(r.get("serve_ts") or serve_ts, end)), []).append(r)
    after, minutes = {}, {}
    for start, grp in groups.items():
        window = max(end - start, 60)
        after.update(login_counts(env, grp, end, window))
        minutes.update({str(r.get("id")): window / 60 for r in grp})
    return after, minutes


def recs_with_serve(o):
    """维护单 → service 列表,每条带上所在批次的放服 / 停服时刻(秒):登录检查按各自批次算窗口。"""
    out = []
    stop = R.order_stop_ms(o)
    for b in (o or {}).get("batches") or []:
        for r in R.recs_from_order({"batches": [b]}):
            if b.get("servingTime"):
                r["serve_ts"] = b["servingTime"] / 1000
            st = b.get("stopTime") or stop
            if st:
                r["stop_ts"] = st / 1000
            out.append(r)
    return out


def logins_before_stop(env, recs, stop_ts, window):
    """各 Play 服从自己所在批次的停服时刻(rec["stop_ts"],没有则取 stop_ts)往前 window 秒的登录玩家数。
    与 logins_since_serve 对称。整轮里最早停服(先停的 KVK / center 单)比全量单早一个多小时,按它算窗口
    会把全量单服停服前的旧登录圈进基线(2026-11-12 gold:2010 停在 14:28,按 13:55 往前 1 小时算进
    13:07~13:43 的 6 次登录,放服后 78 分钟 0 真人登录被判「放服后无人登录」,实际是低活服正常空档)。"""
    groups = {}
    for r in recs:
        if r.get("typeName") == "PlayService":
            groups.setdefault(int(r.get("stop_ts") or stop_ts), []).append(r)
    out = {}
    for end, grp in groups.items():
        out.update(login_counts(env, grp, end, window))
    return out


def _hms(ts):
    return time.strftime("%H:%M:%S", time.localtime(ts))


def watch(env, recs, stop_ts, serve_ts, checkpoints, sleep=time.sleep, now=time.time, on_first_check=None):
    """检查点监控。返回并落 state[env].observe:result = PASS / CHECK(有问题)/ UNKNOWN(查不了)。
    CHECK 后继续跑完剩下的检查点(2026-11-05 gold 第 5 分钟报 CHECK 就退出,15 / 30 分钟没跑,看不出是启动期噪声还是持续报错):
    checkpoint = 第一个命中的检查点,hits = 各命中检查点,problems = 最后一个命中检查点的问题(窗口从放服起累计,最全)。
    on_first_check(res):首次命中时回调(收尾时先发一条钉钉,不等到最后一个检查点)。"""
    res = {"ts": int(now()), "stop_ts": int(stop_ts), "serve_ts": int(serve_ts), "checkpoints": checkpoints,
           "services": len(recs), "result": "PASS", "checkpoint": None, "problems": [], "hits": []}
    print("\n=== 部署后监控:%d 个 service,放服 %s 起第 %s 分钟检查;基线 = 停服前 %d 分钟 ===" % (
        len(recs), _hms(serve_ts), "/".join(str(c) for c in checkpoints), BASELINE_SECONDS // 60), flush=True)
    try:
        base, base_n, _ = collect(env, recs, stop_ts - BASELINE_SECONDS, stop_ts)
        base_login = logins_before_stop(env, recs, stop_ts, LOGIN_BASELINE_SECONDS)
        print("  基线:%d 条 %d 类;停服前 1 小时有登录的服 %d 个" % (base_n, len(base), len(base_login)), flush=True)
        for cp in checkpoints:
            res["failed_at"] = cp  # 查询抛错时用:第几分钟起查不了;跑完这一轮再清掉
            end = serve_ts + cp * 60
            wait = end - now()
            if wait > 0:
                print("  [%d 分钟] 等 %ds..." % (cp, wait), flush=True)
                sleep(wait)
            # 报错从最早放服的 service 起看:轮次里全量单比最后一张单早放服一两个小时,只看最后放服之后会漏掉那段
            first = min([r["serve_ts"] for r in recs if r.get("serve_ts")] + [serve_ts])
            obs, n, trunc = collect(env, recs, first, end)
            probs = diagnose(base, obs, BASELINE_SECONDS, max(end - first, 60))
            if trunc:
                probs.append({"kind": "truncated", "cnt": n, "nsvc": 0, "sample": ""})
            if cp >= LOGIN_CHECK_FROM_MIN or cp == checkpoints[-1]:
                after, minutes = logins_since_serve(env, recs, end, serve_ts)
                probs += [{"kind": "silent", "sid": s, "base": base_login[s], "cnt": 0, "nsvc": 1, "sample": ""}
                          for s in silent_servers(base_login, after, minutes)]
            warn_new = sum(1 for s, c in obs.items() if not c["err"] and s not in base)
            print("  [%d 分钟] 观察 %d 条 %d 类(新增 warn %d 类,不判定)%s" % (
                cp, n, len(obs), warn_new, "" if probs else " → 通过"), flush=True)
            if probs:
                first_hit = not res["hits"]
                res["hits"].append(cp)
                res.update(result="CHECK", checkpoint=res["hits"][0], problems=probs)
                for p in probs[:10]:
                    print("    ✗ " + N._problem_line(p))
                if first_hit and on_first_check and cp != checkpoints[-1]:
                    on_first_check(dict(res, partial=True, hits=list(res["hits"])))
        res.pop("failed_at", None)
    except RuntimeError as e:
        # 已有检查点判了 CHECK 时结论仍是 CHECK(只是后面查不了):否则群里先收「发现异常」再收「查询失败」,登记也写成查询失败
        res.update(result="CHECK" if res["hits"] else "UNKNOWN", error=str(e)[:300])
        print("  ⚠ %s监控查询失败%s:%s" % ("第 %s 分钟起" % res["failed_at"] if res.get("failed_at") else "取基线时", "" if res["hits"] else ",结论未知(不是通过)", e))
    D.state_put(env, "observe", res)
    if res["result"] == "CHECK":
        print("\nresult: CHECK —— 部署后出现异常。部署已完成,工具不做任何处置:"
              "把上面的命中项交给人判断(与本次改动相关 → 热更修复或再发版;既有问题 → 记录)")
    elif res["result"] == "PASS":
        print("\nresult: PASS —— 各检查点无新增 / 激增 error,放服后各服都有登录")
    return res


def _checkpoints(opts):
    raw = str(getattr(opts, "observe", None) or DEFAULT_CHECKPOINTS).strip()
    return [] if raw == "0" else sorted(int(x) for x in raw.split(",") if x.strip())


def _round_of(env, mid):
    return next((x for x in reversed(R._rounds(env))
                 if any(str((p or {}).get("maintain_id")) == str(mid) for p in (x.get("phases") or {}).values())), None)


def _scope(env, mid, recs, since):
    """本次部署的范围。属于某个轮次时并上各阶段(全量部署 = 六步),返回 (recs, 首次停服秒, 维护单 id 列表, 是否轮次)。"""
    rd = _round_of(env, mid)
    if not rd:
        return recs, since, [mid], False
    all_recs, stops, mids = [], [], []
    for k in R.PHASE_KEYS:
        p = (rd.get("phases") or {}).get(k)
        if not p:
            continue
        o = R._order_detail(env, p["maintain_id"])
        all_recs += recs_with_serve(o)
        stops.append((R.order_stop_ms(o) or since * 1000) / 1000)
        mids.append(p["maintain_id"])
    return all_recs or recs, min(stops) if stops else since, mids, rd.get("status") == R.ROUND_DONE


def finish(d, env, mid, recs, since, opts):
    """部署完成(单张 run 收尾 / 轮次 done)时调用,替代原来的 B.auto_release。"""
    if R.legacy(_round_of(env, mid)):
        B.auto_release(env)  # 升级前开的轮次沿用原收尾
        print("  ℹ 本轮是升级前开的:不记线上版本、不发通知、不做部署后监控(新开的轮次才有)")
        return None
    build = B.frozen_for(env).get("build") or {}  # 恢复构建会清掉冻结记录,先取确认的构建
    B.auto_release(env)
    hook = getattr(opts, "after_verified", None)
    if hook:
        hook()  # auto:flow 验活通过即恢复导量,不等 30 分钟监控
    scope, stop_ts, mids, full = _scope(env, mid, recs, since)
    commit = build.get("commit") or (D.state_get(env, "analysis") or {}).get("head")
    D.state_put(env, "deployed", {"ts": int(time.time()), "mids": mids, "commit": commit, "hid": build.get("hid"),
                                  "full": full, "services": len(scope)})
    if not full:
        print("  ℹ 单张部署不记为全服线上版本(下次 analyze 不默认以它为 base);六步轮次收尾才记")
    cps = _checkpoints(opts)
    on = N.enabled(env, N.pref(env))
    if on:
        N.send(env, "done", *N.done_message(env, mids, scope, commit, cps), mid=mid)
    checked = "起服验活 %d 个 service 通过" % len(scope)
    rerr = ((_round_of(env, mid) or {}).get("auto") or {}).get("restore_error")
    if rerr:
        checked += ";⚠ 导量权重未恢复(%s),需人工改回" % rerr
    if not cps:
        print("  ℹ 部署后监控已关闭(--observe 0);要补跑:observe --env %s" % env)
        REC.on_event(env, mid, "成功", checked + ";部署后监控未开启", build=build)
        return None
    early = (lambda r: N.send(env, "observe", *N.observe_message(env, mids, r), mid=mid)) if on else None
    res = watch(env, scope, stop_ts, int(time.time()), cps, on_first_check=early)
    if on:
        N.send(env, "observe", *N.observe_message(env, mids, res), mid=mid)
    seen = {"PASS": "部署后监控 %s 分钟通过" % "/".join(str(c) for c in cps),
            "CHECK": "部署后监控第 %s 分钟发现异常(%d 项,见钉钉)%s" % (
                "/".join(str(c) for c in res.get("hits") or []) or res.get("checkpoint"), len(res.get("problems") or []),
                ";第 %s 分钟起查询失败,后续检查点没跑完" % res.get("failed_at") if res.get("error") else ""),
            "UNKNOWN": "部署后监控查询失败,需人工看日志"}[res["result"]]
    REC.on_event(env, mid, "成功", checked + ";" + seen, build=build)
    return res


def cmd_observe(args):
    """按最近一次部署记录补跑监控:放服时刻取记录时刻,已过的检查点立即判读。"""
    env = args.env
    dep = D.state_get(env, "deployed") or {}
    mids = [m.strip() for m in (getattr(args, "mid", None) or "").split(",") if m.strip()]
    if not mids:  # 没给 --mid 时用上次部署记录
        mids = [str(m) for m in (dep.get("mids") or [])]
    if not mids:
        D.die("%s 没有部署记录(run 收尾 / 轮次 done 时写入):用 --mid <单号,...> 指定" % env)
    recs, stops, servings = [], [], []
    for m in mids:
        o = R._order_detail(env, m)
        recs += recs_with_serve(o)
        stops.append((R.order_stop_ms(o) or time.time() * 1000) / 1000)
        servings += [b["servingTime"] / 1000 for b in o.get("batches") or [] if b.get("servingTime")]
    # 放服时刻:--serve-ts > 这几张单的最晚放服 > 部署记录时刻
    serve = getattr(args, "serve_ts", None) or (max(servings) if servings else dep.get("ts") or time.time())
    cps = _checkpoints(args)
    if not cps:
        D.die("observe 是补跑监控,至少要一个检查点(--observe 0 只对 run 表示不监控)")
    res = watch(env, recs, min(stops), int(serve), cps)
    if getattr(args, "apply", False) and N.enabled(env, N.pref(env)):
        N.send(env, "observe", *N.observe_message(env, mids, res), mid=mids[-1])
    sys.exit(0 if res["result"] == "PASS" else 2)


def register(sub, add):
    q = add("observe", "部署后监控补跑(范围取最近一次部署记录;--apply 时把结论发钉钉)", apply_=True)
    q.add_argument("--observe", default=DEFAULT_CHECKPOINTS, help="放服后第几分钟检查,逗号分隔(默认 5,15,30)")
    q.add_argument("--mid", help="维护单 id,逗号分隔(不给取最近一次部署记录);run 异常退出 / 旧轮次补跑用")
    q.add_argument("--serve-ts", type=int, help="检查点的起算时刻(秒);不给取这几张单最晚的放服时刻。登录窗口按各 service 自己所在批次的放服时刻、报错窗口从其中最早的放服时刻算,不受它影响")


COMMANDS = {"observe": cmd_observe}
