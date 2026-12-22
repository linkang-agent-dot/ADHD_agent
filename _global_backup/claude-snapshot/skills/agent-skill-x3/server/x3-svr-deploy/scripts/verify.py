#!/usr/bin/env python3
"""x3-svr-deploy 的日志验活:Loki 配置、重启锚点、验证服 error 扫描。

子命令:verify。pipeline.py 的收尾验活复用这里的 loki_query / 锚点。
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

import rounds

# Loki(与 server/x3-logcli、hotfix_cli.py 同一套;gold 的 env 标签是 prod)
LOKI = {
    "dev": {
        "addr": "https://loki-query-cn.tap4fun.com",
        "org": "1090:x3:9a0d24f0",  # dev 用冒号
        "env_label": "dev",
    },
    "beta": {
        "addr": "http://47.254.84.111:3100",
        "org": "1090-x3-9a0d24f0",  # beta/prod 用连字符
        "env_label": "beta",
    },
    "gold": {
        "addr": "http://47.254.84.111:3100",
        "org": "1090-x3-9a0d24f0",
        "env_label": "prod",
    },
}

# 重启锚点 —— 2026-09-23 在 beta 用真实部署(维护单 658, 服 330/331)标定。
#   日志原文:
#     ******** Server Stop Success ********
#     ******** Server Start Success ********
#   ⚠ LogQL 的 |= 是**大小写敏感**的。早先我试过 "server stop"(小写)、"SERVER STOP"、
#     "Server stop",全 0 条,据此错判「不存在」;真实措辞是 "Server Stop Success"。
#     小写 "server start" 能命中,但那是 "Telnet server started" 的子串,是误命中。
#   一次完整循环(331,实测):
#     stopping ... 18:00:23 → Server Stop Success 18:00:29
#     → Telnet server started 18:00:31 → Server Start Success 18:00:35
#   选 *Success 这两条而不是 stopping/Telnet:它们是**明确的成功标记**,
#   "stopping ..." 只说明开始停、不代表停干净。
ANCHOR_STOP = "Server Stop Success"
ANCHOR_START = "Server Start Success"
RESTART_ANCHORS = [ANCHOR_STOP, ANCHOR_START]
# 起服失败锚点 —— 2026-10-15 gold 维护单 1924 实测:坏镜像下 36 服报此行(伴随 InitReload md5),
# iGame autoException=0 全程不报,只有 Loki 看得到。
ANCHOR_START_FAILED = "Server Start Failed"
# 起服旁证:同服对端在连上它时打「OnServiceUp, ServerID: 2300, ServiceType: MapService, ServiceID: 2301」
# (2026-10-15 gold 实测 play/map 两端互打)。只用于自身 Start Success 采集迟到时佐证,不覆盖 Start Failed。
ANCHOR_SERVICE_UP = "OnServiceUp"


# ---------------- verify(验证服日志检查) ----------------


def loki_query(env, query, start, end, limit=500, timeout=90):
    lk = LOKI[env]
    cmd = [
        "curl", "-s", "--max-time", str(timeout), "-G",
        f"{lk['addr']}/loki/api/v1/query_range",
        "-H", f"X-Scope-OrgID: {lk['org']}",
        "--data-urlencode", f"query={query}",
        "--data-urlencode", f"start={start}000000000",
        "--data-urlencode", f"end={end}000000000",
        "--data-urlencode", f"limit={limit}",
    ]
    r = subprocess.run(cmd, capture_output=True)
    try:
        d = json.loads(r.stdout.decode("utf-8", errors="replace"))
    except ValueError:
        raise RuntimeError(f"loki 返回非 JSON: {r.stdout[:200]!r}")
    if d.get("status") != "success":
        raise RuntimeError(f"loki query failed: {json.dumps(d)[:300]}")
    rows = []
    for s in d.get("data", {}).get("result", []):
        stream = s.get("stream", {})
        for ts, line in s.get("values", []):
            rows.append((int(ts), stream, line.strip()))
    rows.sort(key=lambda x: x[0])
    return rows


def loki_series(env, match, start, end):
    """Loki /series:返回命中 stream 的标签集合列表。recover 用它从 host 标签反查服所在宿主机。"""
    lk = LOKI[env]
    cmd = [
        "curl", "-s", "--max-time", "60", "-G",
        f"{lk['addr']}/loki/api/v1/series",
        "-H", f"X-Scope-OrgID: {lk['org']}",
        "--data-urlencode", f"match[]={match}",
        "--data-urlencode", f"start={start}000000000",
        "--data-urlencode", f"end={end}000000000",
    ]
    r = subprocess.run(cmd, capture_output=True)
    try:
        d = json.loads(r.stdout.decode("utf-8", errors="replace"))
    except ValueError:
        raise RuntimeError(f"loki 返回非 JSON: {r.stdout[:200]!r}")
    if d.get("status") != "success":
        raise RuntimeError(f"loki series failed: {json.dumps(d)[:300]}")
    return d.get("data") or []


def _ts(ns):
    return time.strftime("%H:%M:%S", time.localtime(ns / 1e9))


def cmd_verify(args):
    """验证服部署后的日志检查:两个重启锚点 + error 扫描。

    判据由项目组 2026-09-23 给定:「看 server stop / server start,另外看下 error log 情况」。
    """
    env_label = LOKI[args.env]["env_label"]
    r = rounds._active(args.env)
    server = args.server or r.get("canary_server")
    if not server:
        D.die("--server 必填(或先 `round set-servers --canary <id>` 登记验证服)")

    end = int(time.time())
    start = end - args.since
    floor_ns = None  # --mark-ok 时:锚点必须晚于验证服维护单的首批停服时刻,早于它的是别的重启
    if args.mark_ok:
        if not r:
            D.die("没有进行中的轮次,无法标记")
        canary = r.get("canary_server")
        if canary and str(server) != str(canary):
            D.die(f"--mark-ok 只能标记登记的验证服 {canary},本次查的是 {server}")
        mid, c_end, _ = rounds._phase_state(args.env, r, "canary")
        if not c_end:
            D.die("验证服(canary)的维护单还没全批 END(或还没发),不能标记日志通过")
        stop_ms = rounds.order_stop_ms(rounds._order_detail(args.env, mid))
        if not stop_ms:
            D.gate_die(f"验证服维护单 {mid} 缺 firstBatchStopTime / stopTime,算不出本次部署的日志窗口",
                       ["窗口起点必须锚定本单停服时刻,否则更早的重启会被当成本次通过"],
                       [f"show --env {args.env} --id {mid} 看原始返回"], forceable=False)
        start = int(stop_ms / 1000) - 60
        floor_ns = stop_ms * 1_000_000

    # 一个服 = play(N) + map(N+1),两边都要验
    svc_ids = [str(server)]
    if str(server).isdigit() and int(server) % 2 == 0:
        svc_ids.append(str(int(server) + 1))

    print(f"=== 验证服 {server} 日志检查({args.env} / env={env_label})===")
    if floor_ns:
        print(f"窗口:验证服维护单 {mid} 首批停服 {_ts(floor_ns)} 前 60s 至今(--mark-ok 时 --since 不生效);"
              f"覆盖 service:{', '.join(svc_ids)}\n")
    else:
        print(f"窗口:最近 {args.since // 60} 分钟;覆盖 service:{', '.join(svc_ids)}\n")

    anchors_ok = True
    for sid in svc_ids:
        s = f'env="{env_label}", type="app/v1", serverid="{sid}"'
        last = {}
        for kw in RESTART_ANCHORS:
            try:
                rows = loki_query(args.env, "{" + s + '} |= "' + kw + '"', start, end, limit=50)
            except Exception as e:
                print(f"  ✗ [{sid}] 查「{kw}」失败:{e}")
                anchors_ok = False
                continue
            if rows:
                mods = sorted({r[1].get("module", "?") for r in rows})
                last[kw] = rows[-1][0]
                print(f"  ✔ [{sid}] 「{kw}」{len(rows)} 条,最近 {_ts(rows[-1][0])}"
                      f"  module={','.join(mods)}")
            else:
                print(f"  ✗ [{sid}] 「{kw}」窗口内 0 条 —— 没真重启,或窗口太短")
                anchors_ok = False
        # 顺序校验:停必须早于起,否则是「停了没起来」
        if len(last) == 2 and last[ANCHOR_STOP] > last[ANCHOR_START]:
            print(f"  ✗ [{sid}] 停机({_ts(last[ANCHOR_STOP])})晚于启动"
                  f"({_ts(last[ANCHOR_START])}) —— 停了没起回来?")
            anchors_ok = False
        early = [kw for kw, ts in last.items() if floor_ns and ts < floor_ns]
        if early:
            print(f"  ✗ [{sid}] 「{'/'.join(early)}」最近一次早于本单停服时刻 {_ts(floor_ns)} —— 不是本次部署的重启")
            anchors_ok = False

    print()
    # LogQL 的标签必须全部写在大括号**内**;写成 `{...}, level="error"` 会被 Loki 拒为
    # `syntax error: unexpected ,`(2026-09-23 实测)。
    q_err = '{env="%s", type="app/v1", serverid=~"%s", level="error"}' % (env_label, "|".join(svc_ids))
    try:
        errs = loki_query(args.env, q_err, start, end, limit=args.limit)
    except Exception as e:
        print(f"  ✗ error 扫描失败:{e}")
        errs = None

    if errs is not None:
        if not errs:
            print("  ✔ error 级日志 0 条")
        else:
            print(f"  ⚠ error 级日志 {len(errs)} 条(按 service + 内容聚类):")
            clusters = {}
            for ts, stream, line in errs:
                key = (stream.get("serverid", "?"), re.sub(r"\d+", "N", line)[:120])
                c = clusters.setdefault(key, {"n": 0, "sample": line, "last": ts})
                c["n"] += 1
                c["last"] = max(c["last"], ts)
            for (sid, _), c in sorted(clusters.items(), key=lambda kv: -kv[1]["n"])[:12]:
                print(f"     [{sid} {c['n']:>3}x 末次 {_ts(c['last'])}] {c['sample'][:150]}")
            if len(errs) >= args.limit:
                print(f"     ⚠ 已达 limit={args.limit},可能被截断,加 --limit 再查")

    print("\n--- 结论 ---")
    # 两条判据性质不同,分开判:
    #   锚点 = 硬判据(机器能定),缺了就是没真重启
    #   error = 软判据(人定),beta/线上长期存在历史噪声,「0 条」实际达不到
    if anchors_ok:
        print("  ✅ 重启锚点齐全(play/map 两侧都有 stopping → started,且顺序正确)")
    else:
        print("  ⛔ 重启锚点不齐 —— 服可能没真重启,**别放行全量**")
    if errs is None:
        print("  ⚠ error 扫描失败,无法判断")
    elif not errs:
        print("  ✅ 窗口内无 error 级日志")
    else:
        print(f"  ⚠ 窗口内有 {len(errs)} 条 error —— **由人判断是否可接受**")
        print("     beta/线上长期有历史噪声,不代表本次部署有问题;")
        print("     要看的是有没有**本次新增**的、与改动相关的错误。")

    if args.mark_ok:
        if not anchors_ok:
            D.gate_die(
                "不能标记 log-ok:重启锚点不齐",
                ["这是硬判据 —— 缺锚点说明服没真重启完成"],
                [f"确认服已重启后重跑:verify --env {args.env} --server {server} --mark-ok",
                 "窗口太短时加大 --since"],
            )
        if errs is None and not D._force_ok(args, "error 扫描失败仍标记 log-ok"):
            D.gate_die(
                "不能标记 log-ok:error 扫描失败,判断不了有没有新增报错",
                ["查不了不等于没有:放行后验证服的问题会带进全量"],
                [f"Loki 恢复后重跑:verify --env {args.env} --server {server} --mark-ok",
                 f"Loki 长时间不可用、人已用别的手段看过日志:round log-ok --env {args.env} --note '<看了什么>'"],
            )
        if errs and not (args.accept_errors or D._force_ok(args, "存在 error 仍标记 log-ok")):
            D.gate_die(
                "不能自动标记 log-ok:窗口内有 error 级日志",
                [f"{len(errs)} 条 error 需要人看过才能放行"],
                ["逐条看过、确认与本次部署无关后,加 --accept-errors 重跑",
                 f"Loki 不可用时才人工标记:round log-ok --env {args.env} --note '<看了什么>'"],
            )
        r = rounds._active(args.env)
        r["canary_log_ok_ts"] = int(time.time())
        r["canary_log_note"] = f"verify server={server} canary 单 {mid} 停服起" + (
            f";{len(errs)} 条 error 人工看过放行(--accept-errors)" if errs and args.accept_errors else "")
        rounds._save(args.env, r)
        if errs and args.accept_errors:
            st = D.load_state()
            st.setdefault("_force_log", []).append({"ts": int(time.time()), "env": args.env,
                                                    "what": f"{args.env} verify --accept-errors 放行 {len(errs)} 条 error",
                                                    "reason": f"server={server} canary 单 {mid}"})
            D.save_state(st)
        print(f"\n✔ 已标记 round log-ok")



# ---------------- 注册 ----------------


def register(sub, add):
    q = add("verify", "验证服日志检查:server stop/start 锚点 + error 扫描", force=True)
    q.add_argument("--server", help="服号;不给则用 round 里登记的 canary")
    q.add_argument("--since", type=int, default=600,
                   help="回看窗口秒数(默认 600);--mark-ok 时不生效,窗口取验证服维护单首批停服前 60s 至今")
    q.add_argument("--limit", type=int, default=500, help="error 扫描条数上限")
    q.add_argument("--mark-ok", action="store_true", help="锚点齐全时标记 round log-ok")
    q.add_argument("--accept-errors", action="store_true",
                   help="配合 --mark-ok:已人工看过 error 并确认与本次部署无关")
    return sub


COMMANDS = {"verify": cmd_verify}
