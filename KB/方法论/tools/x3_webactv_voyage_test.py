"""X3 大富翁（航海之路）· 网页掷骰 N 次一致性测试
大富翁的骰子点数与走格全在服务端（随机骰服务端 Random(1..6)，精准骰校验步数），客户端只播动画。
这里走网页通道批量掷骰，逐批核：①点数分布 ②落点 = 上一落点 + 点数（按棋盘格数取模，对得上服务端 isLandIndex）
③网页弹的奖励（ack.rewards）与背包实际增量一致。最后把终点落点报出来，供登录游戏原生界面对照。
  python x3_webactv_voyage_test.py --activity-id <实例id> --rolls 1000 --batch 10 --out <目录>
"""
import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3_webactv_rpc import call  # noqa: E402


def voy(snap, cfg_id):
    a = next(x for x in snap["activities"] if x["cfgId"] == cfg_id)
    return a["data"]["voyageData"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--activity-id", required=True)
    ap.add_argument("--cfg", type=int, default=102813)
    ap.add_argument("--item", type=int, default=1057, help="随机骰道具")
    ap.add_argument("--rolls", type=int, default=1000)
    ap.add_argument("--batch", type=int, default=10)
    ap.add_argument("--board", type=int, default=24, help="棋盘格数（落点编号 1..board）")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    snap = call("snapshot", {})["data"]
    pos = voy(snap, a.cfg)["landIndex"]
    inv = snap["inventory"]
    dice, steps_log, reward_mismatch, errors = collections.Counter(), [], [], []
    done = 0
    while done < a.rolls:
        n = min(a.batch, a.rolls - done)
        r = call("action", {"activityId": a.activity_id, "action": "voyage", "args": {"itemId": a.item, "num": n, "step": 0}})
        if not r.get("ok"):
            errors.append(r.get("error"))
            break
        ack, snap2 = r["data"]["ack"], r["data"]["snapshot"]
        for s in ack.get("stepInfos", []):
            dice[s["step"]] += 1
        steps_log.append({"from": pos, "steps": [s["step"] for s in ack.get("stepInfos", [])], "to": ack.get("isLandIndex"),
                          "rewards": ack.get("rewards", []), "itemBefore": int(inv.get(str(a.item), 0)),
                          "itemAfter": int(snap2["inventory"].get(str(a.item), 0))})
        # 奖励核对：ack.rewards 汇总 vs 背包增量（掷骰道具本身另算）
        got = collections.Counter()
        for x in ack.get("rewards", []):
            got[str(x["itemID"])] += int(x["num"])
        inv2 = snap2["inventory"]
        for k, v in got.items():
            delta = int(inv2.get(k, 0)) - int(inv.get(k, 0)) + (n if k == str(a.item) else 0)
            if delta != v:
                reward_mismatch.append({"batch": len(steps_log), "item": k, "ack": v, "inventory": delta})
        pos, inv = ack.get("isLandIndex"), inv2
        done += n
    # 落点核对：落点编号 1..board，(from-1+点数和) % board + 1 == to
    board = a.board
    pos_bad = [x for x in steps_log if (x["from"] - 1 + sum(x["steps"])) % board + 1 != x["to"]]
    total = sum(dice.values())
    res = {"rolls": total, "dice": {k: dice[k] for k in sorted(dice)}, "diceShare": {k: round(dice[k] / max(1, total), 4) for k in sorted(dice)},
           "board": board, "positionMismatch": pos_bad[:20], "positionMismatchCount": len(pos_bad),
           "rewardMismatch": reward_mismatch[:20], "rewardMismatchCount": len(reward_mismatch), "errors": errors,
           "finalLandIndex": pos, "finalVoyageData": voy(call("snapshot", {})["data"], a.cfg)}
    json.dump({"result": res, "steps": steps_log}, open(os.path.join(a.out, "voyage_test.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "finalVoyageData"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
