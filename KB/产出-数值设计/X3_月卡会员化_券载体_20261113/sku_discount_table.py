"""折扣专区 SKU 梳理 + 折后价（草案 v0.2）。读 coupon_baseline.json + Pack tsv，只读。"""
import json, io, csv, html, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open("coupon_baseline.json", encoding="utf-8"))
# Pack 限购：按英文字段名定位列
hdr = None; lim = {}
for i, line in enumerate(io.open(r"C:\x3-project\gdconfig\tsv\Pack__Pack.tsv", encoding="utf-8", errors="replace")):
    c = line.rstrip("\n").split("\t")
    if hdr is None and "BuyCount" in c: hdr = {n: k for k, n in enumerate(c)}; continue
    if hdr and c and c[0].strip().isdigit(): lim[c[0].strip()] = c[hdr["BuyCount"]].strip() if len(c) > hdr["BuyCount"] else ""
print("BuyCount col", hdr and hdr.get("BuyCount"), "packs", len(lim))
D8 = {1.99: 1.49, 4.99: 3.99, 9.99: 7.99, 14.99: 11.99, 19.99: 15.99, 49.99: 39.99, 99.99: 79.99}
D5 = {49.99: 24.99}
FEST_IN = ["连锁", "许愿池", "存钱罐", "锚点", "抽奖券"]
FEST_OUT = ["通行证", "BP", "预购", "典藏", "成就礼包", "扭蛋", "星光集结", "限时抢购", "每日礼包"]
WHY = {"成就礼包":"带机制、单次购买","每日礼包":"单次限购","通行证":"一次性必买","BP":"一次性必买","预购":"外显一次性","典藏":"外显一次性","扭蛋":"未定","星光集结":"未定","限时抢购":"本身已是特价"}
DAILY = {}
_OLD = {"60001": "每日特惠一档", "60002": "每日特惠二档", "500031": "异国美酒储蓄罐", "500032": "异国美酒储蓄罐", "2006010": "争霸转盘一档", "2006011": "争霸转盘二档", "19220": "速效治疗药水", "19221": "速效治疗药水"}
rows = []
for r in d["sku"]:
    pid = str(r["iap_id"]); price = float(r["price"]); b = int(r["buyers"]); o = int(r["orders"]); g = float(r["gmv"]); hb = int(r["hold_buyers"])
    mod = r.get("mod") or ""; zone = None; why = ""
    if pid in DAILY: zone, mod = "日常区", DAILY[pid]
    elif r["fest"] == 1:
        if any(k in mod for k in FEST_OUT) and "锚点" not in mod: zone, why = "不进", next(v for k,v in WHY.items() if k in mod)
        elif any(k in mod for k in FEST_IN):
            zone = "节日区"
        else: zone, why = "不进", "未归类，待人工看"
    if zone is None: continue
    dp = (D5 if zone == "限量区" else D8).get(price) if zone != "不进" else None
    off = round(100 * (1 - dp / price)) if dp else None
    cap = round(g * hb / b * (1 - dp / price)) if dp else 0   # 让利上限：持卡买家的单全部用券且行为不变
    rows.append(dict(zone=zone, mod=mod, pid=pid, price=price, disc=dp, off=off, buyers=b, opb=round(o / b, 2), gmv=round(g), hold=round(100 * hb / b), limit=lim.get(pid, "?"), cap=cap, why=why))
order = {"节日区": 0, "限量区": 1, "日常区": 2, "不进": 3}
rows.sort(key=lambda r: (order[r["zone"]], r["mod"], r["price"]))
cols = [("zone", "分区"), ("mod", "礼包"), ("pid", "礼包ID"), ("price", "原价$"), ("disc", "折后价$"), ("off", "标签 % off"), ("limit", "原限购"), ("buyers", "万圣买家"), ("opb", "人均单数"), ("gmv", "万圣流水$"), ("hold", "持卡买家占比%"), ("cap", "让利上限$"), ("why", "备注")]
with io.open("折扣专区_SKU梳理_v0.2.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow([c[1] for c in cols]); [w.writerow([r[c[0]] if r[c[0]] is not None else "" for c in cols]) for r in rows]
for z in order:
    s = [r for r in rows if r["zone"] == z]
    print(z, len(s), "SKU", "流水", sum(r["gmv"] for r in s), "让利上限", sum(r["cap"] for r in s))
tr = "".join("<tr class='z%d'>%s</tr>" % (order[r["zone"]], "".join("<td>%s</td>" % html.escape("" if r[c[0]] is None else str(r[c[0]])) for c in cols)) for r in rows)
page = f"""<!doctype html><meta charset=utf-8><title>折扣专区 SKU 梳理 v0.2</title>
<style>body{{font:14px/1.5 -apple-system,"Microsoft YaHei",sans-serif;margin:24px;background:#fafafa;color:#222}}table{{border-collapse:collapse;background:#fff}}td,th{{border:1px solid #ddd;padding:4px 8px;text-align:right}}td:nth-child(-n+3),th:nth-child(-n+3),td:last-child{{text-align:left}}th{{background:#f0f0f0;position:sticky;top:0}}.z0 td:first-child{{background:#e7f5e9}}.z1 td:first-child{{background:#fdeccf}}.z2 td:first-child{{background:#e3eefc}}.z3{{color:#999}}p{{max-width:900px}}</style>
<h2>折扣专区 SKU 梳理 + 折后价（草案 v0.2，2026-11-13）</h2>
<p>数据=万圣 10-16~11-06（22 天），只列买家≥30 的礼包；节日礼包是圣诞对应位置的参考，圣诞要换成新 ID。日常/节日券按 8 折落到现有价位，限量 5 折券另算（每节日 2 张，可用于本表任一 $19.99 以上礼包）。选包规则（用户 11-13 定）：要折就整块折；连锁类、直购、许愿池、存钱罐可折；带机制的单次购买礼包（成就礼包）、每日礼包不折；日常区本期不做。「让利上限」=假设持卡买家的每一单都用券且购买行为不变时少收的钱，实际每天只有 1 张券，会低于此数。「不进」的理由见备注。</p>
<table><tr>{"".join("<th>%s</th>"%c[1] for c in cols)}</tr>{tr}</table>"""
io.open("折扣专区_SKU梳理_v0.2.html", "w", encoding="utf-8").write(page)
