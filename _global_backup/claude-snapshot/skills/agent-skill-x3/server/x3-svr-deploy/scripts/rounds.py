#!/usr/bin/env python3
"""x3-svr-deploy 的 X3 业务层:六步轮次(round)、服号归并、验证服/导量服/kvkmap 分批计算。

子命令:round / pick-canary / split-kvkmap。底座(HTTP、状态文件、门禁)在 deploy_cli.py。
依据:references/x3-deploy-order.md。
"""

from __future__ import annotations

import argparse
import sys
import time


class _Deploy:
    """延迟代理:运行期反查 deploy_cli(作为 __main__ 运行时以别名注册),避免导入期循环依赖。"""

    def __getattr__(self, k):
        return getattr(sys.modules["deploy_cli"], k)


D = _Deploy()

# ---------------- 轮次(round):X3 全量部署的六步顺序 ----------------
# 来源:项目组口述 2026-09-23,详见 references/x3-deploy-order.md。
# 六步是**多张独立维护单顺序执行**(不是一张单的多批次)——受平台「一个项目组同一时段
# 只能处理一起停服维护」约束,每张单必须走到 END=10 才能发下一张。
PHASES = [
    ("kvkmap-1", "KvkMapService 第 1 批"),
    ("kvkmap-2", "KvkMapService 第 2 批"),
    ("center", "CenterService"),
    ("canary", "验证服(单台灰度)"),
    ("full", "全量(跳过验证服 + 导量服)"),
    ("flow", "原导量服"),
]
PHASE_KEYS = [p[0] for p in PHASES]
PHASE_NAME = dict(PHASES)

CANARY_OBSERVE_SECONDS = 300  # 验证服部完 → 全量,最小观察窗(查错误日志)
FLOW_DRAIN_SECONDS = 1800  # 切导量 → 部署原导量服,最小沉降窗

# 服号配对规则(项目组 2026-09-23 确认):
#   一个「服」= 两个 service,偶数 N = PlayService,N+1 = MapService。
#   例:2600(play) + 2601(map) 是同一个服;9998(play) + 9999(map) 同理。
#   /maintain/servers 返回的是 **service 粒度**(2600 和 2601 各一条),
#   所以凡是「按服数量算」「取最大服」「分批」都必须先归并成服,否则数量翻倍、批次拆对。
# 部署顺序:同一个服内先 map(N+1) 后 play(N)。
# 9998(play)+9999(map) = 审核服(项目组 2026-09-24 确认):不算业务服,不参与验证服 2/3 与
# 导量服「最大服号」的计算;但**可以部署,随时可能被部署**(gold 09-23 就在全量里部了)。
SPECIAL_SERVER_BASES = {"9998"}


# ---------------- round(跨维护单的轮次编排) ----------------
# 本地只存 iGame 没有的东西:轮次生命周期、阶段 → 维护单 id、验证服/导量服选择、
# 日志人工判定时间、切导量时间。每张单「到 END 没有 / 几点放服」一律实时问 iGame,不落本地。
#
# state[env]["rounds"] = [
#   {"id": "20260924-1730", "tag": "master", "status": "active|done|aborted",
#    "started": ts, "ended": ts|None, "note": "", "abort_reason": "",
#    "canary_server": "2600", "flow_server": "3900",
#    "phases": {"kvkmap-1": {"maintain_id": 701, "submitted": ts, "verified_ok_ts": ts}, ...},
#    "canary_log_ok_ts": ts, "canary_log_note": "", "flow_switched_ts": ts}
# ]
# 同一 env 同时只允许一个 active;六步全 END 自动收尾为 done;中途放弃用 round abort 留理由。

ROUND_ACTIVE, ROUND_DONE, ROUND_ABORTED = "active", "done", "aborted"


def _rounds(env):
    """读本 env 的轮次列表;遇到旧格式(单个 state["round"])先迁移成一条历史记录。"""
    lst = D.state_get(env, "rounds")
    legacy = D.state_get(env, "round")
    if legacy:
        phases = {k: {"maintain_id": (v or {}).get("maintain_id"), "submitted": (v or {}).get("end_ts")}
                  for k, v in (legacy.get("phases") or {}).items()}
        done = all(k in phases for k in PHASE_KEYS)
        entry = {
            "id": time.strftime("%Y%m%d-%H%M", time.localtime(legacy.get("ts") or 0)),
            "tag": legacy.get("tag"),
            "status": ROUND_DONE if done else ROUND_ABORTED,
            "started": legacy.get("ts"),
            "ended": int(time.time()),
            "note": "迁移自旧格式 state[round]",
            "abort_reason": "" if done else "旧格式迁移:六步未完成,自动作废",
            "canary_server": legacy.get("canary_server"),
            "flow_server": legacy.get("flow_server"),
            "phases": phases,
            "canary_log_ok_ts": legacy.get("canary_log_ok_ts"),
            "canary_log_note": legacy.get("canary_log_note"),
            "flow_switched_ts": legacy.get("flow_switched_ts"),
        }
        lst = (lst or []) + [entry]
        st = D.load_state()
        st.setdefault(env, {}).pop("round", None)
        st[env]["rounds"] = lst
        D.save_state(st)
        print(f"ℹ 旧格式轮次已迁移为历史记录({entry['status']}):tag={entry['tag']}")
    return lst or []


def _rounds_put(env, lst):
    D.state_put(env, "rounds", lst)


def _active(env):
    """当前进行中的轮次;没有返回 {}。"""
    for r in _rounds(env):
        if r.get("status") == ROUND_ACTIVE:
            return r
    return {}


