# -*- coding: utf-8 -*-
"""配置侧事实（只读 git show origin/dev_festival）：老虎机价格/每转产出期望/皮肤门槛 + 同周 3735 信物礼包对照。产出 _cache/config_facts.json"""
import csv, io, json, subprocess
REF = "origin/dev_festival"
def tsv(name):
    raw = subprocess.run(["git", "-C", r"C:\x3-project", "show", f"{REF}:gdconfig/tsv/{name}.tsv"], capture_output=True).stdout
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    hi = next(i for i, r in enumerate(rows[:40]) if r and r[0].strip().lower() == "id")
    return [dict(zip(rows[hi], r)) for r in rows[hi + 1:] if r and r[0]]
sha = subprocess.run(["git", "-C", r"C:\x3-project", "rev-parse", "--short=11", REF], capture_output=True, text=True).stdout.strip()
price = {r["Id"]: int(r["Dollar"]) / 100 for r in tsv("Pack__PackPrice")}
rew = {}
for r in tsv("Reward__Reward"):
    rew.setdefault(r["RewardID"], []).append((r["ItemID"], float(r["MinNum"] or 0)))
packs = {r["ID"]: r for r in tsv("Pack__Pack")}
def pk(i):
    p = packs[str(i)]; return {"id": i, "price": price.get(p["Price"]), "buy": p["BuyCount"], "on": p["IsOn"],
                                "content": rew.get(p["Content"], [])}
slot_packs = [pk(i) for i in list(range(3791100, 3791114)) + list(range(3791121, 3791126))]
# 每转期望
W = 0; ev = {}
for r in tsv("ActvSlotMachineReward__ActvSlotMachineReward"):
    w = float(r["Weight"]); W += w
    for it, n in rew[r["RewardID"]]: ev[it] = ev.get(it, 0) + w * n
ev = {k: v / W for k, v in ev.items()}
medal_per_spin = ev.get("3791002", 0) + ev.get("3791003", 0) * 8.5   # 兑换币宝箱期望 5×70%+10×25%+20×5%=8.5
xinwu_direct = ev.get("52003", 0)
# 兑换：200 勋章 = 1 万能传奇信物（3791007，限 100）
xinwu_per_spin = xinwu_direct + medal_per_spin / 200
anchor_coin_price = 4.99 / 25
stages = [(r["ID"], r) for r in tsv("ActvTask__ActvTask") if r.get(list(r.keys())[2]) == "103791"] if False else None
facts = {
    "ref": f"{REF}@{sha}",
    "coin_price_anchor": round(anchor_coin_price, 4),
    "ev_per_spin": {k: round(v, 4) for k, v in ev.items()},
    "medal_per_spin": round(medal_per_spin, 3),
    "xinwu_equiv_per_spin": round(xinwu_per_spin, 4),
    "xinwu_equiv_per_usd_slot": round(xinwu_per_spin / anchor_coin_price, 3),
    "xinwu_per_usd_3735": round(50 / 19.99, 3),
    "skin_legend_coins": 3000, "skin_private_coins": 5000, "rank_condition": 2500,
    "skin_legend_usd_at_anchor": round(3000 * anchor_coin_price, 0),
    "skin_private_usd_at_anchor": round(5000 * anchor_coin_price, 0),
    "fuxiang_legend_opens": 4000, "fuxiang_key_per_usd": 4,
    "slot_packs": slot_packs,
    "pack_3735": [pk(i) for i in range(3735001, 3735010)],
}
json.dump(facts, open("_cache/config_facts.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: v for k, v in facts.items() if k not in ("slot_packs", "pack_3735")})
