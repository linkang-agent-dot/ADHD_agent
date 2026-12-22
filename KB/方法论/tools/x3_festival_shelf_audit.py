# -*- coding: utf-8 -*-
"""节日日报「货架体检」三层工具 —— 觉得"礼包变少了"时跑它，先分清是**真没上**还是**只是换了个桶**。

背景（2026-09-17 周年庆 W2 实战）：日报上「巡游通行证」曲线 09-14 起归 0，看着像模块没上线，
实际是 W2 新包 `130068/69` 没进监控脚本的 `PACK_OVERRIDE`，掉进 PackType 兜底桶，
钱被收进一条凭空冒出来的「通行证」里。同批还漏了每日礼包 W2、限时抢购直购包共 20 个包。
**「模块归零」的三种可能必须逐层排**：①归桶漏配（报表问题）②活动没提单（运营问题）③真没卖动（数值问题）。

三层：
  L1 归桶体检 —— 白名单里没进 PACK_OVERRIDE 的包，列出它当前掉进哪个兜底桶（排除①）
  L2 货架厚度 —— 逐日「在售包数 / 模块数 / 节日流水」+ 全程 0 流水的包（②③的线索；
                 **模块数比流水更早暴露断档**，流水还能靠大R撑住，模块数掉了就是货架掉了）
  L3 提单实查 —— iGame 活动单按关键字全量列出，对着提单清单逐条点名（坐实②）
                 ☠「配置里有 Pack」≠「活动上了单」；query-activity.py 只取最近 300 条会漏，本工具翻页

用法：
  python x3_festival_shelf_audit.py                          # 默认周年庆监控脚本，跑 L1+L2
  python x3_festival_shelf_audit.py --monitor <x3_xx_daily.py路径>
  python x3_festival_shelf_audit.py --from 2026-09-04 --to 2026-09-17
  python x3_festival_shelf_audit.py --tickets 周年            # 加跑 L3（需 ~/.igame-auth.json）
  python x3_festival_shelf_audit.py --bucket                 # 只跑 L1（不查数仓，秒回）

配置全部**从监控脚本里读**（白名单/服段/收入口径/PACK_OVERRIDE），所以换节日只换 --monitor，
不用在本工具里维护第二份口径 —— 两份口径一旦分叉，体检结论比不体检更危险。
"""
import argparse
import csv
import datetime
import importlib.util
import io
import json
import os
import pathlib
import ssl
import subprocess
import sys
import urllib.request
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

DEFAULT_MONITOR = r"C:\ADHD_agent\skills\x3-festival-monitor\x3_anniversary_daily.py"
IGAME_HOST = "https://webgw-cn.tap4fun.com"
IGAME_UI = "https://igame.tap4fun.com"
STATUS = {17: "提交", 2: "待审核", 4: "已审待生效", 5: "上线中", 7: "生效中",
          8: "下线待批", 14: "部署失败", 19: "已撤回"}