def legacy(r):
    """升级前开的轮次:沿用原行为(不做改动分析门禁、不发通知、不做部署后监控),不在一轮中途改变行为。"""
    return bool(r) and not r.get("closed_loop")


def _save(env, r):
    lst = _rounds(env)
    for i, x in enumerate(lst):
        if x.get("id") == r.get("id"):
            lst[i] = r
            break
    else:
        lst.append(r)
    _rounds_put(env, lst)


def _order_end_status(data):
    """维护单详情 → (是否所有批次都到 END, 各批次 status)。

    判据取 batches[].status(MaintainBatchStatus),不取 /process 的操作日志 status
    (另一套枚举,见 _progress_once)。没有批次一律视为未结束。
    """
    if not isinstance(data, dict):
        return False, []
    sts = [b.get("status") for b in (data.get("batches") or [])]
    return bool(sts) and all(s == D.BATCH_TERMINAL for s in sts), sts


_DETAIL_CACHE = {}  # (env, mid) -> (ts, data):一次命令内避免对同一张单反复 GET


def _order_detail(env, mid, ttl=30):
    k = (env, str(mid))
    now = time.time()
    hit = _DETAIL_CACHE.get(k)
    if hit and now - hit[0] < ttl:
        return hit[1]
    data = D.ark(env, D.R_DETAIL, method="GET", path_args={"id": mid}).get("data") or {}
    _DETAIL_CACHE[k] = (now, data)
    return data


def _phase_state(env, r, key):
    """阶段状态,实时问 iGame:(maintain_id, 已全批 END?, 放服时间戳秒|None)。没发过单 → (None, False, None)。"""
    p = (r.get("phases") or {}).get(key) or {}
    mid = p.get("maintain_id")
    if not mid:
        return None, False, None
    o = _order_detail(env, mid)
    all_end, _ = _order_end_status(o)
    serving = [b.get("servingTime") for b in (o.get("batches") or []) if b.get("servingTime")]
    end_ts = max(serving) / 1000 if (all_end and serving) else None
    return mid, all_end, end_ts


def _phase_done(env, r, key):
    return _phase_state(env, r, key)[1]


def _next_phase(env, r):
    """下一个该跑的 phase;六步全 END 返回 None。"""
    for k in PHASE_KEYS:
        if not _phase_done(env, r, k):
            return k
    return None


def _verified(r, key):
    return bool(((r.get("phases") or {}).get(key) or {}).get("verified_ok_ts"))


def _unverified(env, r):
    """已全批 END 但 Loki 收尾验活还没通过的阶段。"""
    return [k for k in PHASE_KEYS if _phase_done(env, r, k) and not _verified(r, k)]


def _settle(env, r):
    """六步全 END 且全部验活通过时把轮次标 done(只写一次)。返回该轮次是否已完成。"""
    if r.get("status") != ROUND_ACTIVE:
        return r.get("status") == ROUND_DONE
    if _next_phase(env, r) is None and not _unverified(env, r):
        r["status"], r["ended"] = ROUND_DONE, int(time.time())
        _save(env, r)
        return True
    return False


def pending_restore(r):
    """auto 切过(或可能切过)导量、还没恢复:返回 {target, old_rate, new_rate[, maybe]};否则 None。
    「可能切过」= 原值已记但 switched 没写成(PUT 已生效但回读失败、或进程被杀),round abort / watchdog 也要提示。"""
    plan = (r or {}).get("auto") or {}
    if plan.get("restored_ts"):
        return None
    if plan.get("switched"):
        return plan["switched"]
    if plan.get("switch_old_rate") is not None:
        ch = plan.get("choices") or {}
        return {"target": str(ch.get("switch_target")), "old_rate": plan["switch_old_rate"],
                "new_rate": ch.get("switch_rate"), "maybe": True}
    return None


def plan_phases(by_type, biz, canary, flow):
    """六步各阶段部哪些 service / 服:kvkmap 按 id 均分两批,full = 业务服 − 验证服 − 导量服(审核服 9998 不在六步内)。"""
    kvk = _ids_of(by_type, "KvkMapService")
    half = (len(kvk) + 1) // 2
    return {
        "kvkmap-1": kvk[:half],
        "kvkmap-2": kvk[half:],
        "center": _ids_of(by_type, "CenterService"),
        "canary": [str(canary)],
        "full": [g["base"] for g in biz if g["base"] not in (str(canary), str(flow))],
        "flow": [str(flow)],
    }


def record_submitting(env, phase):
    """提交请求发出前先登记「提交中」:单号回来前 round status 不显示 ✗,免得被当成没提交。"""
    r = _active(env)
    if r and not ((r.get("phases") or {}).get(phase) or {}).get("maintain_id"):
        r.setdefault("phases", {})[phase] = {"submitting_ts": int(time.time())}
        _save(env, r)


def record_submit(env, phase, mid):
    """run 提交成功后登记:阶段 → 维护单 id。完成与否之后一律问 iGame。"""
    r = _active(env)
    if not r:
        return
    r.setdefault("phases", {})[phase] = {"maintain_id": mid, "submitted": int(time.time())}
    _save(env, r)


def record_verified(env, mid):
    """收尾验活通过后登记到该维护单所属的阶段。返回阶段 key;不属于进行中的轮次返回 None。"""
    r = _active(env)
    for k, p in (r.get("phases") or {}).items():
        if str((p or {}).get("maintain_id")) == str(mid):
            p["verified_ok_ts"] = int(time.time())
            _save(env, r)
            return k
    return None


