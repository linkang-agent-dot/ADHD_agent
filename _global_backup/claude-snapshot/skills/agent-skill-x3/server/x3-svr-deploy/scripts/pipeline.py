#!/usr/bin/env python3
"""x3-svr-deploy 的 run 子命令:把 iGame「停服维护」网页那一整套操作变成一条命令。

职责边界:
    pipeline 负责构造配置、提交维护单、X3 跨维护单门禁和只读监控;
    单张维护单内的审批、分批、停服/启动/放服状态机全部由 iGame 执行。

用法:
    deploy_cli.py run --env beta --tag dev --servers 330 --apply

设计前提(全部来自 2026-09-23 beta 首次真实部署的实测教训,详见
references/stuck-and-recovery.md):

  1. 只发自动单、**绝不调 next**:回执 success=True 不代表步骤执行了,执行中重复触发
     还会被静默忽略;推进交给平台时刻表,卡住由人在 iGame 页面「继续/重试」。
  2. iGame 批次状态只有一个值,**反映不出「部分成功」** → END 后用 Loki
     逐 service 验活(330 起了 331 没起就是这么暴露的)。
  3. 会话十几分钟就失效 → 401 不退出,提示换凭据后自动恢复;维护单 id 已落盘,可 --resume。
  4. Loki 偶发空响应 → 查询带重试。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time

import analyze as A
import build_gate as B
import kadmin as K
import notice as N
import observe as O
import record as REC
import rounds as R
import verify as V
import warmup as W
import watchdog as WD


# ---------------- 参数默认值 ----------------

DEFAULT_STOP_IN_MIN = 4  # 提交后多久开始停服
DEFAULT_MAINTAIN_MIN = 2  # 预计每批维护时长(= 登录放开时刻,X3 登录按 maintainEndTime 拦)
STEP_POLL_INTERVAL = 15  # 等待步骤自行完成时的轮询间隔
LOKI_RETRY = 2  # Loki 空响应重试次数
ERR_ALERT_SECONDS = 300  # 盯盘取不到维护单持续这么久即发钉钉(一次)
# 2026-10-29 gold 1956:Loki 频繁空响应 / 150s 超时,partner_up 逐服串行重试(3 次 × 90s)把盯盘拖死 1 小时无输出。
# 盯盘 / 验活路径的 Loki 查询有墙钟上限,连续失败即熔断,期间验活改用 kadmin 佐证,主循环照常轮询 iGame。
LOKI_QUERY_TIMEOUT = 30
LOKI_COOLDOWN = 180
# 同一批在同一步停留过久即告警(1956 第 9 批卡在「停服」37 分钟、第 14 批同样,逐批验活要过了「启动服务器」才触发)
STUCK_FACTOR = 3  # × 每批维护时长
STUCK_MIN_SECONDS = 360
QUIET_STATUSES = {1, 10, 15}  # 未开始 / 结束 / 间隔通知:停多久都正常
# 到总超时仍未全批 END 不直接退出:告警并顺延(1956 第 9 批卡 37 分钟超出 +30 分钟余量,226 个 service 实际全起了却 EXIT=2)
MONITOR_EXTEND_SECONDS = 1800
MONITOR_EXTEND_MAX = 4


def _now_ms():
    return int(time.time() * 1000)


# ---------------- payload 构造 ----------------


def expand_servers(d, env, raw_ids, pair_maps=True):
    """把用户给的服号展开成 service 列表(play N + map N+1),并带回完整记录。

    顺序固定 map 先 play 后(X3 约定)。返回 [(记录, ...)]。
    pair_maps:新发单时单给 MapService(配对的 play 没一起给)直接报错 —— 否则会生成只停启 map 的单,
    play 照跑。续跑(--resume --servers 只描述要验活的服,网页单可能本就只有 map)传 False。
    """
    asked = {str(s).strip() for s in raw_ids}
    by_type = R.parse_servers(d.ark(env, d.R_SERVERS, method="GET"))
    index = {}
    for tname, arr in by_type.items():
        for x in arr:
            index[(str(x.get("id")), tname)] = x

    want = []
    for sid in raw_ids:
        sid = str(sid).strip()
        if not sid:
            continue
        if sid in R.SPECIAL_SERVER_BASES:
            print(f"  ℹ {sid} 是审核服(非业务服),可以部署;它不参与验证服/导量服的计算")
        hit = [rec for (i, t), rec in index.items() if i == sid]
        if not hit:
            d.die(f"服列表里没有 {sid};先跑 `servers --env {env}` 看有哪些")
        rec = hit[0]
        tname = rec.get("typeName")
        if tname == "PlayService":
            partner = str(int(sid) + 1)
            pm = [r for (i, t), r in index.items() if i == partner and t == "MapService"]
            if pm:
                want += [pm[0], rec]  # map 先 play 后
            else:
                print(f"  ⚠ {sid} 是 PlayService 但没有配对的 MapService {partner} —— 按单个部")
                want.append(rec)
        elif tname == "MapService" and pair_maps and sid.isdigit():
            partner = str(int(sid) - 1)
            pp = [r for (i, t), r in index.items() if i == partner and t == "PlayService"]
            if pp and partner not in asked:
                d.die(f"{sid} 是 MapService,配对的 PlayService 是 {partner} —— play/map 必须成对维护,"
                      f"--servers 给 PlayService 服号 {partner}(会自动带上 map {sid})")
            if not pp:
                print(f"  ⚠ {sid} 是 MapService 但没有配对的 PlayService {partner} —— 按单个部")
            want.append(rec)
        else:
            want.append(rec)
    # 去重保序
    seen, out = set(), []
    for r in want:
        k = (str(r.get("id")), r.get("typeName"))
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


# X3 类型总顺序(references/x3-deploy-order.md);只保留本次出现的类型,其余类型(Gate/Door)排最后
TYPE_ORDER = ["KvkMapService", "CenterService", "MapService", "PlayService"]


def type_order(recs):
    present = []
    for r in recs:
        if r.get("typeName") not in present:
            present.append(r.get("typeName"))
    return [t for t in TYPE_ORDER if t in present] + [t for t in present if t not in TYPE_ORDER]


def _pairs(recs):
    """所选范围内的 play/map 服对:[(play_id, map_id)]。只按 typeName 配,不按奇偶(KvkMap 901~905 连号)。"""
    maps = {str(r.get("id")) for r in recs if r.get("typeName") == "MapService"}
    return [(str(r.get("id")), str(int(r.get("id")) + 1)) for r in recs
            if r.get("typeName") == "PlayService" and str(r.get("id")).isdigit()
            and str(int(r.get("id")) + 1) in maps]


def fetch_batches(d, env, recs, batch_limit):
    """调 iGame 自动分批(与网页「获取批次信息」同一接口),并校验结果。

    beta 实测(2026-09-24):同一宿主机(classifyKey)的服不进同一批;play/map 服对不拆;
    batchLimit = 每批 service 数上限(后端必填,1~500)。
    """
    clusters = sorted({r.get("clusterName") for r in recs})
    if len(clusters) != 1:
        d.die("所选服跨了多个集群 %s —— iGame「服务器集群」只能单选,按集群分开发单" % clusters)
    types = type_order(recs)
    body = {
        "serverCluster": clusters[0],
        "serverType": types,
        "serverTypeNameOrders": ",".join(types),
        "serverIds": ",".join(str(r.get("id")) for r in recs),
        "customServerIds": "",
        "serverChoiceType": ["TYPE"],  # 必须是数组;传字符串会报「请求参数验证错误」
        "gameId": d.GAME_ID,
        "batchLimit": batch_limit,
    }
    r = d.ark(env, d.R_BATCH_INFO, body=body)
    if not d.ok(r):
        d.die("iGame 分批失败:%s" % r.get("message"))
    batches = r.get("data") or []

    # 安全校验:平台返回的必须恰好覆盖所选 service,且服对不能被拆到两批
    got = [(str(x.get("id")), x.get("typeName")) for b in batches for x in b.get("serverIds") or []]
    want = {(str(x.get("id")), x.get("typeName")) for x in recs}
    if len(got) != len(want) or set(got) != want:
        d.die("iGame 分批结果与所选服不一致(多了/少了/重复)—— 不提交。\n  所选 %d 个,返回 %d 个"
              % (len(want), len(got)))
    where = {sid: i for i, b in enumerate(batches) for sid in (str(x.get("id")) for x in b["serverIds"])}
    split = [(p, m) for p, m in _pairs(recs) if where[p] != where[m]]
    if split:
        d.die("iGame 把服对拆进了不同批次 %s —— play/map 必须配套,不提交" % split)
    return batches


def _batch_server(rec):
    """一条 batchServers 项:服列表原记录 + 覆盖 containName/serverId/serverType*。

    containName 的拼法抄自 iGame 前端 bundle:`${clusterName}_${typeName}_${id}`。
    """
    o = dict(rec)
    o["containName"] = "%s_%s_%s" % (rec.get("clusterName"), rec.get("typeName"), rec.get("id"))
    o["serverId"] = str(rec.get("id"))
    o["serverTypeId"] = rec.get("typeId")
    o["serverTypeName"] = rec.get("typeName")
    return o


def build_payload(d, env, recs, batches, args):
    """按 iGame 前端 setConfigData 构造维护单 payload(2026-09-24 对照前端 bundle 逐行复刻)。

    逐批时间:第 1 批 notify = 首批时间(取整到分钟),stop = notify + 倒计时;
    之后每批 stop = 上一批 servingTime + 间隔(notify 相应提前倒计时长度);
    servingTime = stop + 每批维护时长。强更时所有批次 servingTime 统一取最后一批的。
    """
    countdown = [int(x) for x in args.countdown.split(",") if x.strip()] if args.countdown else []
    cd_ms = (max(countdown) * 60 * 1000) if countdown else 0
    first = (int(time.time()) + args.stop_in * 60) // 60 * 60 * 1000
    cmd = args.command.strip() if args.command else None
    idx = {(str(r.get("id")), r.get("typeName")): r for r in recs}

    out, prev_serving = [], None
    for k, b in enumerate(batches):
        notify = first if k == 0 else prev_serving + args.interval * 60 * 1000 - cd_ms
        stop = notify + cd_ms
        serving = stop + args.maintain_min * 60 * 1000  # batchType=2 用 customBatchMaintainTime,此处两者同值
        prev_serving = serving
        item = {
            "batchType": b.get("batchType", 1),
            "batchNumber": b.get("batchNum", k + 1),
            "batchServers": [_batch_server(idx[(str(x.get("id")), x.get("typeName"))]) for x in b["serverIds"]],
            "servingTime": serving,
            "status": 1,
            "stopTime": stop,
            "notifyTime": notify,
            "command": cmd,
        }
        if args.cover_min:
            item["beforeStopCoverTime"] = stop
            item["beforeServingCoverTime"] = serving
        out.append(item)
    if args.force_update:
        for item in out:
            item["servingTime"] = out[-1]["servingTime"]

    payload = {
        "batchIntervalTime": args.interval,
        "batchMaintainTime": args.maintain_min,
        "customBatchMaintainTime": args.maintain_min,
        "batchNumber": len(out),
        "batches": out,
        "servers": [x for item in out for x in item["batchServers"]],
        "backupDb": 0,
        "backupDbType": -1,
        "updateDb": 0,
        "updateDbVersion": None,
        "srcType": "tag",
        "serverVersion": args.tag.strip(),
        "beforeStopCover": 1 if args.cover_min else 0,
        "beforeStopCoverTime": args.cover_min or 0,
        "beforeServingCover": 1 if args.cover_min else 0,
        "beforeServingCoverTime": args.cover_min or 0,
        "clearZombiePlayer": 1 if args.clear_zombie else 0,
        "closeOpsAlert": 1 if args.close_ops_alert else 0,
        "openCountdown": 1 if countdown else 0,
        "countdownInterval": countdown,
        "firstBatchStopTime": out[0]["stopTime"],
        "remark": args.remark or "x3-svr-deploy run",
        "sendChatBroadcast": 0,
        "status": 1,
        "autoProcess": 1,  # 只发自动单;手动维护在 iGame 页面操作,本工具只旁路监控
        "releaseAfterAllDone": 1 if args.force_update else 0,
        "serverTypeNameOrder": ",".join(type_order(recs)),
        "migrationServices": [],
        "migrateServer": 0,
        "gameId": d.GAME_ID,
        "regionId": args.region,
        "serverChoiceType": 1,
    }
    if getattr(args, "warm_up_id", None):
        payload["warmUpId"] = args.warm_up_id
    return payload


# ---------------- Loki 逐 service 验活 ----------------


_LOKI = {"down_until": 0}


def loki_ok():
    return time.time() >= _LOKI["down_until"]


def _loki_retry(d, env, q, start, end, limit=20):
    if not loki_ok():
        raise RuntimeError("Loki 熔断中(%ds 后再试)" % (_LOKI["down_until"] - time.time()))
    last = None
    for _ in range(LOKI_RETRY):
        try:
            return V.loki_query(env, q, start, end, limit=limit, timeout=LOKI_QUERY_TIMEOUT)
        except Exception as e:  # 偶发空响应/网络抖动
            last = e
            time.sleep(2)
    _LOKI["down_until"] = time.time() + LOKI_COOLDOWN
    print("  ⚠ Loki 连续 %d 次失败(%s):熔断 %ds,期间验活改用 kadmin 佐证,盯盘照常轮询 iGame"
          % (LOKI_RETRY, str(last)[:80], LOKI_COOLDOWN), flush=True)
    raise last


# 起服确认的宽限:Success / Failed 都没出现的 service 最多再等这么久。Loki 采集会迟到 ——
# 2026-10-15 gold 恢复单 1927:收尾验活在全批 END 后立即查,2301 判 ✗,而它 17:30:45 的
# Server Start Success 事后能查到(同一条查询)。逐批验活与收尾验活共用这个宽限。
BATCH_VERIFY_GRACE = 120
VERIFY_RECHECK_INTERVAL = 15


def start_outcomes(d, env, recs, since_ts):
    """一批 service 本次起服结果,一次 Loki 查询:{serverid: ("ok" | "failed" | "missing" | "error", 说明)}。

    每个 service 取窗口内最近一条 Start Success / Start Failed,谁晚算谁 —— 失败后被重试拉起的不算失败。
    整批一次查询(serverid=~),不逐服串行:gold 一批几十个 service,逐个查会把轮询拖住,期间看不到中断/异常。
    """
    sids = [str(x.get("id")) for x in recs]
    q = '{env="%s", type="app/v1", serverid=~"%s"} |~ "%s|%s"' % (
        V.LOKI[env]["env_label"], "|".join(sids), V.ANCHOR_START, V.ANCHOR_START_FAILED)
    try:
        rows = _loki_retry(d, env, q, int(since_ts) - 60, int(time.time()), limit=20 * len(sids))
    except Exception as e:
        return {s: ("error", "查日志失败: %s" % str(e)[:60]) for s in sids}
    last = {}
    for ts, stream, line in rows:  # loki_query 已按时间升序
        last[str(stream.get("serverid"))] = (ts, line)
    out = {}
    for s in sids:
        if s not in last:
            out[s] = ("missing", "窗口内既没有「%s」也没有「%s」" % (V.ANCHOR_START, V.ANCHOR_START_FAILED))
        elif V.ANCHOR_START_FAILED in last[s][1]:
            out[s] = ("failed", "%s %s" % (V._ts(last[s][0]), last[s][1][:120]))
        else:
            out[s] = ("ok", V._ts(last[s][0]))
    return out


def partner_up(d, env, rec, since_ts):
    """Play/Map 服对的旁证:对端 since 之后打过「OnServiceUp … ServiceID: <sid>」。返回 (有?, 说明)。

    2026-10-15 gold 实测两端互打:2300 打 ServiceID: 2301,2301 打 ServiceID: 2300。KvkMap/Center 无对端,不适用。
    """
    sid, t = str(rec.get("id")), rec.get("typeName")
    if not sid.isdigit() or t not in ("PlayService", "MapService"):
        return False, "%s 无对端旁证" % t
    peer = str(int(sid) + 1) if t == "PlayService" else str(int(sid) - 1)
    q = '{env="%s", type="app/v1", serverid="%s"} |= "%s" |= "ServiceID: %s"' % (
        V.LOKI[env]["env_label"], peer, V.ANCHOR_SERVICE_UP, sid)
    try:
        rows = _loki_retry(d, env, q, int(since_ts) - 60, int(time.time()))
    except Exception as e:
        return False, "查对端旁证失败: %s" % str(e)[:60]
    rows = [x for x in rows if re.search(r"ServiceID: %s\b" % sid, x[2])]  # 排除 ServiceID: 2301 命中 230 这类前缀
    if not rows:
        return False, "对端 %s 也没有「%s … ServiceID: %s」" % (peer, V.ANCHOR_SERVICE_UP, sid)
    return True, "对端 %s %s %s" % (peer, V._ts(rows[-1][0]), rows[-1][2][:100])


def verify_detail(d, env, recs, since_ts, grace=None, allow_kadmin=True):
    """逐 service 起服确认:{serverid: (结论, 明细行)},结论 ∈ ok / failed / missing / error。

    最近一条锚点是 Start Success → ok;Start Failed → failed(一律失败,不看旁证);
    都没有 → 每 VERIFY_RECHECK_INTERVAL 秒重查,最多 grace 秒(默认 BATCH_VERIFY_GRACE,采集迟到);
    仍没有 → Play/Map 查对端 OnServiceUp 旁证,有即 ok(标「佐证」),否则 missing。Loki 查询失败 → error。
    """
    grace = BATCH_VERIFY_GRACE if grace is None else grace
    deadline = time.time() + grace
    res = start_outcomes(d, env, recs, since_ts)
    while True:
        miss = [x for x in recs if res[str(x.get("id"))][0] in ("missing", "error")]
        if not miss or time.time() >= deadline or not loki_ok():  # 熔断中再等也查不了
            break
        time.sleep(VERIFY_RECHECK_INTERVAL)
        res.update(start_outcomes(d, env, miss, since_ts))
    unsure = [x for x in recs if res[str(x.get("id"))][0] in ("missing", "error")]
    ka = K.status(env, unsure, since_ts) if unsure else {}
    out = {}
    for x in recs:
        sid, t = str(x.get("id")), x.get("typeName")
        st, info = res[sid]
        if st == "ok":
            out[sid] = ("ok", "  ✔ [%s %s] 「%s」%s" % (sid, t, V.ANCHOR_START, info))
        elif st == "failed":
            out[sid] = ("failed", "  ✗ [%s %s] 起服失败:%s" % (sid, t, info))
        else:
            up, why = partner_up(d, env, x, since_ts) if st == "missing" and loki_ok() else (False, "")
            kv, kinfo = ka.get(sid, ("error", "kadmin 未查"))
            if up:
                out[sid] = ("ok", "  ✔ [%s %s] 等 %ds 仍无「%s」(采集迟到),佐证:%s" % (sid, t, grace, V.ANCHOR_START, why))
            elif kv == "ok" and st == "error" and allow_kadmin:  # 只在 Loki 查不了时;Loki 正常却无锚点不能拿容器层顶替
                # kadmin Run + 本单后部署只说明容器在跑;Start Failed 只有 Loki 有,Loki 恢复后 audit --loki 复核
                out[sid] = ("ok", "  ✔ [%s %s] Loki %s,kadmin 佐证:%s(仅容器层,Loki 恢复后 audit --loki 复核)"
                            % (sid, t, "无锚点" if st == "missing" else "查不了", kinfo))
            else:
                out[sid] = (st, "  ✗ [%s %s] %s;%skadmin:%s" % (sid, t, info, (why + ";") if why else "", kinfo))
    return out


def verify_services(d, env, recs, since_ts, grace=None, allow_kadmin=True):
    """收尾 / 门禁用:每个 service 都要确认起服。返回 (全通过?, 明细行)。判据见 verify_detail。"""
    det = verify_detail(d, env, recs, since_ts, grace, allow_kadmin)
    return all(v == "ok" for v, _ in det.values()), [ln for _, ln in det.values()]


def check_batch(d, env, mid, b, w):
    """对一个已过「启动服务器」的批次查起服结果;有 Start Failed 立即 _halt。w 是该批的跟踪状态。"""
    since = (b.get("stopTime") or time.time() * 1000) / 1000
    outcomes = start_outcomes(d, env, w["pending"], since)
    still, failed = [], []
    for rec in w["pending"]:
        st, info = outcomes[str(rec["id"])]
        if st == "failed":
            failed.append("✗ [%s %s] %s" % (rec["id"], rec["typeName"], info))
        elif st != "ok":
            still.append((rec, info))
    n = b.get("batchNumber")
    if failed:
        _halt("第 %s 批有 service 起服失败(Loki「%s」);iGame 不会报,后续批次会照样停服再失败"
              % (n, V.ANCHOR_START_FAILED), mid, env,
              failed + ["",
                        "▶ 先止损,中断后续批次:deploy_cli.py interrupt --env %s --id %s --reason '第%s批起服失败' --apply"
                        % (env, mid, n),
                        "  (当前批次若已进入停服→启服之间会被窗口门禁拦,确认后果后加 --force --force-reason)",
                        "▶ 修好镜像后恢复:服还在可维护列表 → run --servers;已从列表消失 → recover --servers"])
    w["pending"] = [rec for rec, _ in still]
    if not still:
        w["done"] = True
        print("  ✔ 第 %s 批 %d 个 service Loki 起服确认" % (n, w["total"]))
    elif time.time() - w["first"] >= BATCH_VERIFY_GRACE:
        w["done"] = True
        unproven = []
        ka = K.status(env, [rec for rec, _ in still], since)
        for rec, info in still:
            kv, kinfo = ka.get(str(rec["id"]), ("error", ""))
            if kv == "ok":
                print("  ✔ [%s %s] 无起服锚点(%s),kadmin 佐证:%s" % (rec["id"], rec["typeName"], info, kinfo))
                continue
            up, why = partner_up(d, env, rec, since) if loki_ok() else (False, "Loki 熔断,未查对端")
            if up:
                print("  ✔ [%s %s] 无起服锚点(采集迟到),佐证:%s" % (rec["id"], rec["typeName"], why))
            else:
                unproven.append((rec, info, "%s;kadmin:%s" % (why, kinfo)))
        if unproven:
            print("  ⚠ 第 %s 批 %d 个 service 等了 %ds 仍无起服锚点、也无对端旁证(未见 Start Failed,不停盘;"
                  "收尾验活会再等一轮):" % (n, len(unproven), BATCH_VERIFY_GRACE))
            for rec, info, why in unproven:
                print("     ? [%s %s] %s;%s" % (rec["id"], rec["typeName"], info, why))


# ---------------- 只读状态 ----------------


def order_state(d, env, mid):
    o = d.ark(env, d.R_DETAIL, method="GET", path_args={"id": mid}).get("data") or {}
    batches = o.get("batches") or []
    all_end = bool(batches) and all(b.get("status") == d.BATCH_TERMINAL for b in batches)
    return o.get("currBatchId"), o.get("currBatchStatus"), o.get("currBatchNextStatus"), all_end


def _halt(reason, mid, env, extra=None):
    print("\n" + "=" * 64)
    print("⛔ pipeline 停止:%s" % reason)
    print("=" * 64)
    for line in extra or []:
        print("   " + line)
    print("\n   ▶ **不要盲目重试** —— 执行中的步骤重复触发会被静默忽略。")
    print("   ▶ 去 iGame 页面看维护单 %s 的真实报错,用「继续/重试」恢复。" % mid)
    print("   ▶ 逐 service 定位:deploy_cli.py verify --env %s --server <服号>" % env)
    print("   ▶ 恢复后可续跑:deploy_cli.py run --env %s --resume %s --apply" % (env, mid))
    print("   ▶ 轮次内的单全批 END 且服都起来后,也可只补验活:deploy_cli.py round verify-phase --env %s" % env)
    B.remind(env)
    N.on_halt(env, mid, reason)
    REC.on_event(env, mid, "执行中", "暂停 %s:%s" % (time.strftime("%m-%d %H:%M"), reason))
    sys.exit(2)


# ---------------- 自动模式盯盘 ----------------

# 维护单级 status(与 /process 操作日志同一套):1 提交 / 6 维护中 / 7 中断 / 8 完成
# —— 2026-09-24 beta 14 张历史单实测归纳。注意与批次级 MaintainBatchStatus 是两套枚举。
ORDER_INTERRUPTED = 7


def _detail_soft(d, env, mid):
    """取维护单详情,**失败不退出**,返回 (data, 错误说明)。

    盯盘要跑 1~2 小时,而 iGame 会话十几分钟就可能失效(2026-09-23 实测)。401 时每轮重读 .env,
    人更新凭据后自动恢复,不用重启盯盘。
    """
    d._load_dotenv(override=True)
    url = d.IGAME_GATEWAY[env] + "/ark" + d.R_DETAIL.replace("{id}", str(mid))
    try:
        r = d.curl_json(url, headers=d.igame_headers(env))
    except RuntimeError as e:
        return None, "网络异常:%s" % str(e)[:80]
    if d.is_unauthorized(r):
        return None, "401"
    if not d.ok(r):
        return None, "code=%s %s" % (r.get("code"), r.get("message"))
    return r.get("data") or {}, None


def monitor_auto(d, env, mid, total_timeout, tag=None):
    """自动模式:平台按提交时排好的时刻表自己跑(beta 实测放服准到 +1s),**绝不调 next**。

    这里只盯:各批进度变化、autoException(平台捕获到的调用报错)、中断,
    以及**逐批验活**:每批一过「启动服务器」就查 Loki,有 Start Failed 立即停(check_batch)。
    tag 受构建门禁管时,开盘和每批进入停服时复核 master 冻结(B.drift_check,只告警)。
    返回最后一次取到的维护单详情。
    """
    print("\n=== 自动模式盯盘(不调 next;平台按时刻表自己跑;逐批查 Loki 起服结果)===")
    deadline, extended = time.time() + total_timeout, 0
    stuck = {}  # 批次 key -> [状态, 进入时刻, 已告警]
    last_text, exc_seen, err_seen = None, None, None
    err_since, err_alerted = None, False  # 无人值守时取数一直失败,盯盘会默默等到总超时:持续 ERR_ALERT_SECONDS 即告警一次
    watch = {}  # 批次 id -> {first, total, pending, done}
    drift, stopped = B.drift_check(env, tag), set()  # stopped:已复核过的批次(进入停服即拉新镜像)
    while True:
        WD.tick()
        if time.time() >= deadline:
            if extended >= MONITOR_EXTEND_MAX:
                _halt("盯盘时限用尽(预计 %ds + 顺延 %d × %d 分钟)仍未全批 END。这是盯盘时限,不代表部署失败;"
                      "iGame 最后状态:%s" % (total_timeout, extended, MONITOR_EXTEND_SECONDS // 60, last_text), mid, env,
                      ["先看实况:process --env %s --id %s;逐服:audit --env %s --mid %s" % (env, mid, env, mid)])
            extended += 1
            deadline += MONITOR_EXTEND_SECONDS
            print("\n⚠ 到了预计时限仍未全批 END,顺延 %d 分钟(第 %d/%d 次),继续盯。iGame 当前:%s"
                  % (MONITOR_EXTEND_SECONDS // 60, extended, MONITOR_EXTEND_MAX, last_text), flush=True)
            if extended == 1:
                N.on_overtime(env, mid, last_text)
        o, err = _detail_soft(d, env, mid)
        now = time.strftime("%H:%M:%S")
        if err:
            if err != err_seen:
                hint = ("  —— iGame 会话失效:更新仓库根 .env 的 X3_IGAME_TOKEN/CLIENTID,盯盘会自动恢复"
                        if err == "401" else "")
                print("[%s] ⚠ 取维护单失败:%s%s" % (now, err, hint))
            err_seen = err
            err_since = err_since or time.time()
            if not err_alerted and time.time() - err_since >= ERR_ALERT_SECONDS:
                err_alerted = True
                N.on_stuck(env, mid, err)
            time.sleep(STEP_POLL_INTERVAL)
            continue
        if err_seen:
            print("[%s] ✔ 已恢复取数" % now)
            err_seen, err_since, err_alerted = None, None, False

        text, all_end = d._fmt_progress(o)
        if text != last_text:
            print("[%s] %s" % (now, text))
            last_text = text

        exc = o.get("autoExceptionDetail") if o.get("autoException") else None
        if exc and exc != exc_seen:
            print("\n  🔴 平台报自动流程异常,流程停在「%s」:%s" % (
                d.BATCH_STATUS.get(o.get("currBatchNextStatus"), o.get("currBatchNextStatus")), exc))
            print("     ▶ 后续批次不会跑(平台整条链停住)。去 iGame 页面处理后点「继续」,这里会接着盯。")
            print("     ▶ **不要**用 next 顶 —— 执行中的步骤重复触发会被静默忽略。\n")
        exc_seen = exc

        if str(o.get("status")) == str(ORDER_INTERRUPTED):
            _halt("维护单已被中断", mid, env,
                  ["中断不回滚:已停的服不会自己起来,需人工确认每个服状态",
                   "逐服确认:deploy_cli.py verify --env %s --server <服号>" % env])

        for b in o.get("batches") or []:
            key = b.get("batchNumber") if b.get("batchNumber") is not None else b.get("id")
            _stuck_check(d, env, mid, o, b, key, stuck)
            if b.get("status") not in d.INTERRUPT_BEFORE_STOP and key not in stopped:
                stopped.add(key)
                drift = B.drift_check(env, tag, drift)
            if b.get("status") not in d.INTERRUPT_AFTER_START:
                continue
            w = watch.get(key)
            if w is None:
                svcs = R.recs_from_order({"batches": [b]})
                w = watch[key] = {"first": time.time(), "total": len(svcs), "pending": svcs,
                                          "done": not svcs}
            if not w["done"]:
                check_batch(d, env, mid, b, w)

        if all_end:
            WD.tick(clear=True)
            return o
        time.sleep(STEP_POLL_INTERVAL)


def _stuck_limit(o):
    """同一步停留多久算卡住:每批维护时长 × STUCK_FACTOR,且盖过停服前倒计时。"""
    maintain = int(o.get("batchMaintainTime") or 2)
    cd = max([int(x) for x in (o.get("countdownInterval") or []) if str(x).isdigit()] or [0])
    return max(STUCK_MIN_SECONDS, STUCK_FACTOR * maintain * 60, (cd + maintain) * 60 + 120)


def _stuck_check(d, env, mid, o, b, key, stuck):
    """一批在同一步(非未开始 / 结束 / 间隔通知)停留超过 _stuck_limit 即告警一次:列出该批每个 service 起没起。"""
    st = b.get("status")
    if st in QUIET_STATUSES:
        stuck.pop(key, None)
        return
    s = stuck.get(key)
    if not s or s[0] != st:
        stuck[key] = [st, time.time(), False]
        return
    if s[2] or time.time() - s[1] < _stuck_limit(o):
        return
    s[2] = True
    recs = R.recs_from_order({"batches": [b]})
    since = (b.get("stopTime") or time.time() * 1000) / 1000
    lo = start_outcomes(d, env, recs, since) if loki_ok() else {}
    ka = K.status(env, recs, since)
    good, bad = [], []
    for x in recs:
        sid = str(x.get("id"))
        lv = lo.get(sid, ("Loki 未查", ""))[0]
        kv, kinfo = ka.get(sid, ("error", ""))
        line = "%s %s loki=%s kadmin=%s %s" % (sid, x.get("typeName"), lv, kv, kinfo)
        (good if lv == "ok" or kv == "ok" else bad).append(line)
    name = d.BATCH_STATUS.get(st, st)
    minutes = int(time.time() - s[1]) // 60
    print("\n" + "!" * 64)
    print("⚠⚠ 第 %s 批停在「%s」已 %d 分钟(iGame autoException=%s)" % (b.get("batchNumber"), name, minutes, o.get("autoException")))
    print("   已起 %d 个,没起 / 查不到 %d 个:" % (len(good), len(bad)))
    for ln in bad:
        print("     ✗ " + ln)
    print("   ▶ 处置:iGame 页面看该批报错 → 「继续 / 重试」(⚠ 会重跑整批「启动服务器」,已起的服会再重启一次);"
          "个别服可在 kadmin 单独拉起")
    print("!" * 64 + "\n", flush=True)
    N.on_batch_stuck(env, mid, b.get("batchNumber"), name, minutes, len(good), bad)


# 盯盘总超时默认值 = 最后一批放服时刻 - 现在 + 余量(审批排队、平台按时刻表的少量延后)
MONITOR_MARGIN_SECONDS = 1800
MONITOR_FALLBACK_SECONDS = 3600


def auto_timeout(batches):
    serving = [b.get("servingTime") for b in batches or [] if b.get("servingTime")]
    if not serving:
        return MONITOR_FALLBACK_SECONDS
    return max(int(max(serving) / 1000 - time.time()), 0) + MONITOR_MARGIN_SECONDS


# ---------------- 主流程 ----------------


def _hm(ms):
    return time.strftime("%H:%M", time.localtime(ms / 1000))


def enforce_round_gate(d, args, recs):
    """一个 env 同时只做一件事:有进行中的轮次,这张单**就是**它的下一阶段;没有轮次就是普通部署。

    不提供「这单不算轮次」的参数 —— 要在该 env 发轮次外的单,先 `round abort --reason`。
    这和平台「一个项目组同一时段只能一起停服维护」是同一条约束。返回本单对应的 phase(无轮次返回 None)。
    除前序门禁外还校验 --servers 是否属于该阶段(R.phase_server_problems)。
    """
    r = R._active(args.env)
    if not r or R._settle(args.env, r):
        return None
    phase = R._next_phase(args.env, r)
    if phase is None:
        d.gate_die("轮次 %s 六步已全 END,但 %s 的 Loki 收尾验活未通过"
                   % (r.get("id"), ",".join(R._unverified(args.env, r))),
                   ["本轮未收尾,该 env 不能发别的单"],
                   ["round verify-phase --env %s" % args.env,
                    "这单如果和本轮无关:先 round abort --env %s --reason '<为什么>'" % args.env],
                   forceable=False)
    blockers = R._phase_blockers(args.env, phase) + R.phase_server_problems(args.env, r, phase, recs)
    if blockers and not d._force_ok(args, "run 轮次门禁:%s" % phase):
        d.gate_die(
            "轮次门禁:现在不能发 %s(%s)的单" % (phase, R.PHASE_NAME[phase]),
            [why for why, _ in blockers],
            [hint for _, hint in blockers] + ["看全貌:round status --env %s" % args.env,
                                              "这单如果和本轮无关:先 round abort --env %s --reason '<为什么>'" % args.env],
        )
    print("  ✔ 本单 = 轮次 %s(tag=%s)的阶段 %s(%s);和本轮无关请先 round abort"
          % (r.get("id"), r.get("tag"), phase, R.PHASE_NAME[phase]))
    if args.tag and r.get("tag") and args.tag.strip() != str(r.get("tag")).strip():
        d.die("镜像 tag 与本轮不一致:轮次是 %s,本单给的是 %s。多半是发错了;确实要换 tag 先 round abort"
              % (r.get("tag"), args.tag))
    return phase


def _no_running_order(d, env, allow_id=None):
    print("=== 前置检查 ===")
    cur = d.ark(env, d.R_CURRENT, method="GET").get("data")
    cur_id = cur.get("id") if isinstance(cur, dict) else cur
    if cur_id and str(cur_id) != str(allow_id or ""):
        d.die(
            "已有进行中的维护单 %s —— 平台约束「一个项目组同一时段只能处理一起停服维护」。\n"
            "  先等它结束或处理掉:deploy_cli.py process --env %s --id %s" % (cur_id, env, cur_id)
        )
    print("  ✔ 当前没有别的维护单在跑")


def _print_batches(payload):
    print("\n  批次  停服   放服(=登录放开)  service")
    for b in payload["batches"]:
        ids = ["%s%s" % (x["serverId"], {"MapService": "m", "PlayService": "p"}.get(x["serverTypeName"], ""))
               for x in b["batchServers"]]
        print("  %3s   %s  %s            %d 个: %s" % (
            b["batchNumber"], _hm(b["stopTime"]), _hm(b["servingTime"]), len(ids), ",".join(ids)))


def _follow(d, env, mid, recs, since, timeout, tag=None, opts=None):
    """提交 / 续跑之后的共同部分:只读盯盘(含逐批验活)→ 全批 END 后逐 service 收尾验活
    → 部署完成时收尾(记线上版本、恢复构建、完成通知、部署后监控)。"""
    # pipeline 永远只监控。自动单由 iGame 按时刻表推进;手动单由人在 iGame 页面推进。
    monitor_auto(d, env, mid, timeout, tag)

    if not recs:
        _halt("全批 END,但取不到本单的 service 列表,无法逐 service 收尾验活(不能报成功)", mid, env,
              ["续跑时用 --servers 显式给出本单的服号再跑一次:run --env %s --resume %s --servers <服号> --apply"
               % (env, mid)])
    print("\n=== 收尾:逐 service 确认都起回来了(END 不代表每个服都起了)===")
    ok_all, lines = verify_services(d, env, recs, since)
    for ln in lines:
        print(ln)
    if not ok_all:
        _halt("收尾验活未全通过", mid, env)
    ph = R.record_verified(env, mid)
    if ph:
        print("  ✔ 已登记轮次阶段 %s 验活通过(下一阶段门禁据此放行)" % ph)

    print("\n✅ 维护单 %s 完成,所有 service 已确认起回来。" % mid)
    print("   ⚠ 日志锚点只证明进程起来了 —— 业务是否正常仍需 QA 验。")
    r = R._active(env)
    if not r or R._settle(env, r):
        O.finish(d, env, mid, recs, since, opts)  # 单张部署 / 轮次六步收尾 = 部署完成
    elif B.frozen_for(env):
        print("   ℹ 轮次未收尾,构建自动触发保持关闭(六步收尾时自动恢复)")
    return 0


def _auto_servers(d, env):
    """--servers auto:按进行中轮次的下一阶段算服号(full 不用再手写 100 多个)。"""
    r = R._active(env)
    if not r:
        d.die("--servers auto 只在轮次内可用(按阶段算);单张部署请显式给服号")
    phase = R._next_phase(env, r)
    if phase in ("canary", "full", "flow") and not (r.get("canary_server") and r.get("flow_server")):
        d.die("阶段 %s 要先登记验证服与导量服:pick-canary --env %s → round set-servers" % (phase, env))
    by_type, biz, _ = R._server_ids(env)
    ids = R.plan_phases(by_type, biz, r.get("canary_server"), r.get("flow_server"))[phase]
    print("  --servers auto → 阶段 %s:%d 个:%s" % (phase, len(ids), ",".join(ids) if len(ids) <= 12 else
          "%s … %s" % (",".join(ids[:6]), ",".join(ids[-3:]))))
    return ids


def cmd_run(args):
    d = sys.modules["deploy_cli"]

    # ---- 0. 前置检查 ----
    _no_running_order(d, args.env, args.resume)

    if (args.servers or "").strip().lower() == "auto":
        args.servers = ",".join(_auto_servers(d, args.env))
    recs = expand_servers(d, args.env, args.servers.split(","), pair_maps=not args.resume) if args.servers else []

    # ---- 1. 提交 ----
    if args.resume:
        mid = int(args.resume)
        print("\n=== 续跑维护单 %s ===" % mid)
        # 续跑只盯盘 + 收尾验活(不调 next),验活通过会写本地轮次;dry-run 只打印当前状态
        if not getattr(args, "apply", False):
            _, cur_st, nxt_st, all_end = order_state(d, args.env, mid)
            print("  当前步=%s  下一步=%s%s" % (
                d._fmt_status(cur_st), d._fmt_status(nxt_st), "  (已全批 END)" if all_end else ""))
            print("\n[dry-run] 未加 --apply,**不会触发任何步骤**。")
            return
        d.gold_write_guard(args.env, "run --resume 续跑维护单 %s" % mid)
        d.state_put(args.env, "notice_pref", getattr(args, "notify", "auto"))
        d.state_put(args.env, "record_pref", getattr(args, "record", "auto"))
        o = d.ark(args.env, d.R_DETAIL, method="GET", path_args={"id": mid}).get("data") or {}
        if o.get("autoProcess") != 1:
            print("  ℹ 这是手动维护单;pipeline 只监控,不会调用 next。请在 iGame 页面推进。")
        since = (o.get("firstBatchStopTime") or time.time() * 1000) / 1000
        recs = recs or R.recs_from_order(o)
        timeout = args.total_timeout or auto_timeout(o.get("batches"))
        tag = str(o.get("serverVersion") or "").strip()  # 续跑入口即复核构建冻结(monitor_auto 开盘)
    else:
        tag = args.tag
        if not recs:
            d.die("--servers 必填(服号,逗号分隔;play 端会自动带上配对的 map 端)")
        if not args.tag:
            d.die("--tag 必填(镜像 tag,如 dev / master)")
        phase = enforce_round_gate(d, args, recs)
        if phase and not args.remark:
            args.remark = "x3-svr-deploy round=%s phase=%s" % (R._active(args.env).get("id"), phase)
        limit = args.batch_limit
        if limit is None:
            rng = d.ark(args.env, d.R_BATCH_LIMIT_RANGE, method="GET").get("data") or {}
            limit = rng.get("defaultValue") or 8
        batches = fetch_batches(d, args.env, recs, limit)
        payload = build_payload(d, args.env, recs, batches, args)
        print("  ✔ 本次覆盖 %d 个 service,iGame 自动分为 %d 批(每批上限 %s 个)"
              % (len(recs), len(batches), limit))
        print("\n=== 维护单配置 ===")
        print("  tag=%s  模式=%s  类型=%s  每批 %d 分钟  间隔 %d 分钟" % (
            payload["serverVersion"], "自动" if payload["autoProcess"] else "手动",
            "强更" if payload["releaseAfterAllDone"] else "正常维护",
            args.maintain_min, args.interval))
        print("  类型顺序=%s  倒计时=%s  保护罩=%s  清僵尸=%s" % (
            payload["serverTypeNameOrder"], payload["countdownInterval"] or "关",
            payload["beforeStopCoverTime"] or "关", "开" if payload["clearZombiePlayer"] else "关"))
        _print_batches(payload)
        timeout = args.total_timeout or auto_timeout(payload["batches"])
        print("\n  盯盘总超时 %ds%s" % (timeout, "(--total-timeout 显式给定)" if args.total_timeout else
                                      "(最后一批放服 + %d 分钟余量;--total-timeout 可覆盖)" % (MONITOR_MARGIN_SECONDS // 60)))

        if args.env == "gold":
            print("\n" + "=" * 64)
            print("⚠⚠ gold(线上):提交后会真的停服,玩家进不去。")
            print("=" * 64)

        if not getattr(args, "apply", False):
            B.enforce(args, "run")
            A.enforce(args, "run")
            W.plan(d, args.env, args.tag, recs, args)
            N.pre(args, None, payload, phase)
            print("\n[dry-run] 未加 --apply,**不会提交**。完整 payload:")
            print(json.dumps(d.mask_secrets(payload), ensure_ascii=False, indent=1)[:2500])
            return

        d.gold_write_guard(args.env, "run 提交维护单")
        B.enforce(args, "run")
        A.enforce(args, "run")
        t_warm = time.time()
        args.warm_up_id = W.run(d, args.env, args.tag, recs, args)
        payload = build_payload(d, args.env, recs, batches, args)
        if time.time() - t_warm > 30:
            print("\n=== 按预热结束时刻重排的时刻表 ===")
            _print_batches(payload)
            timeout = args.total_timeout or auto_timeout(payload["batches"])
        if phase:
            R.record_submitting(args.env, phase)
        r = d.ark(args.env, d.R_SUBMIT, body=payload)
        if not d.ok(r):
            d.die("提交失败 code=%s msg=%s" % (r.get("code"), r.get("message")))
        data = r.get("data")
        mid = data.get("id") if isinstance(data, dict) else data
        print("\n✔ 维护单已创建,id=%s" % mid)
        d.state_put(args.env, "submit", {"ts": int(time.time()), "id": mid, "tag": args.tag})
        if phase:
            R.record_submit(args.env, phase, mid)
            print("  ✔ 已登记到轮次阶段 %s;到 END 与否之后由 iGame 说(round status 实时查)" % phase)
        since = payload["firstBatchStopTime"] / 1000
        sheet = REC.on_event(args.env, mid, "执行中", "未执行")  # 先登记:通知里的「完整清单」指向登记行
        N.pre(args, mid, payload, phase, sheet)  # 提交成功才发:首批停服在 --stop-in 分钟后,通知仍在停服前

    # ---- 2/3. 跟进 + 收尾验活 ----
    return _follow(d, args.env, mid, recs, since, timeout, tag, args)


# ---------------- recover:拉起已从可维护列表消失的下线服 ----------------
# 2026-10-15 gold 维护单 1924 实测:起服失败的服会从 /maintain/servers 消失(它读 etcd maintain/{NodeID}),
# batch_info 对它们报 ark_error_10012 拒绝分批;但 /maintain/submit 不校验服是否在列表里。
# 当天 1926/1927 两张单用手工构造的 recs + 手工分批拉起了 36 服。这里把那套做法固化:
# 宿主机取自 Loki stream 的 host 标签(= classifyKey,实测 1910 → x3-prod-gs-030-sv-x3a3,与 kadmin 一致)。

RECOVER_PER_BATCH = 4


def plan_recover_batches(bases, host, per_batch):
    """手工分批(替代 batch_info):同宿主机的服不进同一批,每批不超过 per_batch 个服。"""
    batches = []
    for b in bases:
        for bt in batches:
            if len(bt) < per_batch and all(host[x] != host[b] for x in bt):
                bt.append(b)
                break
        else:
            batches.append([b])
    return batches


def _host_short(key):
    m = re.search(r"(gs-\d+)", key or "")
    return m.group(1).replace("-", "") if m else key


def cmd_recover(args):
    d = sys.modules["deploy_cli"]
    bases = list(dict.fromkeys(s.strip() for s in (args.servers or "").split(",") if s.strip()))
    if not bases:
        d.die("--servers 必填:要拉起的服号(play 端偶数 N,会同时带上 map N+1)")
    bad = [b for b in bases if not b.isdigit() or int(b) % 2]
    if bad:
        d.die("服号必须是 play 端偶数 N(map N+1 自动带上):%s" % ",".join(bad))
    if not args.tag:
        d.die("--tag 必填(镜像 tag;确认坏提交已修复后再拉起)")

    _no_running_order(d, args.env)

    by_type = R.parse_servers(d.ark(args.env, d.R_SERVERS, method="GET"))
    listed = [x for arr in by_type.values() for x in arr]
    ids = {str(x.get("id")) for x in listed}
    still = [b for b in bases if b in ids or str(int(b) + 1) in ids]
    if still:
        d.die("这些服还在可维护列表里,走正常的 run --servers(平台分批有校验):%s\n"
              "  recover 只用于已从列表消失、batch_info 报 ark_error_10012 的下线服" % ",".join(still))
    clusters = sorted({x.get("clusterName") for x in listed if x.get("clusterName")})
    cluster = args.cluster or (clusters[0] if len(clusters) == 1 else None)
    if not cluster:
        d.die("服列表里有多个集群 %s,用 --cluster 指定" % clusters)
    known = {x.get("classifyKey"): x.get("hostName") for x in listed if x.get("classifyKey")}

    print("\n=== 从 Loki host 标签反查宿主机(最近 %d 天)===" % args.loki_days)
    lab = V.LOKI[args.env]["env_label"]
    end = int(time.time())
    host, problems = {}, []
    for b in bases:
        seen = set()
        for sid in (b, str(int(b) + 1)):
            # gold Loki 的 series 查询窗口上限 1d1h(2026-10-15 实测 168h 被拒),按天往回查,查到即停
            for k in range(args.loki_days):
                try:
                    labs = V.loki_series(args.env, '{env="%s", serverid="%s"}' % (lab, sid),
                                         end - (k + 1) * 86400, end - k * 86400)
                except Exception as e:
                    d.die("Loki series 查询失败(%s):%s" % (sid, str(e)[:100]))
                hs = {x.get("host") for x in labs if x.get("host")}
                if hs:
                    seen |= hs
                    break
        if len(seen) != 1:
            problems.append("%s: host 标签 %s" % (b, sorted(seen) or "无(窗口内没日志,加大 --loki-days)"))
            continue
        host[b] = seen.pop()
        print("  %s → %s%s" % (b, host[b], "" if host[b] in known else "  ⚠ 列表里没有同宿主机的服,核对 kadmin"))
    if problems:
        d.die("宿主机反查不唯一,不提交:\n  " + "\n  ".join(problems))

    plan = plan_recover_batches(bases, host, args.per_batch)
    recs, batches = [], []
    for i, bt in enumerate(plan, 1):
        sids = []
        for b in bt:
            for sid, t in ((str(int(b) + 1), "MapService"), (b, "PlayService")):  # map 先 play 后
                recs.append({"id": sid, "areaId": None, "typeId": "", "typeName": t, "groupId": b, "groupName": b,
                             "status": "1", "dbCluster": "", "clusterName": cluster, "classifyKey": host[b],
                             "cn": "", "en": "%s_%s_%s" % (t, b, sid),
                             "hostName": known.get(host[b]) or _host_short(host[b]),
                             "containerName": "%s_%s_%s" % (cluster, t, sid)})
                sids.append({"id": sid, "typeName": t})
        batches.append({"batchType": 1, "batchNum": i, "serverIds": sids})

    pargs = argparse.Namespace(
        countdown="", cover_min=0, force_update=False, clear_zombie=False, close_ops_alert=False, command="",
        tag=args.tag, stop_in=args.stop_in, maintain_min=args.maintain_min, interval=args.interval,
        remark=args.remark or "x3-svr-deploy recover", region=args.region)
    payload = build_payload(d, args.env, recs, batches, pargs)
    print("\n=== 恢复维护单(跳过 batch_info,手工分批:同宿主机不同批、每批 ≤%d 服)===" % args.per_batch)
    print("  tag=%s  %d 个服 / %d 个 service / %d 批  集群=%s" % (args.tag, len(bases), len(recs), len(batches), cluster))
    _print_batches(payload)
    timeout = args.total_timeout or auto_timeout(payload["batches"])
    print("\n  盯盘总超时 %ds" % timeout)
    if R._active(args.env):
        print("\n  ℹ 本 env 有进行中的轮次:恢复单**不登记**为任何阶段;原阶段单的验活之后用 round verify-phase 重查")
    print("\n  ⚠ 风险:绕过了平台 batch_info 校验;recs 是手工构造的(dbCluster 为空 → 不能备份库)。"
          "只在服已从可维护列表消失时使用。")
    if args.env == "gold":
        print("  ⚠⚠ gold(线上):提交后会真的停服 / 起服。")

    if not getattr(args, "apply", False):
        B.enforce(args, "recover")
        print("\n[dry-run] 未加 --apply,**不会提交**。完整 payload:")
        print(json.dumps(d.mask_secrets(payload), ensure_ascii=False, indent=1)[:2500])
        return

    d.gold_write_guard(args.env, "recover 提交恢复维护单")
    B.enforce(args, "recover")
    r = d.ark(args.env, d.R_SUBMIT, body=payload)
    if not d.ok(r):
        d.die("提交失败 code=%s msg=%s" % (r.get("code"), r.get("message")))
    data = r.get("data")
    mid = data.get("id") if isinstance(data, dict) else data
    print("\n✔ 恢复维护单已创建,id=%s" % mid)
    d.state_put(args.env, "submit", {"ts": int(time.time()), "id": mid, "tag": args.tag, "recover": True})
    d.state_put(args.env, "notice_pref", getattr(args, "notify", "auto"))  # 拉起的服本来就是下线的,不发「即将停服」;完成 / 中止照发
    return _follow(d, args.env, mid, recs, payload["firstBatchStopTime"] / 1000, timeout, args.tag, args)


def register(sub, add):
    q = add("run", "提交 iGame 维护单 + 只读盯盘 + 逐 service 验活(X3 轮次门禁在提交前生效)", apply_=True, force=True)
    q.add_argument("--servers", help="服号,逗号分隔;PlayService 会自动带上配对的 MapService;轮次内可写 auto 按阶段自动算")
    q.add_argument("--tag", help="镜像 tag,如 dev / master")
    q.add_argument("--resume", help="续跑已存在的维护单 id(会话断了/卡住恢复后用)")
    q.add_argument("--stop-in", type=int, default=DEFAULT_STOP_IN_MIN, help="多少分钟后开始停服")
    q.add_argument("--maintain-min", type=int, default=DEFAULT_MAINTAIN_MIN,
                   help="每批维护时长(分钟,默认 2)—— 到点即放开登录(X3 按 maintainEndTime 拦)")
    q.add_argument("--interval", type=int, default=0, help="批次间隔(分钟,默认 0)")
    q.add_argument("--batch-limit", type=int, default=None,
                   help="每批 service 数上限(iGame 自动分批参数,1~500);不给取平台默认值")
    q.add_argument("--countdown", default="", help="停服前倒计时,如 5,3,1(分钟);空=不开")
    q.add_argument("--cover-min", type=int, default=0, help="保护罩时长(分钟),0=不开")
    q.add_argument("--clear-zombie", action="store_true", help="清理僵尸玩家(需项目组实现)")
    q.add_argument("--close-ops-alert", action="store_true", help="维护期间屏蔽运维报警")
    q.add_argument("--force-update", action="store_true", help="强更(所有批次最后统一放服)")
    q.add_argument("--command", default="", help="kadmin 启动自定义参数")
    q.add_argument("--remark", default="", help="备注")
    q.add_argument("--region", default="201", help="regionId")
    q.add_argument("--total-timeout", type=int, default=None,
                   help="盯盘总超时(秒);不给 = 最后一批放服时刻 - 现在 + 30 分钟")
    _closeout_args(q)
    q.add_argument("--operator", default="", help="部署前通知里的操作人(默认 git config user.name)")
    q.add_argument("--warmup", choices=("auto", "on", "off"), default="auto",
                   help="提交前镜像预热(默认 auto = dev 关、beta/gold 开;无 hostName / 失败只告警不拦)")
    q.add_argument("--warmup-wait", type=int, default=W.DEFAULT_WAIT_MIN, help="预热最多等几分钟(默认 10)")

    q = add("recover", "拉起已从可维护列表消失的下线服(跳过 batch_info,手工分批;宿主机取自 Loki host 标签)",
            apply_=True, force=True)
    q.add_argument("--servers", help="play 端服号(偶数 N),逗号分隔;map N+1 自动带上")
    q.add_argument("--tag", help="镜像 tag;确认坏提交已修复后再拉起")
    q.add_argument("--per-batch", type=int, default=RECOVER_PER_BATCH, help="每批最多几个服(默认 4)")
    q.add_argument("--stop-in", type=int, default=DEFAULT_STOP_IN_MIN, help="多少分钟后开始")
    q.add_argument("--maintain-min", type=int, default=DEFAULT_MAINTAIN_MIN, help="每批维护时长(分钟)")
    q.add_argument("--interval", type=int, default=0, help="批次间隔(分钟)")
    q.add_argument("--cluster", help="集群名;服列表只有一个集群时自动取")
    q.add_argument("--loki-days", type=int, default=7, help="反查宿主机的 Loki 回看天数(默认 7)")
    q.add_argument("--remark", default="", help="备注")
    q.add_argument("--region", default="201", help="regionId")
    q.add_argument("--total-timeout", type=int, default=None, help="盯盘总超时(秒);不给按时刻表推算")
    _closeout_args(q)
    return q


def _closeout_args(q):
    q.add_argument("--notify", choices=("auto", "on", "off"), default="auto",
                   help="钉钉发布群通知(部署前 / 完成 / 中止 / 监控结论):auto = 只 gold 发")
    q.add_argument("--record", choices=("auto", "on", "off"), default="auto",
                   help="Google Sheets「X3_服务器部署」登记:auto = 只 gold 登记")
    q.add_argument("--observe", default=O.DEFAULT_CHECKPOINTS,
                   help="部署完成后第几分钟做监控检查(默认 5,15,30;0 = 不监控)")


COMMANDS = {"run": cmd_run, "recover": cmd_recover}
