# -*- coding: utf-8 -*-
r"""X3 算出「某节日某几周，测试服要手动开哪些活动」——并可直接开。

2026-09-08 沉淀。起因=用户要在本地 3080 服开周年庆 W2/W3/W4，
手拼了三段脚本才算清清单，且第一版**多算了 2 条**。本脚本把那套排除逻辑固化。

★核心 = 三层排除，少一层就会多开一堆或漏开：
  1) 关键词命中该节日的 ActvOnline 行（按备注列 col2 匹配，不是显示名）
  2) **减掉有 ActvGroupSchedule 绑定行的子活动** —— 它们随宿主自动开，单独部署是白做
     （同 memory reference_x3_actvgroupschedule_binding「有绑定行=不提单」）
  3) **再减掉起服时按配置自动建的常驻活动** —— 连 Mongo 的 ServerActivity 看实际已存在的
     ☠ 这层最容易漏：本次起服自动建了 29 条(含 7 条周年庆)，不减就会重复部署

2026-09-08 增强（用户问「周年庆有没有 TC 不为 0 的 / 主子活动连带情况」时补的）：
  + --groups 147,148 —— ★只靠 --keyword 会漏活动：周年庆 101030 弹弹乐备注列是空的，
    还是带 2 个子活动的主活动，纯关键词法直接把它漏掉。节日体检必须关键词 ∪ 活动组。
  + --audit 只读体检模式 —— 四类红旗：TC!=0 / IsOn!=1 / 失效绑定行 / 备注为空，
    外加「主子活动连带上线全景」（含 DurationType=1 固定时长的漂移警告）。
  ☠ 同时修了一个真 bug：原 load_bindings 不看绑定行自己的 IsOn，会把 IsOn=0 的绑定
    也算成「随宿主自动开、别单独部署」。实例=周年庆 103104 门票阶梯礼包（绑定行 10725
    IsOn=0 且自身 IsOn=0），原版会漏部署且不报警。

用法:
  # 只出清单（不动服务器）
  python x3_actv_deploy_plan.py --keyword 周年庆 --weeks W2,W3,W4
  # 带 Mongo 排除（推荐，需要能连本地 mongo）
  python x3_actv_deploy_plan.py --keyword 周年庆 --weeks W2,W3,W4 --server 3080
  # 直接开（server-scope GM，不需要玩家；--days 决定窗口长度）
  python x3_actv_deploy_plan.py --keyword 周年庆 --weeks W2,W3,W4 --server 3080 --deploy --days 21

本地服开活动的 GM（★server-scope，**不用 @uid**，memory 里原先只记了 player-scope 的时间类 GM）：
  !gm GMDeployServerActivity <cfgId> <startTs> <endTs>
  成功回显: `errCode=0 ... deployed cfgId=102805 x4 sea areas`
时间戳必须由服务器逻辑时钟换算（`!gm @<uid> GMGetServerTime` + calendar.timegm），禁止手算。
⚠️ 取逻辑时间是 player-scope，清库后没玩家会报 errCode=21 `entity is not existed`
   ⇒ 那种情况下先让客户端登录建号，或退而用日志行首第二个时间戳（游戏钟 UTC）。
"""
from __future__ import annotations
import argparse, calendar, sys, time
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
GD = RR.DEFAULT_REPO   # 2026-09-23 从禁用老仓切到 x3-project；main 里过 RR.gdconfig_dir 得到含 tsv/ 的目录
GM_HELPER = r"C:/Users/linkang/x3_gm.py"


def load_actvonline(gd):
    """返回 {id: {'note','type','ison','tc','group'}}。
    列(1-based): 2=备注 6=ActvType 7=IsOn 8=TimeController 39=GroupId。"""
    out = {}
    with open(gd + "/tsv/ActvOnline__ActvOnline.tsv", encoding="utf-8") as f:
        for i, ln in enumerate(f):
            c = ln.rstrip("\n").split("\t")
            if i < 4 or not c or not c[0].isdigit() or len(c) < 6:
                continue
            g = lambda k: c[k] if len(c) > k else ""
            out[int(c[0])] = {"note": c[1], "type": c[5], "ison": g(6),
                              "tc": g(7), "group": g(38)}
    return out