def latest_mid(r):
    """轮次里最近提交的维护单:通知按它找本轮的 Sheets 登记行(轮次 done 之后也找得到)。"""
    ph = (r or {}).get("phases") or {}
    return next((ph[k]["maintain_id"] for k in reversed(PHASE_KEYS) if (ph.get(k) or {}).get("maintain_id")), None)


def recs_from_order(o):
    """从维护单详情还原 service 列表 —— 续跑 / attach / verify-phase 都靠它拿到这张单部了哪些服。"""
    out, seen = [], set()
    for b in (o or {}).get("batches") or []:
        for x in b.get("batchServers") or []:
            sid = str(x.get("serverId") or x.get("id"))
            t = x.get("serverTypeName") or x.get("typeName")
            if (sid, t) not in seen:
                seen.add((sid, t))
                out.append({"id": sid, "typeName": t})
    return out


def order_stop_ms(o):
    """维护单的首批停服时刻(毫秒):优先 firstBatchStopTime,缺了取各批 stopTime 最小值。"""
    o = o or {}
    stops = [b.get("stopTime") for b in o.get("batches") or [] if b.get("stopTime")]
    return o.get("firstBatchStopTime") or (min(stops) if stops else None)


PHASE_TYPE = {"kvkmap-1": "KvkMapService", "kvkmap-2": "KvkMapService", "center": "CenterService"}


def _pair_ids(base):
    base = str(base)
    return {base, str(int(base) + 1)} if base.isdigit() else {base}


def _base_of(rec):
    sid = str(rec.get("id"))
    return str(int(sid) - 1) if rec.get("typeName") == "MapService" and sid.isdigit() else sid


def phase_server_problems(env, r, phase, recs):
    """本单的 service 是否属于该阶段。返回 [(原因, 提示)];空 = 匹配。

    canary / flow 必须恰好是登记的那个服(play+map 一对);full 不得含验证服、导量服;
    kvkmap-1/2、center 必须全是对应类型。
    """
    ids = {str(x.get("id")) for x in recs}
    show = ",".join(sorted(ids, key=_numkey))
    want = PHASE_TYPE.get(phase)
    if want:
        bad = sorted({"%s(%s)" % (x.get("id"), x.get("typeName")) for x in recs if x.get("typeName") != want})
        if bad:
            return [(f"阶段 {phase} 只能部 {want},本单混入 {','.join(bad)}",
                     f"按类型拆单;KvkMap 两批见 split-kvkmap --env {env}")]
        return []

    canary, flow = r.get("canary_server"), r.get("flow_server")
    reg = f"pick-canary --env {env} → round set-servers --env {env} --canary <服号> --flow-server <服号>"
    out = []
    if phase in ("canary", "full") and not canary:
        out.append(("验证服未登记,无法校验本单服范围", reg))
    if phase in ("flow", "full") and not flow:
        out.append(("导量服未登记,无法校验本单服范围", reg))
    if out:
        return out

    if phase in ("canary", "flow"):
        base = canary if phase == "canary" else flow
        if ids != _pair_ids(base):
            out.append((f"阶段 {phase} 必须恰好是登记的服 {base}(service {','.join(sorted(_pair_ids(base)))}),"
                        f"本单是 {show}", f"--servers {base}"))
    elif phase == "full":
        hit = sorted({_base_of(x) for x in recs} & {str(canary), str(flow)}, key=_numkey)
        if hit:
            out.append((f"全量不得包含验证服 {canary} / 导量服 {flow},本单含 {','.join(hit)}",
                        "从 --servers 里去掉它们(验证服已在 canary 阶段部过,导量服留到 flow 阶段)"))
    return out


def _phase_blockers(env, key):
    """返回 [(原因, 提示)];空表示可以发这个 phase 的单。"""
    r = _active(env)
    if not r:
        return [("本 env 没有进行中的轮次", f"deploy_cli.py round start --env {env} --tag <镜像tag>")]
    idx = PHASE_KEYS.index(key)
    out = []

    # 1) 前序 phase 必须都发过单、全批 END(实时问 iGame)、且 Loki 收尾验活通过(铁律 1:END ≠ 服都起了)
    for prev in PHASE_KEYS[:idx]:
        mid, end, _ = _phase_state(env, r, prev)
        if not mid:
            out.append((f"前序阶段 {prev}({PHASE_NAME[prev]})还没发单", f"轮次内 run 会自动落到它:run --env {env} --tag <tag> --servers <该阶段的服>"))
        elif not end:
            out.append((f"前序阶段 {prev} 的维护单 {mid} 尚未全批 END",
                        f"等它跑完:deploy_cli.py process --env {env} --id {mid}"))
        elif not _verified(r, prev):
            out.append((f"前序阶段 {prev} 的维护单 {mid} 已 END,但 Loki 收尾验活未通过",
                        f"deploy_cli.py round verify-phase --env {env}(只查 Loki,gold 可用);"
                        f"或 run --env {env} --resume {mid} --apply(GOLD_WRITE_LOCKED 为 True 时 gold 不可用)"))

    # 2) canary → full:5 分钟观察窗(从 iGame 的放服时间算)+ 日志人工判定
    if key == "full":
        mid, end, c_end = _phase_state(env, r, "canary")
        if end:
            if c_end is None:
                out.append((f"验证服维护单 {mid} 缺 servingTime,算不出观察窗",
                            "在 iGame 核对放服时间后 --force --force-reason '<理由>'"))
            else:
                waited = int(time.time() - c_end)
                if waited < CANARY_OBSERVE_SECONDS:
                    out.append((f"验证服放服仅 {waited}s,不足 {CANARY_OBSERVE_SECONDS}s 观察窗",
                                f"再等 {CANARY_OBSERVE_SECONDS - waited}s"))
        if not r.get("canary_log_ok_ts"):
            out.append(("验证服的错误日志检查未标记通过",
                        f"deploy_cli.py verify --env {env} --since 600 --mark-ok "
                        f"(有 error 且已逐条看过加 --accept-errors;Loki 不可用才用 round log-ok --note '<看了什么>')"))

    # 3) full → flow:切导量(人工)+ 30 分钟沉降
    if key == "flow":
        sw = r.get("flow_switched_ts")
        if not sw:
            out.append(("「切导量」未标记完成(运营/人工操作,本 skill 不代做)",
                        f"运营切完导量后:deploy_cli.py round flow-switched --env {env}"))
        else:
            waited = int(time.time()) - int(sw)
            if waited < FLOW_DRAIN_SECONDS:
                out.append((f"切导量后仅 {waited}s,不足 {FLOW_DRAIN_SECONDS}s 沉降窗",
                            f"再等 {(FLOW_DRAIN_SECONDS - waited) // 60} 分钟"))
    return out


