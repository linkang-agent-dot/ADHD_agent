# -*- coding: utf-8 -*-
"""吃 box_settle_raw.json，出终端表（HTML 版走 box_settle_html.py）"""
import json, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__))
r = json.load(open(os.path.join(D, "box_settle_raw.json"), encoding="utf-8"))
CFG, slots, packs = r["cfg"], r["slots"], r.get("key_packs", {})
tiers = {int(k): v for k, v in CFG["rank_tiers"].items()}
cap = {int(k): v for k, v in CFG["rank_cap"].items()}

rows = []
for e in r["exchange"]:
    sid = e["reason_sub_id"].split("_")[-1]
    s = slots.get(sid, {})
    price = s.get("price", 0) or 1
    copies = e["medals"] // price
    lim = s.get("limit", 0)
    rows.append(dict(sid=sid, name=s.get("name") or s.get("item"), price=price, limit=lim,
                     users=e["users"], medals=e["medals"], copies=copies,
                     per_user=copies / e["users"],
                     fill=(copies / e["users"] / lim * 100) if lim else None))
rows.sort(key=lambda x: -x["medals"])
spent = sum(x["medals"] for x in rows)
gain = {x["reason_id"]: x for x in r["medal_flow"] if x["change_type"] == "1"}
tot_gain = sum(x["amt"] for x in gain.values())
tot_spend = sum(x["amt"] for x in r["medal_flow"] if x["change_type"] == "2")
op = r["opens"][0]
rk = sorted(r["rank"], key=lambda x: -x["tier"])
for x in rk:
    x["box_usd"] = x["core_usd"] + x["bp_usd"] + x["bundle_usd"]
rk_users = sum(x["users"] for x in rk)
rk_all = sum(x["all_usd"] for x in rk)
rk_box = sum(x["box_usd"] for x in rk)
rk_opens = sum(x["opens"] for x in rk)
rk_bought = sum(x["keys_bought"] for x in rk)
rk_got = sum(x["keys_got"] for x in rk)
coh = {x["grp"]: x for x in r["cohort"]}
all_usd = sum(x["usd"] for x in r["cohort"])
all_payers = sum(x["payers"] for x in r["cohort"])
ls = {x["grp"]: x for x in r["line_split"]}
line_usd = sum(x["usd"] for x in r["line_split"])
line_buyers = sum(x["buyers"] for x in r["line_split"])
ksrc = sorted(r["key_src"], key=lambda x: -x["amt"])
ktot = sum(x["amt"] for x in ksrc)
kbuy = sum(x["amt"] for x in ksrc if x["reason_id"] == "buy_gift")
exch_users = [x for x in r["medal_flow"] if x["change_type"] == "2"][0]["users"]

f = lambda n: "{:,}".format(int(n))
m = lambda n: "${:,.0f}".format(n)

print("=" * 100)
print("X3 %s · 结算后全量（窗口 %s ~ %s · 96 服）" % (CFG["name"], CFG["d1"], CFG["d2"]))
print("=" * 100)
print("\n【盘子】开箱 %s 人 / %s 服 / %s 次   勋章产出 %s → 兑换消耗 %s（沉淀 %s，%.1f%%）"
      % (f(op["openers"]), op["servers"], f(op["opens"]), f(tot_gain), f(tot_spend),
         f(tot_gain - tot_spend), (tot_gain - tot_spend) / tot_gain * 100))
print("        兑换渗透 %s/%s = %.1f%%   |   福箱线全服收入 %s / %s 买家"
      % (f(exch_users), f(op["openers"]), exch_users / op["openers"] * 100, m(line_usd), f(line_buyers)))

print("\n" + "-" * 100)
print("【兑换商店 · AO %s】13 个兑换位，按吃掉的勋章排序" % CFG["ao"])
print("-" * 100)
print("%-8s %-16s %8s %6s %8s %10s %7s %10s %7s %9s"
      % ("兑换位", "商品", "单价", "限购", "兑换人", "份数", "人均", "吃掉勋章", "占比", "限购达成"))
for x in rows:
    fill = ("%.0f%%" % x["fill"]) if x["fill"] is not None else "-"
    print("%-8s %-16s %8s %6s %8s %10s %7.1f %10s %6.1f%% %9s"
          % (x["sid"], x["name"][:16], f(x["price"]), x["limit"] or "∞", f(x["users"]),
             f(x["copies"]), x["per_user"], f(x["medals"]), x["medals"] / spent * 100, fill))