def load_bindings(gd):
    """({子活动id: (主id, 主名, DurationType, DurationTime)}, [失效绑定行])。

    ☠ 2026-09-08 修：原版不看绑定行自己的 IsOn，把 IsOn=0 的行也算成「随宿主自动开、
    别单独部署」。实例=周年庆 103104 门票阶梯礼包（绑定行 10725 IsOn=0 且自身 IsOn=0）
    被误判成不用管，真相是「以为它随寻宝开，其实整条根本不存在」。失效行单独回给 audit 报红旗。
    """
    out, dead = {}, []
    with open(gd + "/tsv/ActvOnline__ActvGroupSchedule.tsv", encoding="utf-8") as f:
        for ln in f:
            c = ln.rstrip("\n").split("\t")
            if len(c) < 6 or not c[0].isdigit():
                continue
            try:
                sub, main = int(c[4]), int(c[2])
            except ValueError:
                continue
            if c[1].strip() != "1":
                dead.append((c[0], main, sub, c[3]))
                continue
            out[sub] = (main, c[3], c[7] if len(c) > 7 else "", c[8] if len(c) > 8 else "")
    return out, dead


def existing_on_server(server_id):
    """Mongo 里已存在的 ServerActivity cfgId 集合（起服自动建的那批）。"""
    try:
        import pymongo
    except ImportError:
        print("  [!] 没装 pymongo，跳过第 3 层排除（可能会多开已自动建的活动）")
        return set()
    try:
        c = pymongo.MongoClient("mongodb://172.20.90.151:27017/",
                                serverSelectionTimeoutMS=8000)
        db = c["gs_game_%s" % server_id]
        ids = set()
        for d in db["ServerActivity"].find({}):
            for k in ("cfgId", "CfgId", "cfgID", "_id"):
                if k in d and isinstance(d[k], int):
                    ids.add(d[k])
                    break
        return ids
    except Exception as e:
        print("  [!] 连不上 Mongo，跳过第 3 层排除：%s" % e)
        return set()


def weeks_of(note):
    return {w for w in ("W1", "W2", "W3", "W4") if w in note}


def host_weeks(gd):
    """{主活动id: 周次集合} —— 从 ActvGroupSchedule 的**主活动名**反查。

    ☠ 必须有这一层：宿主活动（航海之路/大富翁 ActvType=28）在 ActvOnline 里的备注
    **不带周次标记**（如 `周年庆航海之路-凌霜`，实际是 W1），只按 ActvOnline 备注判周次
    会把 W1 宿主误算进 W2/W3/W4 清单。周次真源在 Schedule 的主活动名（`...-W1 凌霜`）。
    """
    out = {}
    with open(gd + "/tsv/ActvOnline__ActvGroupSchedule.tsv", encoding="utf-8") as f:
        for ln in f:
            c = ln.rstrip("\n").split("\t")
            if len(c) < 4 or not c[0].isdigit():
                continue
            try:
                hid = int(c[2])
            except ValueError:
                continue
            ws = weeks_of(c[3])
            if ws:
                out.setdefault(hid, set()).update(ws)
    return out


def server_time(uid=None):
    """拿服务器逻辑时间 -> unix 秒。uid=None 时退回读日志（清库后没玩家用）。"""
    src = open(GM_HELPER, encoding="utf-8").read()
    ns = {}
    exec(src.split("if __name__")[0], ns)
    if uid:
        r = ns["send_cmds"](["!gm @%s GMGetServerTime" % uid], wait=20.0)
        for tok in r.replace(",", " ").split():
            if "/" in tok and tok.count("-") == 2:
                dt = datetime.strptime(tok, "%Y-%m-%d/%H:%M:%S")
                return calendar.timegm(dt.timetuple()), r.strip()
        raise SystemExit("取服务器时间失败（清库后没玩家？）：\n" + r)
    # 无 uid：用真实 UTC（仅在确认服务器无 time offset 时可用）
    return calendar.timegm(datetime.now(timezone.utc).timetuple()), "(用真实UTC，未经GM确认)"


def deploy(cfg_ids, start, end):
    src = open(GM_HELPER, encoding="utf-8").read()
    ns = {}
    exec(src.split("if __name__")[0], ns)
    send = ns["send_cmds"]
    ok, fail = [], []
    for cid, note in cfg_ids:
        r = send(["!gm GMDeployServerActivity %s %s %s" % (cid, start, end)], wait=18.0)
        line = " ".join(x.strip() for x in r.splitlines()
                        if x.strip() and not x.startswith(">>>"))
        good = "errCode=0" in line
        (ok if good else fail).append((cid, note, line[:130]))
        print("  [%s] %-8s %s" % ("OK  " if good else "FAIL", cid, note[:52]))
        if not good:
            print("         -> %s" % line[:150])
        time.sleep(0.3)
    return ok, fail