def _attach(env, r, args):
    """把网页上发的维护单登记为本轮下一阶段。服范围 / tag / 前序门禁与 run 同一套;只写本地,不碰 iGame。"""
    if not args.id:
        D.die("--id 必填:网页上发的维护单 id(current / history 可查)")
    mid = str(args.id).strip()
    nxt = _next_phase(env, r)
    if nxt is None:
        D.die(f"六步都已 END,没有可登记的阶段;收尾验活:round verify-phase --env {env}")
    used = [k for k, p in (r.get("phases") or {}).items() if str((p or {}).get("maintain_id")) == mid]
    if used:
        D.die(f"维护单 {mid} 已登记为阶段 {used[0]},不能重复登记")

    o = _order_detail(env, mid)
    recs = recs_from_order(o)
    if not recs:
        D.gate_die(f"维护单 {mid} 取不到 batchServers,无法校验服范围",
                   ["id 不对,或返回结构变了"], [f"show --env {env} --id {mid} 看原始返回"], forceable=False)
    ver = str(o.get("serverVersion") or "").strip()
    if ver and r.get("tag") and ver != str(r.get("tag")).strip():
        D.die(f"维护单 {mid} 的镜像 tag={ver} 与本轮 tag={r.get('tag')} 不一致;确实要换 tag 先 round abort")
    end, _ = _order_end_status(o)
    print(f"维护单 {mid}:tag={ver or '?'}  {'已全批 END' if end else '未全批 END'}  "
          f"{len(recs)} 个 service:{','.join(x['id'] for x in recs)}")
    print(f"  → 作为轮次 {r.get('id')} 的阶段 {nxt}({PHASE_NAME[nxt]})")

    reasons = phase_server_problems(env, r, nxt, recs) + _phase_blockers(env, nxt)
    # gold tag 常年 master,tag 区分不了新旧单:本轮的单首批停服必须晚于轮次开始与前序阶段放服,
    # 否则旧的已 END 单会被登记上来,verify-phase 再拿旧日志判通过,门禁误放行下一阶段
    floor = int(r.get("started") or 0)
    i = PHASE_KEYS.index(nxt)
    if i:
        floor = max(floor, int(_phase_state(env, r, PHASE_KEYS[i - 1])[2] or 0))
    stop_ms = order_stop_ms(o)
    if not stop_ms or stop_ms / 1000 < floor:
        when = time.strftime("%m-%d %H:%M", time.localtime(stop_ms / 1000)) if stop_ms else "未知"
        reasons.append((f"维护单 {mid} 首批停服 {when} 早于本轮开始 / 前序阶段放服 "
                        f"{time.strftime('%m-%d %H:%M', time.localtime(floor))},不是本轮发的单",
                        "填本轮在网页上新发的单号(history --env 查);确认无误才 --force --force-reason"))
    cur = ((r.get("phases") or {}).get(nxt) or {}).get("maintain_id")
    if cur:
        reasons.append((f"阶段 {nxt} 已登记维护单 {cur}(未全批 END)",
                        f"只有原单已中断、网页重发了新单才替换:核对 {cur} 后 --force --force-reason '<为什么替换>'"))
    if reasons and not D._force_ok(args, f"round attach 维护单 {mid} 作为 {nxt}"):
        D.gate_die(f"维护单 {mid} 不能登记为阶段 {nxt}",
                   [why for why, _ in reasons], [hint for _, hint in reasons] + [f"看全貌:round status --env {env}"])
    # 网页发单工具拦不住,只能在登记时补查:单子已经发了,这里确认它拉的 master 仍是冻结时确认的构建
    D.build_gate.enforce(argparse.Namespace(**{**vars(args), "tag": ver}), f"round attach 维护单 {mid}")

    if not D.need_apply(args, f"登记维护单 {mid} → 阶段 {nxt}(只写本地轮次记录)"):
        return
    r.setdefault("phases", {})[nxt] = {"maintain_id": int(mid) if mid.isdigit() else mid,
                                       "submitted": int(time.time()), "attached": True}
    _save(env, r)
    print(f"✔ 已登记:阶段 {nxt} = 维护单 {mid}")
    print(f"  ▶ 跟进度:process --env {env} --id {mid};全批 END 后:round verify-phase --env {env}")


