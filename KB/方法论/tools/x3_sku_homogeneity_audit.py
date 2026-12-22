# -*- coding: utf-8 -*-
r"""X3 同价档 SKU 同质化体检 + 独占物投放盘点。

2026-09-08 沉淀。起因＝制作人反馈「六个 $99.99 的礼包里装的东西一模一样，
所以大家只买一个就不买了。别人的做法是：第一个 $99.99 重放点别处买不到的好东西，
后面几个纯堆量」。为核这条现写了三段查询，本脚本把它们固化。

产出两张表：
  A) **同价档 SKU 同质化**：同一 GiftPriceCfg（价位）下所有 SKU 的内容，
     去掉钻石/VIP 这类通用底料后看「核心道具品类」重合度 —— 重合数高＝玩家只会买一个
  B) **独占物投放盘点**：本节日的外显/独占道具分别投在哪类渠道，
     分出「完全没投放 / 只在非付费渠道 / 只在BP轨 / 已在付费包」——
     前两类才是能拿来做「别处买不到」的弹药

★ 关键口径（踩过才知道）
  1) **「本节日付费包全集」用累充白名单取，别用 Pack 名关键字**。
     名字筛两头不准：角色名会把别的节日包网进来；而皮肤直购包名里根本没有节日名
     （`赛米拉-海盗船长·赛米拉`）。累充白名单（`ActvOnline` col50）就是运营认定的本节日付费包集合。
  2) **判价位用 `Price`(tsv idx7 → GiftPriceCfg id)**，不是旁边那列人读的美元数（idx6 是不导出的注释列，可能为空）。
  3) 比重合度要**先剥掉钻石(1002)/VIP点数(2022)**——几乎每个包都有，不剥的话全都"看起来不同"。
  4) 独占物「能不能用」要看**非付费渠道有没有先给掉**：已经在签到/通行证/兑换店发的，
     再塞进付费包就不是"买不到"了。

用法:
  python x3_sku_homogeneity_audit.py --repo <x3-project worktree> --whitelist-actv 100602   # 默认 C:/x3-project
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
  python x3_sku_homogeneity_audit.py --repo ... --whitelist-actv 100602 --price 115   # 只看某个价位
  python x3_sku_homogeneity_audit.py --repo ... --whitelist-actv 100602 --exclusive-kw 周年,纪念卡,典藏,表情,头衔

⚠️ 在自己的 worktree 里跑（主仓有隔离闸门，见 memory workflow_x3_multiagent_worktree）。
"""
from __future__ import annotations
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FILLER = {"1002": "钻石", "2022": "VIP点数"}          # 通用底料，比重合度时剥掉
KNOWN = {"1057": "航海罗盘", "1226": "庆典钥匙", "1228": "寻宝券", "1214": "庆典弹珠",
         "1227": "勋章", "52003": "万能传奇信物"}


