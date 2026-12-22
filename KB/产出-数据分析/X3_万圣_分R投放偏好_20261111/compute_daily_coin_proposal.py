"""只读固定提交，计算每日累充新增兑换币；不写配置，不预测转化。"""
import csv
import io
import json
import math
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
REPO = r"C:\x3-project"
COMMIT = sys.argv[1] if len(sys.argv) > 1 else subprocess.check_output(
    ["git", "-C", REPO, "rev-parse", "origin/dev_festival"], text=True
).strip()
SOURCES = {}


def table(name):
    raw = subprocess.check_output([
        "git", "-C", REPO, "show", f"{COMMIT}:gdconfig/tsv/{name}.tsv"
    ]).decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(raw), delimiter="\t"))
    hi = next(i for i, row in enumerate(rows) if row and row[0].upper() == "ID")
    rows[hi][0] = "ID"
    data = [dict(zip(rows[hi], row)) for row in rows[hi + 1:] if row and row[0].isdigit()]
    SOURCES[name] = data
    return data


ao = {r["ID"]: r for r in table("ActvOnline__ActvOnline")}
craft = {r["ID"]: r for r in table("ActvCrafting__ActvCrafting")}
pool = table("ActvCrafting__ActvCraftingReward")
stages = table("ActvCrafting__ActvCraftingOtherReward")
rewards = table("Reward__Reward")
tasks = table("ActvTask__ActvTask")
daily = table("ActvKVKTask__ActvKvkTask")
packs = {r["ID"]: r for r in table("Pack__Pack")}
prices = {r["ID"]: r for r in table("Pack__PackPrice")}
shop = table("ActvExchange__ActvExchange")
cfg = craft[ao["101047"]["ContentID"]]
coin, key = cfg["Product"], cfg["Consume"]
shoprows = [r for r in shop if r["ContentID"] == ao["101357"]["ContentID"]]
assert all(r["NeedItem"] == coin for r in shoprows)
token = next(r for r in shoprows if r["ChangeItem"] == "1230")
token_price, token_limit = int(token["NeedItemNum"]), int(token["Limit"])
poolrows = [r for r in pool if r["Group"] == cfg["RewardGroup"]]
weight = sum(int(r["Weight"]) for r in poolrows)
coin_ev = 1 + sum(int(r["Weight"]) * int(r["ItemNum"]) for r in poolrows if r["ItemID"] == coin) / weight


def reward_qty(group, item):
    rows = [r for r in rewards if r["RewardID"] == group and r["ItemID"] == item]
    for r in rows:
        assert r["MaxNum"] in ("", r["MinNum"])
        assert r["DropType"] == "1" and r["DropPara"] == "10000"
    return sum(int(r["MinNum"]) for r in rows)


pack = packs["130112"]
assert pack["ID"] in ao["100652"]["RechargePointPackWhitelist"].split("|")
price = prices[pack["Price"]]
points = int(price["Points"])
paid_keys = reward_qty(pack["Content"], key)
assert paid_keys == 200 and points == 500
cumtasks = [r for r in tasks if r["ContentID"] == ao["100652"]["ContentID"]]
old_daily = [r for r in daily if r["Group"] == ao["103912"]["ContentID"]]
assert len(old_daily) == 1 and old_daily[0]["TaskType"] == "901"
daily_keys = reward_qty(old_daily[0]["Reward"], key)
free_keys = reward_qty(packs["212139"]["Content"], key)
assert daily_keys == 4 and free_keys == 1
stagerows = [r for r in stages if r["Group"] == cfg["OtherRewardGroup"]]
result = {
    "commit": COMMIT,
    "currency": coin,
    "scope": "新增每日49.99美元节日累充奖励的供币与兑换测算；不是整活动ROI定稿或转化预测",
    "confirmed": {"medium_daily_usd": "19.99", "medium_cards": 1, "large_daily_usd": "49.99"},
    "recommended_daily_coins": 1500,
    "shop": shoprows,
    "anchor_pack": pack,
    "anchor_price": price,
    "coin_ev_per_draw_including_fixed_product": coin_ev,
    "pool_weight": weight,
    "token_price": token_price,
    "token_limit": token_limit,
    "alternatives": [],
    "combined_scenarios": [],
}
for grant in (500, 1000, 1500, 2000):
    result["alternatives"].append({
        "daily_coins": grant,
        "days_one_token_from_grant_alone": math.ceil(token_price / grant),
        "days_all_three_from_grant_alone": math.ceil(token_price * token_limit / grant),
        "grant_7_days": 7 * grant,
        "grant_10_days": 10 * grant,
        "grant_28_days": 28 * grant,
    })