def _verify_phases(env, r, args):
    """对已 END 未验活的阶段逐 service 确认起服(锚点 + 宽限重查 + 对端旁证),通过即登记。

    只读 iGame / Loki、只写本地 —— 网页发单(attach)或 gold 锁上(run --resume --apply 不可用)时靠它补验活。
    --accept-missing:人工确认「查不到锚点也查不到旁证、但确实已起」的 service,--note 必填并留痕;
    执行时先重查,只对仍是 missing 的生效,Start Failed / 已 ok / Loki 查询失败的一律拒绝。
    """
    todo = _unverified(env, r)
    if not todo:
        print("没有待验活的阶段(已 END 的都验过了;未 END 的等跑完再来)")
        return
    accept = [s.strip() for s in (getattr(args, "accept_missing", "") or "").split(",") if s.strip()]
    note = (getattr(args, "note", "") or "").strip()
    if accept and not note:
        D.die("--accept-missing 必须配 --note '<佐证:看了什么日志 / 页面,为什么认定已起>'")

    results, failed = {}, []
    for k in todo:
        mid = r["phases"][k]["maintain_id"]
        o = _order_detail(env, mid)
        recs, stop_ms = recs_from_order(o), order_stop_ms(o)
        print(f"=== {k} 维护单 {mid}:逐 service 确认起服 ===")
        if not recs or not stop_ms:
            print(f"  ✗ 维护单缺 batchServers / stopTime,无法验活;show --env {env} --id {mid} 看原始返回")
            failed.append(k)
            continue
        det = D.pipeline.verify_detail(sys.modules["deploy_cli"], env, recs, stop_ms / 1000)
        for _, ln in det.values():
            print(ln)
        results[k] = det

    seen = {sid: v for det in results.values() for sid, (v, _) in det.items()}
    if accept:
        unknown = [s for s in accept if s not in seen]
        if unknown:
            D.die(f"--accept-missing 里的 {','.join(unknown)} 不属于待验活阶段的维护单")
        wrong = [f"{s}={seen[s]}" for s in accept if seen[s] != "missing"]
        if wrong:
            D.die(f"--accept-missing 只对重查后仍 missing 的 service 生效,这些不是:{','.join(wrong)}"
                  "(failed 必须处理;ok 不需要确认;error 是 Loki 查不了,先恢复查询)")

    for k, det in results.items():
        if any(v != "ok" and s not in accept for s, (v, _) in det.items()):
            failed.append(k)
            continue
        acc = [s for s in det if s in accept]
        if acc:
            st = D.load_state()
            st.setdefault("_force_log", []).append({"ts": int(time.time()), "env": env, "reason": note,
                                                    "what": f"{env} verify-phase {k} 人工确认 missing {','.join(acc)}"})
            D.save_state(st)
        cur = _active(env)
        cur["phases"][k]["verified_ok_ts"] = int(time.time())
        if acc:
            cur["phases"][k]["verified_note"] = f"人工确认 missing {','.join(acc)}:{note}"
        _save(env, cur)
        print(f"  ✔ {k} 验活通过,已登记" + (f"(人工确认 {','.join(acc)},已留痕)" if acc else ""))
    if failed:
        print(f"\n⛔ {','.join(failed)} 收尾验活未通过 —— 逐服定位:verify --env {env} --server <服号>;"
              f"服起来后重跑 round verify-phase;确认已起但日志查不到:"
              f"round verify-phase --env {env} --accept-missing <服号> --note '<佐证>'")
        sys.exit(2)
    last = r["phases"][todo[-1]]["maintain_id"]
    if _settle(env, _active(env)):
        print("\n✔ 六步全部 END 且验活通过,本轮已自动收尾(done)。")
        D.observe.finish(sys.modules["deploy_cli"], env, last, [], time.time(), args)