print("\n" + "-" * 100)
print("【排行榜 2010 · 跨服单组(96服一个榜) · 09-14 真实结算名单】")
print("-" * 100)
print("%-10s %8s %12s %12s %11s %12s %8s %10s %8s"
      % ("名次段", "实际/名额", "福箱线付费", "核心钥匙包", "通行证", "全游戏付费", "福箱占比", "人均开箱", "钥匙靠买"))
for x in rk:
    print("%-10s %5s/%-3s %12s %12s %11s %12s %7.0f%% %10s %7.0f%%"
          % (tiers.get(x["tier"], "?"), x["users"], cap.get(x["tier"], "?"), m(x["box_usd"]),
             m(x["core_usd"]), m(x["bp_usd"]), m(x["all_usd"]), x["box_usd"] / x["all_usd"] * 100,
             f(x["avg_opens"]), x["keys_bought"] / x["keys_got"] * 100 if x["keys_got"] else 0))
print("%-10s %5s/%-3s %12s %12s %11s %12s %7.0f%% %10s %7.0f%%"
      % ("合计", rk_users, sum(cap.values()), m(rk_box), m(sum(x["core_usd"] for x in rk)),
         m(sum(x["bp_usd"] for x in rk)), m(rk_all), rk_box / rk_all * 100,
         f(rk_opens / rk_users), rk_bought / rk_got * 100))

print("\n【福箱线收入归属】全服 %s / %s 买家" % (m(line_usd), f(line_buyers)))
LB = {"A_rank": "榜上 %d 人" % rk_users, "B_other": "其余买家"}
for k in ("A_rank", "B_other"):
    if k in ls:
        c = ls[k]
        print("   %-12s %5s 买家  %11s  占福箱线 %5.1f%%" % (LB[k], f(c["buyers"]), m(c["usd"]), c["usd"] / line_usd * 100))
print("   ⚠️ 同一批人在全游戏口径下只占 %.1f%%（%s / %s）——判榜的威力用福箱线口径"
      % (rk_all / all_usd * 100, m(rk_all), m(all_usd)))

print("\n【钥匙从哪来】全服入账 %s 把" % f(ktot))
SRC = {"activity_reward": "活动奖励(免费投放)", "buy_gift": "礼包购买(含免费位)",
       "activity_battle_pass_score_reward": "BP积分奖励",
       "item_op_activity_unclaimed_reward": "关服未领补发",
       "activity_progress_pack_final_reward": "进度礼包终奖",
       "activity_exchange": "其他兑换", "item_op_activity_wishing_pool_reward": "许愿池", "igame": "GM"}
for x in ksrc:
    print("   %-22s %8s人 %12s %5.1f%%" % (SRC.get(x["reason_id"], x["reason_id"]), f(x["users"]),
                                          f(x["amt"]), x["amt"] / ktot * 100))
print("   大盘只有 %.1f%% 的钥匙是买的，但榜上 %d 人 %.0f%% 靠买（%s/%s）"
      % (kbuy / ktot * 100, rk_users, rk_bought / rk_got * 100, f(rk_bought), f(rk_got)))

print("\n【三人群对照 · 全游戏口径（只看活动覆盖到谁，不能当活动收入）】全服付费 %s 人 / %s"
      % (f(all_payers), m(all_usd)))
lbl = {"A_rank": "榜上 %d 人" % rk_users, "B_open_norank": "开箱未上榜", "C_no_open": "未开箱"}
for k in ("A_rank", "B_open_norank", "C_no_open"):
    c = coh[k]
    print("   %-12s %6s 人  %11s  占收入 %5.1f%%  ARPPU %8s"
          % (lbl[k], f(c["payers"]), m(c["usd"]), c["usd"] / all_usd * 100, m(c["usd"] / c["payers"])))
print("   开箱人群(%s人)付费率 %.1f%%；榜上 %d 人吃掉 %.1f%% 开箱量"
      % (f(op["openers"]), (coh["A_rank"]["payers"] + coh["B_open_norank"]["payers"]) / op["openers"] * 100,
         rk_users, rk_opens / op["opens"] * 100))
