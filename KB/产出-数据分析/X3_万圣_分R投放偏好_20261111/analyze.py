"""读 gt.json + 配置(2d03ca25132) → 各店 兑换位×R：兑换人数占比(占该R本店兑换者) / 货币占比 / 限购达成率 → prefs.json + 文本"""
import json, subprocess, collections, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
gt = json.load(open("gt.json", encoding="utf-8"))
def tsv(t):
    b = subprocess.run(["git", "-C", r"C:\x3-project", "show", f"2d03ca25132:gdconfig/tsv/{t}.tsv"], capture_output=True).stdout
    return [l.split("\t") for l in b.decode("utf-8").split("\n")]
slot = {}
for r in tsv("ActvExchange__ActvExchange"):
    if len(r) > 8 and r[0].isdigit() and r[1] in ("1352", "1353", "1354", "1355", "1356"):
        slot[f"10{r[1]}_{r[0]}"] = dict(name=r[4], qty=r[5], price=int(r[7] or 0), limit=int(r[8] or 0))
for r in tsv("Shop__ShopItemCfg"):
    if len(r) > 15 and r[0].isdigit() and r[1] in ("1711", "1721", "1722"):
        slot[f"{r[1]}_{r[0]}"] = dict(name=r[2], qty=r[13], price=int(r[14] or 0), limit=0)
SHOP = {"101352": "福箱集市(勋章)", "101353": "大富翁集市P1", "101354": "大富翁集市P2", "101355": "大富翁集市P3", "101356": "大富翁集市P4",
        "1711": "猜酒杯店", "1721": "弹珠店(弹珠币)", "1722": "弹珠高级店(高级券)"}
RS = ["超R", "大R", "中R", "小R", "非R"]
shopu = {(r["shop"], r["rb"]): r for r in gt["ex_shop"]}
act = {r["rb"]: r["u"] for r in gt["active_r"]}
by = collections.defaultdict(dict)
for r in gt["ex"]: by[(r["shop"], r["slot"])][r["rb"]] = r
res = {}
for sh, shn in SHOP.items():
    print(f"\n===== {shn} {sh} | 兑换人数/活跃: " + " ".join(f"{R}{shopu.get((sh,R),{}).get('u',0)}/{act.get(R,0)}" for R in RS))
    rows = []
    for (s, sl), d in by.items():
        if s != sh: continue
        c = slot.get(sl, {"name": "?" + sl, "price": 0, "limit": 0, "qty": ""})
        row = {"slot": sl, "name": c["name"], "price": c["price"], "limit": c["limit"]}
        for R in RS:
            x = d.get(R); su = shopu.get((sh, R))
            if not x or not su: row[R] = None; continue
            per = (x["amt"] / c["price"] / x["u"]) if c["price"] else None
            row[R] = dict(u=x["u"], upct=round(100 * x["u"] / su["u"], 1), cpct=round(100 * x["amt"] / su["amt"], 1),
                          fill=round(100 * per / c["limit"], 0) if per and c["limit"] else None)
        rows.append(row)
    rows.sort(key=lambda r: -(r["超R"] or {}).get("cpct", 0))
    res[sh] = rows
    print("兑换位 | 单价 | 限购 | " + " | ".join(f"{R} 人%/币%/限购达成%" for R in RS[:4]))
    for r in rows:
        f = lambda v: "-" if not v else f"{v['upct']}/{v['cpct']}/{'' if v['fill'] is None else int(v['fill'])}(n{v['u']})"
        print(f"{r['name'][:22]} | {r['price']} | {r['limit']} | " + " | ".join(f(r[R]) for R in RS[:4]))
json.dump({"shops": SHOP, "rows": res, "shop_users": gt["ex_shop"], "active": act}, open("prefs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