def cmd_round(args):
    env, act = args.env, args.action

    if act == "start":
        if not args.tag:
            D.die("--tag 必填(本轮要部署的镜像 tag,X3 gold 线常年 master)")
        cur = _active(env)
        if cur and not _settle(env, cur):
            D.gate_die(
                f"{env} 已有进行中的轮次 {cur.get('id')}",
                [f"tag={cur.get('tag')},下一步是 {_next_phase(env, cur) or 'round verify-phase(收尾验活)'}"],
                [f"确认要放弃它:deploy_cli.py round abort --env {env} --reason '<为什么>'"],
                forceable=False,
            )
        r = {"id": time.strftime("%Y%m%d-%H%M"), "tag": args.tag, "status": ROUND_ACTIVE,
             "started": int(time.time()), "ended": None, "note": args.note or "", "phases": {},
             "closed_loop": True}
        _save(env, r)
        print(f"✔ 已开启轮次 {r['id']}:env={env} tag={args.tag}")
        print(f"   ▶ 六步顺序:{' → '.join(PHASE_KEYS)}")
        print(f"   ▶ 每步:run --env {env} --tag {args.tag} --servers <该阶段的服> --apply;有轮次时 run 自动就是下一阶段,提交即登记")
        print(f"   ▶ 这期间 {env} 只做这一轮的事;要发无关的单先 round abort")
        return

    if act == "history":
        lst = _rounds(env)
        if not lst:
            print(f"{env} 没有任何轮次记录")
            return
        for r in lst:
            n = sum(1 for k in PHASE_KEYS if (r.get("phases") or {}).get(k, {}).get("maintain_id"))
            why = r.get("abort_reason") or r.get("note") or ""
            print(f"{r.get('id')}  {r.get('status', ''):8} tag={r.get('tag')}  "
                  f"开始 {D._ago(r.get('started'))}  已发 {n}/6 张单  {why}")
        return

    r = _active(env)
    if not r and act == "status":
        print(f"{env} 没有进行中的轮次。开一轮:round start --env {env} --tag <t>;历史:round history")
        return
    if not r:
        D.die(f"{env} 没有进行中的轮次,先 `round start --env {env} --tag <t>`(历史:round history)")

    if act == "abort":
        if not args.reason:
            D.die("--reason 必填:为什么放弃这一轮(留在历史记录里)")
        r["status"], r["ended"], r["abort_reason"] = ROUND_ABORTED, int(time.time()), args.reason
        _save(env, r)
        D.record.on_event(env, next((p["maintain_id"] for p in (r.get("phases") or {}).values() if p), None),
                          "已中止", "round abort:" + args.reason)
        sw = pending_restore(r)
        if sw:
            print(f"   ⚠⚠ 本轮{'可能' if sw.get('maybe') else ''}切过导量还没恢复:到 iGame 导量管理把 {sw['target']} 的权重"
                  f"改回 {sw.get('old_rate')}(或 auto --env {env} --restore-flow --apply)")
        print(f"✔ 轮次 {r.get('id')} 已作废:{args.reason}")
        print("   ⚠ 只改本地轮次记录,不影响 iGame 上任何维护单;进行中的单请自行 process / interrupt。")
        D.build_gate.remind(env)
        return

    if act == "log-ok":
        if not _phase_done(env, r, "canary"):
            D.die("验证服(canary)的维护单还没全批 END(或还没发),不能标记日志通过")
        if not (args.note or "").strip():
            D.die("--note 必填:log-ok 是绕过 verify --mark-ok 的人工旁路,必须写明看了什么、为什么放行")
        r["canary_log_ok_ts"] = int(time.time())
        r["canary_log_note"] = "人工:" + args.note.strip()
        _save(env, r)
        print("✔ 已人工标记:验证服错误日志检查通过(留痕:%s)" % args.note.strip())
        print("   ⚠ 默认应走 verify --env %s --mark-ok(机器查锚点 + 列 error);这条只在 Loki 不可用或人已逐条看过日志时用。" % env)
        return

    if act == "flow-switched":
        if not _phase_done(env, r, "full"):
            D.die("全量(full)的维护单还没全批 END(或还没发),切导量标记无意义")
        r["flow_switched_ts"] = int(time.time())
        _save(env, r)
        print("✔ 已标记:导量已切走(运营人工操作)")
        print(f"   ⏳ 需等 {FLOW_DRAIN_SECONDS // 60} 分钟沉降,之后才能部署原导量服")
        return

    if act == "set-servers":
        if args.canary:
            r["canary_server"] = args.canary
        if args.flow_server:
            r["flow_server"] = args.flow_server
        _save(env, r)
        print(f"✔ canary={r.get('canary_server')}  导量服={r.get('flow_server')}")
        return

    if act == "attach":
        _attach(env, r, args)
        return

    if act == "verify-phase":
        _verify_phases(env, r, args)
        return

    # status
    print(f"=== 轮次 {r.get('id')}({env})===")
    print(f"tag: {r.get('tag')}   开始于 {D._ago(r.get('started'))}")
    if legacy(r):
        mids = ",".join(str(p["maintain_id"]) for p in (r.get("phases") or {}).values() if (p or {}).get("maintain_id"))
        print(f"ℹ 本轮是闭环功能上线前开的:不做改动分析门禁、不发通知、收尾不做部署后监控与 Sheets 登记(不在一轮中途改行为)。\n"
              f"  要补:部署后监控 observe --env {env} --mid {mids or '<各阶段单号>'} --apply;逐服核对 audit --env {env} --mid <单号>")
    print(f"验证服: {r.get('canary_server') or '未定(见 pick-canary)'}   "
          f"导量服: {r.get('flow_server') or '未定'}")
    print()
    for i, k in enumerate(PHASE_KEYS, 1):
        mid, end, end_ts = _phase_state(env, r, k)
        if not mid:
            sub = ((r.get("phases") or {}).get(k) or {}).get("submitting_ts")
            print(f"  {i}. {k:<10} " + (f"⏳ 提交中({D._ago(sub)},单号未回;久不变则 history 核对是否已建单)"
                                        if sub else f"✗ {PHASE_NAME[k]}"))
        elif end:
            when = D._ago(int(end_ts)) if end_ts else "时间未知"
            vf = "验活 ✔" if _verified(r, k) else "验活 ✗(round verify-phase)"
            print(f"  {i}. {k:<10} ✔ END  放服 {when}  维护单={mid}  {vf}")
        else:
            print(f"  {i}. {k:<10} ⏳ 进行中  维护单={mid}  (process --id {mid})")
    if r.get("canary_log_ok_ts"):
        print(f"\n  验证服日志检查 ✔ {D._ago(r['canary_log_ok_ts'])}")
    if r.get("flow_switched_ts"):
        print(f"  切导量       ✔ {D._ago(r['flow_switched_ts'])}")

    print("\n--- 下一步 ---")
    if _settle(env, r):
        print("  ✔ 六步全部 END,本轮已自动收尾(done)。")
        return
    nxt = _next_phase(env, r)
    if nxt is None:
        print(f"  六步全部 END,但 {','.join(_unverified(env, r))} 的 Loki 收尾验活未通过")
        print(f"  ▶ round verify-phase --env {env};通过后本轮自动收尾")
        return
    blockers = _phase_blockers(env, nxt)
    print(f"  阶段 {nxt}({PHASE_NAME[nxt]})")
    if blockers:
        print("  ⛔ 暂时不能跑:")
        for why, hint in blockers:
            print(f"     ✗ {why}")
            print(f"       ▶ {hint}")
    else:
        print(f"  ✅ 可以发单:run --env {env} --tag {r.get('tag')} --servers <该阶段的服> --apply(自动作为 {nxt})")


