# -*- coding: utf-8 -*-
"""双倍券回归 · 配置三方确证②：只读 x3-project origin/<分支> 的 tsv（git show，仓根执行，不碰老仓/嵌套 checkout）。
输出 config_snapshot.json：两活动行、6 条领券任务、19 券包映射、19 新包+19 原包的价格/内容/限购、
奖励逐道具（新包 vs 原包，得出「多发的那一份」）、折扣券 Allowance 范围是否与 19 原包重叠。
复跑：python cfg_extract.py  （REFS 里加/换分支或 commit 即可）
"""
import csv, io, json, subprocess, os, sys
sys.stdout.reconfigure(encoding="utf-8")
REPO = r"C:\x3-project"
HERE = os.path.dirname(os.path.abspath(__file__))
# 窗口期线上版本 = 活动开场前最后一个 master commit（11-20 23:24 北京）；另取当前 master / dev_festival 对比
REFS = {"master@开场前": "365068f3c42350017ed437a1eee254070fa76d72",
        "origin/master": "origin/master", "origin/dev_festival": "origin/dev_festival"}


def tbl(ref, f):
    out = subprocess.run(["git", "-C", REPO, "show", f"{ref}:gdconfig/tsv/{f}"], capture_output=True)
    if out.returncode != 0:
        raise SystemExit(f"读不到 {ref}:{f}: {out.stderr[:200]}")
    rows = list(csv.reader(io.StringIO(out.stdout.decode("utf-8", "replace")), delimiter="\t"))
    h = rows[5]
    return [{h[i]: (r[i] if i < len(r) else "") for i in range(len(h)) if h[i]} for r in rows[6:] if r and r[0]]


def snap(ref):
    commit = subprocess.run(["git", "-C", REPO, "rev-parse", ref], capture_output=True, text=True).stdout.strip()
    ao = {r["ID"]: r for r in tbl(ref, "ActvOnline__ActvOnline.tsv") if r["ID"] in ("103740", "103741", "103745", "103746")}
    ao_keep = {k: {c: v[c] for c in v if v[c] and c in ("ID", "Name", "Desc", "ContentID", "ActvType", "IsOn", "GroupId",
                                                     "ActivityBoundPacks", "ItemRecycle", "UIOverride", "TimeController",
                                                     "PlayerLv", "MailID")} for k, v in ao.items()}
    tasks = [r for r in tbl(ref, "ActvTask__ActvTask.tsv") if r["ID"].startswith("37401") or r["ID"].startswith("37451")]
    tasks = [{k: v for k, v in r.items() if v} for r in tasks]
    cp = [r for r in tbl(ref, "ActvGiftCouponPack__ActvGiftCouponPack.tsv")]
    rdef = [r for r in tbl(ref, "ActvGiftCouponRDefault__ActvGiftCouponRDefault.tsv")]
    price = {r["Id"]: r for r in tbl(ref, "Pack__PackPrice.tsv")}
    pack = {r["ID"]: r for r in tbl(ref, "Pack__Pack.tsv")}
    item = {r["ID"]: r for r in tbl(ref, "Item__Item.tsv")}
    rw = {}
    for r in tbl(ref, "Reward__Reward.tsv"):
        rw.setdefault(r["RewardID"], []).append(r)

    def pinfo(pid):
        p = pack.get(pid)
        if not p:
            return None
        pr = price.get(p["Price"], {})
        cont = [{"item": x["ItemID"], "name": item.get(x["ItemID"], {}).get("Name", ""), "num": x["MinNum"]}
                for x in rw.get(p["Content"], [])]
        return {"id": pid, "name": p.get("列1", "") or p.get("Name", ""), "price_id": p["Price"],
                "usd": int(pr.get("Dollar", "0") or 0) / 100.0, "points": pr.get("Points", ""),
                "pack_type": p["PackType"], "content": p["Content"], "buy_count": p["BuyCount"],
                "time_cycle": p["TimeCycleID"], "allowance": p.get("Allowance", ""), "items": cont}

    pairs = []
    for r in cp:
        n, o = pinfo(r["ID"]), pinfo(r["OriginalPackID"])
        extra = []
        if n and o:
            on = {x["item"]: int(x["num"] or 0) for x in o["items"]}
            for x in n["items"]:
                d = int(x["num"] or 0) - on.get(x["item"], 0)
                if d:
                    extra.append({"item": x["item"], "name": x["name"], "extra": d})
        pairs.append({"coupon_pack": r["ID"], "original": r["OriginalPackID"], "category": r["Category"],
                      "family": r["Family"], "core": r["CoreItemIDs"], "new": n, "orig": o, "extra_items": extra})
    allow = [{"pack": k, "allowance": v["Allowance"], "name": v.get("列1", "")} for k, v in pack.items() if v.get("Allowance")]
    orig_ids = {r["OriginalPackID"] for r in cp}
    return {"ref": ref, "commit": commit, "actv_online": ao_keep, "tasks": tasks, "coupon_packs": pairs,
            "r_default": rdef, "coupon_item": {k: item.get(k, {}).get("Name") for k in ("3740000", "1278", "1279", "2100")},
            "allowance_pack_count": len(allow), "allowance_overlap_with_19_orig": [a for a in allow if a["pack"] in orig_ids],
            "allowance_overlap_with_19_new": [a for a in allow if a["pack"].startswith("37400")]}


if __name__ == "__main__":
    res = {k: snap(v) for k, v in REFS.items()}
    # 版本漂移：19 券包内容/价格在三个 ref 是否一致
    sig = {k: json.dumps([(p["coupon_pack"], p["new"] and p["new"]["usd"], p["extra_items"]) for p in v["coupon_packs"]], ensure_ascii=False)
           for k, v in res.items()}
    res["_drift"] = {"same_across_refs": len(set(sig.values())) == 1}
    with open(os.path.join(HERE, "config_snapshot.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    m = res["master@开场前"]
    print("commit", m["commit"], "drift-same:", res["_drift"])
    print("AO", json.dumps(m["actv_online"], ensure_ascii=False)[:1500])
    print("tasks", [(t["ID"], t.get("TaskType"), t.get("Count") or t.get("Parameter1")) for t in m["tasks"]])
    for p in m["coupon_packs"]:
        print(p["coupon_pack"], p["original"], p["new"]["usd"] if p["new"] else None, p["orig"]["buy_count"] if p["orig"] else None,
              p["orig"]["time_cycle"] if p["orig"] else None, p["extra_items"])
    print("allowance packs", m["allowance_pack_count"], "overlap orig", m["allowance_overlap_with_19_orig"], "overlap new", m["allowance_overlap_with_19_new"])
    print("rdefault", len(m["r_default"]))
