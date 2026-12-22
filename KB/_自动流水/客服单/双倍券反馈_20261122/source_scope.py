"""只读比对三笔券包订单的奖励配置与已到账资产。"""
from pathlib import Path
import subprocess
import csv
import io
import json
from datetime import datetime

ROOT = Path(__file__).resolve().parent
REF = "origin/master"


def git(*args):
    return subprocess.run(["git", "-C", r"C:\x3-project", *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", check=True).stdout


def rows(name):
    text = git("show", f"{REF}:gdconfig/tsv/{name}.tsv")
    return list(csv.reader(io.StringIO(text), delimiter="\t"))


def main():
    commit = git("rev-parse", REF).strip()
    raw = rows("ActvGiftCouponPack__ActvGiftCouponPack")
    header = next(r for r in raw if "OriginalPackID" in r)
    rules = {r[0]: dict(zip(header, r)) for r in raw if r and r[0].isdigit()}
    raw = rows("Pack__Pack")
    header = next(r for r in raw if "PackType" in r)
    packs = {r[0]: dict(zip(header, r)) for r in raw if r and r[0].isdigit()}
    raw = rows("Reward__Reward")
    header = next(r for r in raw if "RewardID" in r)
    rewards = [dict(zip(header, r)) for r in raw if r and r[0].isdigit()]
    assets = json.loads((ROOT / "2456727_assets.json").read_text(encoding="utf-8"))["rows"]
    result = []
    for pid in ["3740002", "3740004", "3740007"]:
        rule = rules[pid]
        original = rule["OriginalPackID"]
        current_reward = packs[pid]["Content"]
        original_reward = packs[original]["Content"]
        current_rows = [r for r in rewards if r["RewardID"] == current_reward]
        original_rows = [r for r in rewards if r["RewardID"] == original_reward]
        received = {r["asset_id"].split("_")[-1]: r["change_count"] for r in assets
                    if r["reason_sub_id"] == pid and r["change_type"] == "1"}
        expected = {r["ItemID"]: int(r["MinNum"]) for r in current_rows}
        assert received == expected, (pid, received, expected)
        result.append({"coupon_pack": {k: packs[pid].get(k) for k in ["ID", "Price", "Content", "Name"]},
                       "rule": rule, "original_pack": {k: packs[original].get(k) for k in ["ID", "Price", "Content", "Name"]},
                       "coupon_rewards": current_rows, "original_rewards": original_rows,
                       "actual_received": received, "matches": True})
        print(pid, "original", original, "received", received, "ALL MATCH")
    source = {"checked_at": datetime.now().isoformat(), "reference": REF, "commit": commit,
              "source_tables": ["gdconfig/tsv/ActvGiftCouponPack__ActvGiftCouponPack.tsv", "gdconfig/tsv/Pack__Pack.tsv",
                                "gdconfig/tsv/Reward__Reward.tsv"], "packs": result}
    (ROOT / "source-scope.json").write_text(json.dumps(source, ensure_ascii=False, indent=2), encoding="utf-8")
    print("source_commit", commit)
    client = git("show", f"{REF}:client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs").splitlines()
    start = next(i for i, line in enumerate(client) if "private static void BindRewards" in line)
    (ROOT / "client_display_evidence.txt").write_text(f"{REF}@{commit}\n" + "\n".join(
        f"{i + 1}: {line}" for i, line in enumerate(client) if start <= i < start + 43), encoding="utf-8")


if __name__ == "__main__":
    main()