def _numkey(s):
    return (0, int(s)) if str(s).isdigit() else (1, 0)


def group_servers(ids):
    """把 service id 列表归并成「服」。

    规则(项目组 2026-09-23 确认):偶数 N = play,N+1 = map,两者同属一个服,服号取 N。
    落单的 id(伙伴不在列表里)原样保留并标 orphan,**不硬凑**——宁可报出来让人看,
    也不要自作主张把不成对的当成一个服。

    返回 [{base, play, map, orphan}],按服号数值排序。
    """
    s = {str(i) for i in ids}
    seen, groups = set(), []
    for i in sorted(s, key=_numkey):  # 数值序保证偶数 N 先于 N+1 被处理
        if i in seen:
            continue
        seen.add(i)
        if not i.isdigit():
            groups.append({"base": i, "play": i, "map": None, "orphan": True})
            continue
        n = int(i)
        if n % 2 == 0:
            partner = str(n + 1)
            if partner in s:
                seen.add(partner)
                groups.append({"base": i, "play": i, "map": partner, "orphan": False})
            else:
                groups.append({"base": i, "play": i, "map": None, "orphan": True})
        else:
            # 奇数且其 play 伙伴(n-1)不在列表里 —— 孤立的 map 端
            groups.append({"base": i, "play": None, "map": i, "orphan": True})
    return groups


def deploy_ids(g):
    """一个服要部的 service id,按部署顺序:先 map 后 play。"""
    return [x for x in (g.get("map"), g.get("play")) if x]


def parse_servers(resp):
    """解析 /maintain/servers 的返回 → {typeName: [entry, ...]}。

    实测结构(2026-09-23 beta),**与官方文档描述不同**:
      data = {"<clusterName>": {"<typeName>": [ {...}, ... ], ...}, ...}
    两层嵌套(集群 → 类型),不是扁平数组;字段名是 camelCase
    (typeName / groupId / dbCluster / classifyKey / hostName / containerName),
    不是文档写的 snake_case(type_name / db_cluster / classify_key)。
    多集群时同类型合并。
    """
    data = resp.get("data")
    if not isinstance(data, dict) or not data:
        D.die(f"服列表返回结构异常(code={resp.get('code')} msg={resp.get('message')});"
            f"跑 `servers` 看原始返回")
    by_type = {}
    for _cluster, types in data.items():
        if not isinstance(types, dict):
            continue
        for tname, arr in types.items():
            if isinstance(arr, list):
                by_type.setdefault(tname, []).extend(arr)
    if not by_type:
        D.die("服列表解析后为空,结构可能又变了;跑 `servers` 看原始返回")
    return by_type


def _ids_of(by_type, tname):
    return sorted({str(x.get("id")) for x in by_type.get(tname, [])}, key=_numkey)


def game_servers(by_type):
    """把 PlayService + MapService 归并成「服」。

    ⚠ **只有 Play/Map 成对**(偶 N=play, N+1=map)。KvkMapService / CenterService /
    Gate / Door 都是独立服务,**不参与配对** —— 实测 beta 的 KvkMapService 是
    900/930/950(全偶数但没有 901/931/951),按偶数配对会配出不存在的服。
    """
    plays = _ids_of(by_type, "PlayService")
    maps = set(_ids_of(by_type, "MapService"))
    groups = []
    for p in plays:
        partner = str(int(p) + 1) if p.isdigit() else None
        if partner and partner in maps:
            groups.append({"base": p, "play": p, "map": partner, "orphan": False})
        else:
            groups.append({"base": p, "play": p, "map": None, "orphan": True})
    # 没有对应 play 的孤立 map
    paired = {g["map"] for g in groups if g["map"]}
    for m in sorted(maps - paired, key=_numkey):
        groups.append({"base": m, "play": None, "map": m, "orphan": True})
    groups.sort(key=lambda g: _numkey(g["base"]))
    return groups


def _server_ids(env, raw=None):
    """返回 (by_type, 业务服groups, 被排除的特殊服groups)。"""
    r = raw if raw is not None else D.ark(env, D.R_SERVERS, method="GET")
    by_type = parse_servers(r)
    groups = game_servers(by_type)
    biz = [g for g in groups if g["base"] not in SPECIAL_SERVER_BASES]
    special = [g for g in groups if g["base"] in SPECIAL_SERVER_BASES]
    return by_type, biz, special


def _g_str(g):
    """服的可读表示:2600(play)+2601(map)"""
    parts = []
    if g.get("play"):
        parts.append(f"{g['play']}(play)")
    if g.get("map"):
        parts.append(f"{g['map']}(map)")
    s = "+".join(parts)
    return s + "  ⚠落单" if g.get("orphan") else s