def audit(ao, hit, bound, dead_bind):
    """节日活动只读体检：四类红旗 + 主子连带全景。
    判据来源：memory reference_x3_timecycle（节日 TC 全 0）/ reference_x3_actvgroupschedule_binding。"""
    ids = set(hit)
    bar = "=" * 74
    print()
    print(bar)
    print("红旗 1 | TimeController != 0（节日铁律：排期全部走 iGame，不挂自动 TC）")
    bad = [(k, v) for k, v in sorted(hit.items()) if v["tc"] not in ("0", "")]
    if not bad:
        print("  无")
    for k, v in bad:
        print("  [!] %-9s tc=%-8s type=%-4s %s" % (k, v["tc"], v["type"], v["note"][:44]))

    print()
    print("红旗 2 | IsOn != 1（整行不导出，配了等于没配）")
    off = [(k, v) for k, v in sorted(hit.items()) if v["ison"].strip() != "1"]
    if not off:
        print("  无")
    for k, v in off:
        print("  [!] %-9s IsOn=%-3s type=%-4s %s" % (k, v["ison"] or "空", v["type"], v["note"][:44]))

    print()
    print("红旗 3 | 失效绑定行（GroupSchedule IsOn != 1，子活动不会随宿主开，别以为它有人管）")
    dead = [d for d in dead_bind if d[1] in ids or d[2] in ids]
    if not dead:
        print("  无")
    for rid, main, sub, mname in dead:
        sn = ao.get(sub, {}).get("note", "?")
        both = ao.get(sub, {}).get("ison", "").strip() != "1"
        print("  [!] 行%-6s 主%-9s -> 子%-9s %s%s"
              % (rid, main, sub, sn[:38], "（子活动自身 IsOn 也=0，双关）" if both else ""))

    print()
    print("红旗 4 | 备注列为空（查表/交接对不上号；主活动尤其致命）")
    blank = [k for k, v in sorted(hit.items()) if not v["note"].strip()]
    if not blank:
        print("  无")
    for k in blank:
        role = "【主活动·带子】" if any(b[0] == k for b in bound.values()) else ""
        print("  [!] %-9s type=%-4s g=%-6s %s" % (k, ao[k]["type"], ao[k]["group"], role))

    print()
    print(bar)
    print("主子活动连带上线全景（仅生效绑定行）")
    print(bar)
    hosts = {}
    for sub, (main, mname, dt, dur) in bound.items():
        if main in ids or sub in ids:
            hosts.setdefault(main, (mname, []))[1].append((sub, dt, dur))
    for main, (mname, subs) in sorted(hosts.items()):
        print()
        print("  主 %-9s %s" % (main, (ao.get(main, {}).get("note") or mname)[:48]))
        for sub, dt, dur in sorted(subs):
            tail = "随宿主同窗" if dt == "2" else ("固定 %s <- 不随宿主，宿主起点一漂终点就错" % dur)
            print("      -> %-9s %-40s %s" % (sub, ao.get(sub, {}).get("note", "?")[:40], tail))
    auto_ids = {s for s in bound if s in ids}
    print()
    print("  小结：%d 个活动中 %d 个是子活动（iGame 不用单独部署），其余 %d 个要单独部署"
          % (len(ids), len(auto_ids), len(ids) - len(auto_ids)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyword", required=True, help="节日关键词，匹配 ActvOnline 备注列，如 周年庆")
    ap.add_argument("--weeks", default="", help="要开的周次，逗号分隔如 W2,W3,W4；留空=全部")
    ap.add_argument("--server", help="服 id（用于 Mongo 第3层排除 / 部署目标）")
    ap.add_argument("--uid", help="该服现存玩家 id，用于取服务器逻辑时间")
    ap.add_argument("--deploy", action="store_true", help="真的下发 GM 开活动")
    ap.add_argument("--days", type=int, default=21, help="活动窗口天数（默认21，让多周内容同时可见）")
    ap.add_argument("--groups", default="",
                    help="ActvGroup 号，逗号分隔如 147,148。★强烈建议带上：只靠 --keyword 会漏掉"
                         "备注为空或命名不含关键词的活动（实例=周年庆 101030 弹弹乐，备注空且是带 2 个"
                         "子活动的主活动，纯关键词法直接漏掉它）")
    ap.add_argument("--md", nargs=2, metavar=("START", "END"),
                    help="输出可直接拿去 iGame 提单的 markdown 表（活动ID/名称/开启/结束）。"
                         "两个参数=窗口起止，如 --md '2026-09-11 00:00:00' '2026-09-17 23:59:59'。"
                         "☠ 结束填整点 00:00:00 会被 GMDeployServerActivity 自动退 1 秒，与 23:59:59 等效，同一份表别混用两种写法。")
    ap.add_argument("--audit", action="store_true",
                    help="只读体检：列 TC≠0 / IsOn=0 / 失效绑定行 / 备注为空 四类红旗，不做部署规划")
    ap.add_argument("--gd", default=GD, help="x3-project 仓根/worktree 或其 gdconfig 目录（默认 %(default)s）")
    a = ap.parse_args()
    a.gd = RR.gdconfig_dir(a.gd).replace(os.sep, "/")   # 拒老仓；下游按 gd + '/tsv/...' 拼

    want = {w.strip().upper() for w in a.weeks.split(",") if w.strip()}
    ao = load_actvonline(a.gd)
    bound, dead_bind = load_bindings(a.gd)
    groups = {g.strip() for g in a.groups.split(",") if g.strip()}
    hweeks = host_weeks(a.gd)
    def in_group(v):
        return bool(groups & {x.strip() for x in v["group"].split(",")})
    hit = {k: v for k, v in ao.items() if a.keyword in v["note"] or in_group(v)}
    print("关键词 %r + 活动组 %s 命中 %d 条 ActvOnline"
          % (a.keyword, sorted(groups) or "(未指定)", len(hit)))
    if not groups:
        print("⚠ 没给 --groups：备注为空/不含关键词的活动会被漏掉，节日体检务必补上组号")

    if a.audit:
        audit(ao, hit, bound, dead_bind)
        return
    if hweeks:
        print("从 Schedule 主活动名反查到 %d 个宿主的周次归属（ActvOnline 备注不带周次标记）"
              % len(hweeks))

    exist = existing_on_server(a.server) if a.server else set()
    if exist:
        print("Mongo 上已存在（起服自动建）的 ServerActivity: %d 条" % len(exist))

    need, auto, already, other_week = [], [], [], []
    for k, v in sorted(hit.items()):
        # 周次 = ActvOnline 备注里的标记 ∪ Schedule 主活动名反查到的（宿主靠后者）
        ws = weeks_of(v["note"]) | hweeks.get(k, set())
        # 周次筛选：命中要的周 或 无周次标记(全期活动，多周都要)
        if want and ws and not (ws & want):
            other_week.append((k, v["note"]))
            continue
        if k in bound:
            auto.append((k, v["note"], bound[k]))
        elif k in exist:
            already.append((k, v["note"]))
        else:
            need.append((k, v["note"]))

    if a.md:
        start, end = a.md
        print()
        print("#### 提单表（%s ~ %s）" % (start, end))
        print()
        print("| 活动ID | 名称 | 开启时间 | 结束时间 |")
        print("|---|---|---|---|")
        for k, n in need:
            print("| `%s` | %s | %s | %s |" % (k, n or "(备注为空)", start, end))
        print()
        print("#### 随宿主自动开（不提单，窗口继承宿主）")
        print()
        print("| 活动ID | 名称 | 宿主 | 开启时间 | 结束时间 |")
        print("|---|---|---|---|---|")
        for k, n, b in auto:
            print("| `%s` | %s | %s | %s | %s |" % (k, n or "(备注为空)", b[0], start, end))
        print()
        print("> 窗口是计划值；开启时刻建议与上一期实际部署的时刻对齐，否则玩家侧切换点会漂。")
        return

    print("\n" + "=" * 74)
    print("★ 需要手动开：%d 条" % len(need))
    print("=" * 74)
    for k, n in need:
        print("  %-9s type=%-4s %s" % (k, ao[k]["type"], n[:56]))

    print("\n--- 随宿主自动开（有 ActvGroupSchedule 绑定行，别单独部署）：%d 条 ---" % len(auto))
    for k, n, b in auto:
        print("  %-9s <- 主 %-8s %s" % (k, b[0], b[1][:30]))

    print("\n--- 起服已自动建（Mongo 里已存在，不用再开）：%d 条 ---" % len(already))
    for k, n in already:
        print("  %-9s %s" % (k, n[:56]))

    if want and other_week:
        print("\n--- 不在所选周次、跳过：%d 条 ---" % len(other_week))

    if not a.deploy:
        print("\n只出清单。要真开加 --deploy（需 --server，建议给 --uid 以便按服务器逻辑时钟换算窗口）")
        return

    if not a.server:
        raise SystemExit("--deploy 需要 --server")
    now, raw = server_time(a.uid)
    start, end = now - 3600, now + a.days * 86400
    print("\n服务器时间来源: %s" % raw.replace("\n", " ")[:110])
    print("窗口: %s ~ %s UTC (%d 天)"
          % (datetime.fromtimestamp(start, timezone.utc).strftime("%m-%d %H:%M"),
             datetime.fromtimestamp(end, timezone.utc).strftime("%m-%d %H:%M"), a.days))
    print("\n开始下发 %d 条：" % len(need))
    ok, fail = deploy(need, start, end)
    print("\n成功 %d / 失败 %d" % (len(ok), len(fail)))
    if fail:
        print("☠ 跨服型活动（ActvType 82/50 等）用 GMDeployServerActivity 开不了，")
        print("  会报 `cross activity not supported by this GM`；本地必须先起 CenterServer 再走跨服 GM。")


if __name__ == "__main__":
    main()
