"""X3 网页弹珠 · 走网页通道连打 N 局（服务端按发射角标定落点结算）并核每颗金币
每局：marbleStart（服务端扣弹珠、下发发射角）→ marbleSimulate（故意上报全落最高槽 + 超大碰撞，验证服务端不采信）。
金币按 ack.rewards 里的槽位产出道具累计；同时按配置 ExpectSlot 算出本批发射角的标定分布，供与原生实打对比。
  python x3_webactv_marble_web_run.py --activity-id <实例id> --games 10 --num 100 --out <目录>
"""
import argparse
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3_webactv_rpc import call  # noqa: E402

TSV = r"C:\x3p-wt-webactv\gdconfig\tsv"


def load(name):
    rows = list(csv.reader(open(os.path.join(TSV, name), encoding="utf-8"), delimiter="\t"))
    hi = next(i for i, r in enumerate(rows[:12]) if r and r[0] == "ID")
    return [dict(zip(rows[hi], r)) for r in rows[hi + 1:] if r and r[0].strip().isdigit()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--activity-id", required=True)
    ap.add_argument("--cfg", type=int, default=101042)
    ap.add_argument("--games", type=int, default=10)
    ap.add_argument("--num", type=int, default=100)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    online = load("ActvOnline__ActvOnline.tsv")
    cfg = next(r for r in load("ActvMarble__ActvMarble.tsv") if r["ID"] == next(o["ContentID"] for o in online if o["ID"] == str(a.cfg)))
    angles = load("ActvMarble__ActvMarbleAngle.tsv")
    rewards = load("ActvMarble__ActvMarbleReward.tsv")
    slot_item = {r["ItemID"] for r in rewards if r["Group"] in (cfg["SlotRewardGroup"], cfg["WelfareSlotRewardGroup"])}
    slot_coin = {w: {int(r["Index"]): int(r["ItemNum"]) for r in rewards if r["Group"] == cfg["WelfareSlotRewardGroup" if w else "SlotRewardGroup"]}
                 for w in (False, True)}
    r = call("action", {"activityId": a.activity_id, "action": "marbleOpen", "args": {}})
    print("open", r.get("ok"), r.get("error"))
    games, stat = [], {False: {"n": 0, "coins": 0, "slots": collections.Counter()}, True: {"n": 0, "coins": 0, "slots": collections.Counter()}}
    for g in range(a.games):
        snap = call("snapshot", {})["data"]
        md = next(x for x in snap["activities"] if x["cfgId"] == a.cfg)["data"]["marbleData"]
        welfare = bool(md.get("welfareUnlocked"))
        r = call("action", {"activityId": a.activity_id, "action": "marbleStart",
                            "args": {"marbleNum": a.num, "launchPortIdx": g % int(cfg["LaunchPortNum"]), "isWelfareLevel": welfare}})
        if not r.get("ok"):
            print("start err", r.get("error"))
            break
        ack = r["data"]["ack"]
        da, port = ack["dropAngle"], ack.get("launchPortIdx", 0)
        fake = {"result": [int(cfg["SlotNum"]) // 2] * len(da), "collideNum": [999] * int(cfg["RingNum"])}
        r2 = call("action", {"activityId": a.activity_id, "action": "marbleSimulate", "args": fake})
        if not r2.get("ok"):
            print("end err", r2.get("error"))
            break
        coins = sum(int(x["num"]) for x in r2["data"]["ack"].get("rewards", []) if str(x["itemID"]) in slot_item)
        grp = cfg["WelfareAngleGroup" if welfare else "AngleGroup"]
        exp = {(int(x["PortIndex"]), int(float(x["Angle"]))): int(x["ExpectSlot"]) for x in angles if x["Group"] == grp}
        s = stat[welfare]
        cal = [exp.get((port, int(ang)), -1) for ang in da]
        slot_coins = sum(slot_coin[welfare].get(x, 0) for x in cal)
        s["n"] += len(da)
        s["coins"] += slot_coins
        s["total"] = s.get("total", 0) + coins
        for x in cal:
            s["slots"][x] += 1
        # 结算总额 = 标定落点的槽位产出 + 幸运环产出（同道具合并发放），只要 ≥ 槽位产出且远小于假上报应得即说明按标定结
        games.append({"welfare": welfare, "port": port, "marbles": len(da), "settledCoins": coins, "calibratedSlotCoins": slot_coins,
                      "fakeReportWouldGive": len(da) * slot_coin[welfare].get(int(cfg["SlotNum"]) // 2, 0)})
        print("game", g + 1, "welfare", welfare, "port", port, "marbles", len(da), "settled", coins, "calibSlotCoins", slot_coins, flush=True)
    out = {"games": games}
    for w, s in stat.items():
        if s["n"]:
            out["welfare" if w else "main"] = {"marbles": s["n"], "slotCoinPerMarble": round(s["coins"] / s["n"], 2),
                                               "settledCoinPerMarble(含幸运环)": round(s.get("total", 0) / s["n"], 2),
                                               "calibratedSlots": [s["slots"][i] for i in range(int(cfg["SlotNum"]))]}
            print("welfare" if w else "main", out["welfare" if w else "main"])
    json.dump(out, open(os.path.join(a.out, "marble_web_run.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