def cmd_pick_canary(args):
    """验证服 = **游戏服**数量的 2/3;导量服 = 排除 9998 后的最大服号。

    游戏服 = PlayService + 其配对的 MapService。KvkMap/Center/Gate/Door 不算游戏服。
    """
    by_type, biz, special = _server_ids(args.env)
    n = len(biz)
    if n == 0:
        D.die("没解析出任何游戏服(PlayService)")

    idx = min(max(int(n * 2 / 3), 0), n - 1)
    canary, flow = biz[idx], biz[-1]

    print("各类型服务数量:")
    for tname in sorted(by_type):
        ids = _ids_of(by_type, tname)
        print("  %-16s %2d 个: %s" % (tname, len(ids), ",".join(ids)))

    if special:
        print("\n排除非业务服:%s" % ", ".join(_g_str(g) for g in special))
    orphans = [g for g in biz if g["orphan"]]
    if orphans:
        print("\n⚠ %d 个服没配上对,已按单个计入,核一眼:" % len(orphans))
        for g in orphans[:10]:
            print("     %s" % _g_str(g))

    print("\n游戏服(Play+Map 配对)%d 个" % n)
    print()
    print("  ▶ 验证服(第 %d/%d 个):  %s" % (idx + 1, n, _g_str(canary)))
    print("       部署顺序:%s   (先 map 后 play)" % " → ".join(deploy_ids(canary)))
    print("  ▶ 导量服(最大服号):     %s" % _g_str(flow))
    print("       部署顺序:%s" % " → ".join(deploy_ids(flow)))

    lo, hi = max(0, idx - 3), min(n, idx + 4)
    print("\n验证服邻近候选(第 %d~%d 个):%s"
          % (lo + 1, hi, ", ".join(g["base"] for g in biz[lo:hi])))
    print("\n登记:deploy_cli.py round set-servers --env %s --canary %s --flow-server %s"
          % (args.env, canary["base"], flow["base"]))
    print("  ⚠ 导量服按「最大服号」推断;真实导量状态请在 iGame 核对后再定。")


def cmd_split_kvkmap(args):
    """KvkMapService 按 id 均分两批(项目组 2026-09-23 确认的分批依据)。

    ⚠ KvkMapService **不参与 play/map 配对**(实测 beta 是 900/930/950,全偶数但没有
    901/931/951),所以这里按单个 service 均分,不做归并。
    """
    if args.servers:
        ids = sorted({s.strip() for s in args.servers.split(",") if s.strip()}, key=_numkey)
        src = "--servers"
    else:
        by_type = parse_servers(D.ark(args.env, D.R_SERVERS, method="GET"))
        ids = _ids_of(by_type, "KvkMapService")
        src = "/maintain/servers 的 KvkMapService 段"
        if not ids:
            D.die("服列表里没有 KvkMapService。用 --servers 显式给,"
                "或先跑 `servers` 看有哪些 typeName")

    n = len(ids)
    if n < 2:
        D.die("只有 %d 个 KvkMapService,不够分两批" % n)

    half = (n + 1) // 2  # 奇数时第 1 批多一个
    b1, b2 = ids[:half], ids[half:]

    print("KvkMapService 共 %d 个(来源:%s),按 id 均分两批" % (n, src))
    print("\n批 1(%d 个):%s" % (len(b1), ",".join(b1)))
    print("  批 2(%d 个):%s" % (len(b2), ",".join(b2)))
    print("\n发单:")
    print("    deploy_cli.py run --env %s --tag <tag> --servers %s   # 轮次内自动作为 kvkmap-1" % (args.env, ",".join(b1)))
    print("    deploy_cli.py run --env %s --tag <tag> --servers %s   # 轮次内自动作为 kvkmap-2" % (args.env, ",".join(b2)))



# ---------------- 注册 ----------------


def register(sub, add):
    q = add("round", "轮次编排:X3 六步顺序发单的跨维护单状态(阶段完成与否实时问 iGame)", apply_=True, force=True)
    q.add_argument(
        "action",
        nargs="?",
        default="status",
        choices=("status", "start", "abort", "history", "log-ok", "flow-switched", "set-servers",
                 "attach", "verify-phase"),
    )
    q.add_argument("--id", help="attach 用:网页上发的维护单 id,登记为本轮下一阶段(不加 --apply 只打印)")
    q.add_argument("--tag", help="start 用:本轮镜像 tag")
    q.add_argument("--reason", default="", help="abort 用:为什么放弃这一轮(必填,留历史)")
    q.add_argument("--canary", help="set-servers 用:验证服服号")
    q.add_argument("--flow-server", help="set-servers 用:导量服服号")
    q.add_argument("--note", default="",
                   help="start 用:备注;log-ok / verify-phase --accept-missing 用:必填,写明人工看了什么、为什么放行")
    q.add_argument("--accept-missing", default="",
                   help="verify-phase 用:人工确认已起但查不到锚点与旁证的 service id(逗号分隔),须配 --note")
    q.add_argument("--observe", default="5,15,30",
                   help="verify-phase 让本轮收尾时:部署后第几分钟做监控检查(默认 5,15,30,约 30 分钟,要后台跑;0 = 不监控)")

    add("pick-canary", "算验证服(数量 2/3)与导量服(排除 9998/9999 的最大 id)")

    q = add("split-kvkmap", "KvkMapService 按 id 均分两批")
    q.add_argument("--servers", help="逗号分隔的 kvkmap 服号;不给则从服列表按 type_name 筛")
    return sub


COMMANDS = {
    "round": cmd_round,
    "pick-canary": cmd_pick_canary,
    "split-kvkmap": cmd_split_kvkmap,
}