def load_tsv(path, id_col=0):
    out = []
    with open(path, encoding="utf-8") as f:
        for i, ln in enumerate(f):
            c = ln.rstrip("\n").split("\t")
            if i < 4 or not c or not c[id_col].strip().isdigit():
                continue
            out.append(c)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--whitelist-actv", type=int, required=True,
                    help="拿哪个累充活动的白名单当「本节日付费包全集」（col50）")
    ap.add_argument("--price", help="只看某个 GiftPriceCfg（如 115=$99.99）；留空=逐档汇总")
    ap.add_argument("--exclusive-kw", default="周年,纪念卡,典藏,表情,头衔,称号,皮肤,套装,互动",
                    help="独占物候选的 Item 名关键字，逗号分隔")
    a = ap.parse_args()
    R = RR.gdconfig_dir(a.repo).replace(os.sep, "/")   # 拒老仓；下游按 {R}/tsv/ 拼

    packs = {}
    for c in load_tsv(f"{R}/tsv/Pack__Pack.tsv"):
        packs[c[0].strip()] = {"name": c[2] if len(c) > 2 else "",
                               "gp": (c[7].strip() if len(c) > 7 else ""),
                               "grp": (c[13].strip() if len(c) > 13 else "")}
    rows = {int(c[0]): c for c in load_tsv(f"{R}/tsv/ActvOnline__ActvOnline.tsv")}
    wl = set(x for x in rows[a.whitelist_actv][49].split("|") if x.strip())
    print(f"本节日付费包全集（来自累充 {a.whitelist_actv} 白名单）= {len(wl)} 个\n")

    items = collections.defaultdict(list)      # 奖励组 -> [(道具id, 数量)]
    where = collections.defaultdict(set)       # 道具id -> {奖励组}
    for c in load_tsv(f"{R}/tsv/Reward__Reward.tsv"):
        if not c[1].strip().isdigit():
            continue
        items[c[1].strip()].append((c[3].strip(), c[5].strip()))
        where[c[3].strip()].add(c[1].strip())

    itn = {c[0].strip(): (c[2] if len(c) > 2 else "")
           for c in load_tsv(f"{R}/tsv/Item__Item.tsv")}
    lab = lambda i: KNOWN.get(i, itn.get(i, i)[:14] or i)

    # ---------- A) 同价档同质化 ----------
    by_price = collections.defaultdict(list)
    for p in wl:
        info = packs.get(p)
        if info and info["gp"]:
            by_price[info["gp"]].append(p)
    prices = [a.price] if a.price else sorted(by_price, key=lambda x: -len(by_price[x]))

    for gp in prices:
        pl = by_price.get(gp, [])
        if not pl:
            continue
        print("=" * 78)
        print(f"A) GiftPriceCfg={gp}  共 {len(pl)} 个 SKU")
        print("=" * 78)
        print(f"  {'Pack':<10}{'名称':<30}{'核心道具(剥掉钻石/VIP)':<36}底料")
        sig = collections.Counter()
        for pid in sorted(pl, key=lambda x: int(x)):
            inv = items.get(packs[pid]["grp"], [])
            d = dict(inv)
            core = [f"{lab(i)}x{n}" for i, n in inv if i not in FILLER]
            key = ",".join(sorted(lab(i) for i, _ in inv if i not in FILLER)) or "(无核心道具)"
            sig[key] += 1
            filler = "+".join(f"{FILLER[k]}{d[k]}" for k in FILLER if k in d) or "无"
            print(f"  {pid:<10}{packs[pid]['name'][:28]:<30}{','.join(core)[:34]:<36}{filler}")
        print(f"\n  --- 按核心道具品类归类（数字≥2 = 玩家眼里「一样的东西」）---")
        for k, n in sig.most_common():
            flag = "  🔴 雷同" if n >= 2 else ""
            print(f"    {n:>2} 个 SKU -> {k}{flag}")
        dup = sum(n for k, n in sig.items() if n >= 2)
        print(f"\n  同质化 SKU 占比: {dup}/{len(pl)}")
        print()

    # ---------- B) 独占物投放盘点 ----------
    bp_grp = set()
    p = f"{R}/tsv/ActvBattlePassScore__BattlePassScoreReward.tsv"
    if os.path.exists(p):
        for c in load_tsv(p):
            for v in c[4:8]:
                if v.strip().isdigit():
                    bp_grp.add(v.strip())
    grp2pack = collections.defaultdict(list)
    for pid, info in packs.items():
        if info["grp"]:
            grp2pack[info["grp"]].append(pid)

    kws = [k.strip() for k in a.exclusive_kw.split(",") if k.strip()]
    cand = {i: n for i, n in itn.items() if any(k in n for k in kws)}
    print("=" * 78)
    print(f"B) 独占物投放盘点（Item 名命中 {kws}，共 {len(cand)} 个）")
    print("=" * 78)
    buckets = collections.defaultdict(list)
    for iid, nm in cand.items():
        gs = where.get(iid, set())
        paid = [q for g in gs for q in grp2pack.get(g, []) if packs.get(q, {}).get("gp")]
        inbp = [g for g in gs if g in bp_grp]
        if not gs:
            buckets["🟢 完全没投放（最纯的独占弹药）"].append((iid, nm))
        elif paid:
            buckets["已在付费包（不能再当独占卖点）"].append((iid, nm))
        elif inbp:
            buckets["🟡 只在BP轨（已有归属，别重复）"].append((iid, nm))
        else:
            buckets["🟢 只在非付费渠道（签到/兑换/累充档）"].append((iid, nm))
    for k in ("🟢 完全没投放（最纯的独占弹药）", "🟢 只在非付费渠道（签到/兑换/累充档）",
              "🟡 只在BP轨（已有归属，别重复）", "已在付费包（不能再当独占卖点）"):
        v = buckets.get(k, [])
        print(f"\n  --- {k}：{len(v)} 个 ---")
        for iid, nm in sorted(v, key=lambda x: int(x[0]))[:20]:
            print(f"      {iid:<9}{nm[:44]}")

    print("\n" + "=" * 78)
    print("用法提示：A 表里「雷同」的组＝可以只留一个做主位、其余纯堆量；")
    print("          主位从 B 表的 🟢 两类里挑独占物塞进去（『完全没投放』优先）。")
    print("          ☠ 别挑 🟡/已在付费包 的——那不算『别处买不到』。")
    print("=" * 78)


if __name__ == "__main__":
    main()