for days in (1, 3, 5, 6, 7, 10):
    cumkeys = sum(reward_qty(r["Reward"], key) for r in cumtasks if int(r["Count"]) <= days * points)
    for buy_box in (False, True):
        # 两场景都假设：每天一笔合资格节日包、累充629同窗且计分、原日任务/链首照领并开完。
        # False 的礼包是其他节日内容、无钥匙/勋章；仍能获得福箱累充返钥匙。
        n = cumkeys + days * (daily_keys + free_keys + (paid_keys if buy_box else 0))
        stagecoins = sum(reward_qty(r["RewardID"], coin) for r in stagerows if int(r["NeedTime"]) <= n)
        base = n * coin_ev + stagecoins
        for grant in (1000, 1500):
            result["combined_scenarios"].append({
                "days": days,
                "purchase_path": "每天130112钥匙锚点包" if buy_box else "每天其他节日包，无直接钥匙勋章",
                "cash_usd_nominal": round(days * 49.99, 2),
                "cumulative_reward_keys": cumkeys,
                "old_daily_and_free_keys": days * (daily_keys + free_keys),
                "paid_keys": days * paid_keys if buy_box else 0,
                "total_draws": n,
                "base_expected_coins": round(base, 4),
                "daily_grant": grant,
                "new_grant_coins": grant * days,
                "combined_expected_coins": round(base + grant * days, 4),
                "note": "期望币数不等于保底；不以floor(E币/价格)冒充E兑换数。未计BP/其它来源/已兑换支出。",
            })
result["shop_configured_capacity"] = {
    "rows": len(shoprows),
    "unique_goods": len({r["ChangeItem"] for r in shoprows}),
    "sum_price_times_configured_limit": sum(int(r["NeedItemNum"]) * int(r["Limit"]) for r in shoprows),
    "token_currency_capacity": token_price * token_limit,
    "note": "9999按配置乘积计，不宣称实际无限；总容量含不一定人人需要的商品，不能当实用需求。",
}
assert result["alternatives"][2]["days_one_token_from_grant_alone"] == 7
out = HERE / "每日兑换币_测算_20261111.json"
out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
# 仅归档相关源行，独立验收可直接复算。
relevant = {
    "commit": COMMIT,
    "ao": [ao[x] for x in ("101047", "101357", "100652", "103912")],
    "craft": cfg, "pool": poolrows, "stages": stagerows,
    "cumulative_tasks": cumtasks, "old_daily": old_daily,
    "packs": [pack, packs["212139"]], "price": price,
    "rewards": [r for r in rewards if r["RewardID"] in {
        *(s["RewardID"] for s in stagerows), *(t["Reward"] for t in cumtasks),
        old_daily[0]["Reward"], pack["Content"], packs["212139"]["Content"],
    }],
    "shop": shoprows,
}
(HERE / "每日兑换币_源行_20261111.json").write_text(json.dumps(relevant, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: result[k] for k in ("commit", "currency", "token_price", "token_limit", "coin_ev_per_draw_including_fixed_product", "alternatives", "shop_configured_capacity")}, ensure_ascii=False, indent=2))
for row in result["combined_scenarios"]:
    if row["daily_grant"] == 1500 and row["days"] in (7, 10):
        print(json.dumps(row, ensure_ascii=False))