def load_monitor(path):
    """把监控脚本当模块加载，直接复用它的口径常量与查询函数。"""
    d = os.path.dirname(os.path.abspath(path))
    sys.path.insert(0, d)
    sys.path.insert(0, os.path.join(d, "..", "ai-to-sql", "scripts"))
    spec = importlib.util.spec_from_file_location("_fest_monitor", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def pack_info(M):
    """{pack_id: (PackType, ContentID, Price, Name)}，走监控脚本自己的 _gd_tsv_rows（origin/dev 优先）。"""
    rows = M._gd_tsv_rows("Pack__Pack.tsv")
    hdr = next(r for r in rows[:40] if "PackType" in r)
    ix = {c: i for i, c in enumerate(hdr)}
    out = {}
    for r in rows:
        if r and r[0].isdigit() and len(r) > max(ix["PackType"], ix["Name"]):
            out[r[0]] = (r[ix["PackType"]], r[ix.get("ContentID", 0)], r[ix["Price"]], r[ix["Name"]])
    return out


def layer1_bucket(M, pack_ids, pack_module, info):
    print("\n" + "=" * 78)
    print("L1 归桶体检 —— 白名单 %d 包，没进 PACK_OVERRIDE 的 %d 包"
          % (len(pack_ids), len([p for p in pack_ids if p not in M.PACK_OVERRIDE])))
    print("=" * 78)
    print("（落桶「正确」的可以不管；一眼看出**名字属于某个已有模块却落进别的桶**的，就是漏配）")
    print("%-9s %-5s %-9s %-6s %-30s %s" % ("PackID", "Type", "ContentID", "Price", "Name", "当前落桶"))
    miss = [p for p in pack_ids if p not in M.PACK_OVERRIDE]
    for pid in sorted(miss, key=lambda x: int(x)):
        t, c, pr, nm = info.get(pid, ("?", "?", "?", "?"))
        print("%-9s %-5s %-9s %-6s %-30s %s" % (pid, t, c, pr, nm[:30], pack_module.get(pid)))
    return miss


def layer2_shelf(M, pack_ids, pack_module, info, d_from, d_to):
    IN = ",".join("'%s'" % p for p in pack_ids)
    sql = """
    SELECT %s d, o.iap_id, round(sum(%s),0) rev
    FROM v1090.ods_user_order o
    WHERE o.pay_status=1 AND %s AND o.iap_id IN (%s) %s
    GROUP BY %s, o.iap_id
    """ % (M.UD, M.REV_EXPR, M.utc_range_where(d_from, d_to), IN, M.SERVER_FILTER, M.UD)
    rows = M.query(sql, limit=50000)
    days, sold = defaultdict(dict), set()
    for r in rows:
        days[r["d"]][str(r["iap_id"])] = float(r["rev"] or 0)
        sold.add(str(r["iap_id"]))
    print("\n" + "=" * 78)
    print("L2 货架厚度 —— %s ~ %s" % (d_from, d_to))
    print("=" * 78)
    print("%-12s %10s %8s %12s" % ("日期", "在售节日包", "模块数", "节日流水"))
    for d in sorted(days):
        mods = {pack_module.get(p, "?") for p in days[d]}
        print("%-12s %10d %8d %12s" % (d, len(days[d]), len(mods), "${:,.0f}".format(sum(days[d].values()))))
    never = [p for p in pack_ids if p not in sold]
    print("\n窗口内 0 流水的包 %d 个（按模块归类；W3/W4 未开属正常，**已部署却 0 流水的才是问题**）：" % len(never))
    g = defaultdict(list)
    for p in never:
        g[pack_module.get(p, "?")].append(p)
    for m in sorted(g):
        names = {info.get(p, ("", "", "", ""))[3][:14] for p in g[m]}
        print("  %-16s(%2d): %s   | %s" % (m, len(g[m]), ",".join(g[m]), " / ".join(sorted(names))[:60]))
    return days, never


def layer3_tickets(keyword):
    auth_p = pathlib.Path.home() / ".igame-auth.json"
    if not auth_p.exists():
        print("\n[L3 跳过] 没有 %s，先在 iGame 抓一次 token" % auth_p)
        return
    auth = json.loads(auth_p.read_text(encoding="utf-8"))
    H = {"accept": "*/*", "authorization": "Bearer " + auth["token"],
         "clientid": auth.get("clientId") or auth.get("clientid"),
         "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"),
         "origin": IGAME_UI, "referer": IGAME_UI + "/"}
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    rows = []
    for p in range(1, 8):                       # ☠ 必须翻页：单页 300 条只够回溯十几天
        req = urllib.request.Request(IGAME_HOST + "/ark/activity/list?pageIndex=%d&pageSize=300" % p, headers=H)
        d = json.loads(urllib.request.urlopen(req, timeout=120, context=ctx).read().decode("utf-8", "replace")).get("data") or []
        rows += d
        if len(d) < 300:
            break
    def f(ms):
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M") if ms else "-"
    hit = sorted([a for a in rows if keyword in str(a.get("name", ""))], key=lambda a: a.get("startTime") or 0)
    print("\n" + "=" * 78)
    print("L3 提单实查 —— 共 %d 张单命中「%s」（全量翻页 %d 张）" % (len(hit), keyword, len(rows)))
    print("=" * 78)
    for a in hit:
        print("%-6s cfg=%-9s %-6s %s ~ %s  %s" % (
            a.get("id"), a.get("activityConfigId"), STATUS.get(a.get("status"), a.get("status")),
            f(a.get("startTime"))[5:], f(a.get("endTime"))[5:], str(a.get("name"))[:42]))
    print("\n⚠️ 对着提单清单逐条点名：清单里有、这里没有 = 漏单（本次周年 W2 就漏了 105607 拜访）")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--monitor", default=DEFAULT_MONITOR, help="节日监控脚本路径（口径来源）")
    ap.add_argument("--from", dest="d_from", default=None, help="UTC 起始日，默认取监控脚本的 D0")
    ap.add_argument("--to", dest="d_to", default=None, help="UTC 结束日，默认今天")
    ap.add_argument("--tickets", default=None, help="加跑 L3，值=活动单名字关键字（如 周年）")
    ap.add_argument("--bucket", action="store_true", help="只跑 L1（不查数仓）")
    ap.add_argument("--shelf", action="store_true", help="只跑 L2")
    a = ap.parse_args()

    M = load_monitor(a.monitor)
    pack_ids, pack_module = M.load_festival_packs()
    info = pack_info(M)
    print("口径来源：%s（节日=%s，白名单 %d 包）" % (os.path.basename(a.monitor), M.FESTIVAL_NAME, len(pack_ids)))

    if not a.shelf:
        layer1_bucket(M, pack_ids, pack_module, info)
    if not a.bucket:
        d_from = a.d_from or M.FESTIVAL_D0
        d_to = a.d_to or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
        layer2_shelf(M, pack_ids, pack_module, info, d_from, d_to)
    if a.tickets:
        layer3_tickets(a.tickets)


if __name__ == "__main__":
    main()
