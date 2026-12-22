# -*- coding: utf-8 -*-
"""X3 节日「数值文档」生成器 —— 按深海节数值体系总览的五段式，ROI 走权威钻石口径。

范式来源：KB\\产出-数值设计\\X3_深海节\\深海节数值体系总览_投放感受.html
  ① 节奏（谁什么时候开）② 价位带分布 ③ 付费深度阶梯 ④ 逐模块数值 ⑤ 投放诊断

★ROI 口径（[[reference_x3_roi_valuation]] 唯一权威，别再自编）：
  - 1 USD = 500 钻；礼包钻石价值 = Σ(道具钻石价 × 数量)；ROI = 钻石价值 ÷ (USD×500)
  - 道具钻石价来自 GSheet「道具表」缓存（--itemvalue 传入的 TSV）
  - X3 礼包 ROI 正常带 = 17~19x（钻石口径）。⚠️ 2.x~3.x 一律是美元锚口径，别混用
  - 查不到钻石价的道具计 0 并单列「未估值道具」，避免静默低估

用法：
  python x3_festival_numeric_doc.py --repo <gdconfig worktree> --itemvalue item_value.tsv \
      --drops moddrops.tsv --outdir <目录>
产出：4 份 TSV（节奏/价位带/逐模块/未估值），可直接灌 GSheet。
"""
import argparse, csv, os, sys
from collections import defaultdict, OrderedDict
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

USD2GEM = 500
ROI_BAND = (17, 19)

# 本节日新建道具的钻石单价补充（GSheet 道具表只收历史道具，新券必须手补）
# 每条都写依据，依据见 [[reference_x3_roi_valuation]]；没依据的别猜、留空让它进「未估值」名单
EXTRA_GEM = {
    "1057": (500.0, "航海罗盘＝500钻/个：纯售卖包 Pack 13017/13018/13019/13020 四档精确 1.00 个/$（ROI 1.0 的纯罗盘包）"),
    "1226": (125.0, "周年庆典钥匙＝125钻：对位马戏门票 1209 实测 125 钻（⚠️Item.col35 参考价 500 是继承错值，别用）"),
    "1228": (800.0, "周年寻宝券＝800钻：对位马戏团寻宝券 1207 的 ROI 口径值（外圈期望产出反推 690~950，取 800）"),
    "1227": (0.0, "周年纪念勋章＝纯活动兑换币，不折钻（它的价值由珍宝集市兑换物决定，折钻会双计）"),
    "1215": (0.0, "弹珠币＝纯活动兑换币，同上不折钻"),
    "1218": (0.0, "高级兑换券＝纯活动兑换币，同上不折钻"),
    "1214": (40.0, "庆典弹珠＝40钻：1207:1214 每美元比 20:1，1207 记 800 钻 ⇒ 40 钻（口径见 blockA 弹珠段）"),
}
# 外显/收藏类 UseEffect（不折钻：价值由稀缺性与榜奖独占性定，折钻会误导）
COSMETIC_USE = {"4", "9", "14", "15", "18", "22"}

# 模块 → (周次, 开放日, 性质)  性质：付费主线/付费货架/免费参与/混合
SCHEDULE = {
    "周年福箱·池1(凌霜) W1-W2": ("W1", "D0 09-04", "付费主线"),
    "大富翁·凌霜期 W1": ("W1", "D0 09-04（卡链 D4 开卖）", "付费主线"),
    "巡游集市 W1": ("W1", "D0 随大富翁", "混合"),
    "罗盘累充(绑大富翁)": ("W1", "D4 09-08 起10天", "付费货架"),
    "巡游通行证BP·期1": ("W1", "D0", "付费货架"),
    "福箱通行证BP W1-W2": ("W1", "D0 随福箱", "付费货架"),
    "珍宝集市·期1": ("W1", "D0", "混合"),
    "周年签到·期1": ("W1", "D0", "免费参与"),
    "每日礼包 W1": ("W1", "D0", "付费货架"),
    "周年累充·套1 W1-W2": ("W1", "D0", "付费货架"),
    "周年酒馆(跨服)": ("W1", "D0-D9", "免费参与"),
    "限时抢购·W1场": ("W1", "已砍不上", "付费货架"),
    "巡游拼图·期1": ("W1", "D0", "免费参与"),
    "大富翁·赛米拉期 W2": ("W2", "D7 待拍", "付费主线"),
    "巡游集市 W2": ("W2", "随赛米拉期", "混合"),
    "弹珠·庆典弹弹乐 W2": ("W2", "D7 09-11", "付费主线"),
    "扭蛋机 W2": ("W2", "D7", "付费货架"),
    "扭蛋庆功积分 W2": ("W2", "随扭蛋机", "免费参与"),
    "星光集结BP W2(跨服)": ("W2", "D7 挂弹珠", "付费货架"),
    "节日周卡 W2": ("W2", "D7", "付费货架"),
    "周年福箱·池2(柳柳) W3-W4": ("W3", "D14 09-18", "付费主线"),
    "大富翁·柳柳期 W3": ("W3", "D14（卡链 D18 开卖）", "付费主线"),
    "巡游集市 W3": ("W3", "随柳柳期", "混合"),
    "巡游拼图·期2": ("W3", "D14", "免费参与"),
    "珍宝集市·期2": ("W3", "D14", "混合"),
    "每日礼包 W3": ("W3", "D14", "付费货架"),
    "巡游通行证BP·期2": ("W3", "D14", "付费货架"),
    "周年签到·期2": ("W3", "D14", "免费参与"),
    "限时抢购·W3场": ("W3", "D14 待拍", "付费货架"),
    "许愿池 W3(跨服)": ("W3", "D14", "混合"),
    "寻宝累充·套2 W3-W4": ("W3", "D14", "付费货架"),
    "每日充值任务 W3-W4": ("W3", "D14 随套2", "付费货架"),
    "装饰阶梯·周年垂钓 W3": ("W3", "D14", "付费货架"),
    "大富翁·海盗期 W4": ("W4", "D21 待拍", "付费主线"),
    "巡游集市 W4": ("W4", "随海盗期", "混合"),
    "挖孔·周年寻宝 W4": ("W4", "D21 09-25", "付费主线"),
    "门票阶梯礼包 W4": ("W4", "随寻宝", "付费货架"),
    "星光集结BP W4(跨服)": ("W4", "D21 挂寻宝", "付费货架"),
    "扭蛋机 W4": ("W4", "D21", "付费货架"),
    "扭蛋庆功积分 W4": ("W4", "随扭蛋机", "免费参与"),
    "拜访·庆典之约 W4": ("W4", "D21", "付费货架"),
}

def g(r, i):
    return r[i].strip() if len(r) > i else ""

def dat(rows):
    return [r for r in rows if r and r[0].strip().isdigit()]

def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="\t", quotechar='"'))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--itemvalue", required=True)
    ap.add_argument("--drops", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)

    # 道具钻石价值
    gem = {}
    for r in rd(a.itemvalue)[1:]:
        if len(r) >= 3 and r[1].strip().isdigit() and r[2].strip():
            try:
                gem[r[1].strip()] = float(r[2].strip())
            except ValueError:
                pass
    print("道具钻石价条目:", len(gem))

    T = lambda rel: rd(os.path.join(a.repo, "tsv", rel))
    ihdr = T("Item__Item.tsv")[4]
    ni = ihdr.index("TXT_名字") if "TXT_名字" in ihdr else 3
    iname = {r[0]: g(r, ni) for r in dat(T("Item__Item.tsv"))}
    rw = defaultdict(list)
    for r in dat(T("Reward__Reward.tsv")):
        rw[g(r, 1)].append(r)
    packs = {r[0]: r for r in dat(T("Pack__Pack.tsv"))}
    # PackPrice 档位 → 美元。⚠️col1「美金价格」是 **美分**（499 = $4.99），必须 ÷100
    ppr = {}
    for r in dat(T("Pack__PackPrice.tsv")):
        cents = g(r, 1)
        if cents.isdigit():
            ppr[r[0]] = int(cents) / 100.0
    # 周年礼包全集：从 drops 里出现过的 Pack + 已知段位
    drops = rd(a.drops)[1:]
    pack_ids = OrderedDict()
    for r in drops:
        coord = g(r, 6)
        if coord.startswith("Pack"):
            pid = coord[4:].strip()
            if pid in packs:
                pack_ids[pid] = g(r, 0)
        for tok in (g(r, 1),):
            for w_ in tok.replace("（", " ").replace("）", " ").split():
                if w_.isdigit() and w_ in packs and len(w_) >= 5:
                    pack_ids.setdefault(w_, g(r, 0))

    def pack_usd(pid):
        p = packs.get(pid)
        if not p:
            return None
        note = g(p, 6)
        try:
            if note and note.replace(".", "").isdigit():
                return float(note)
        except ValueError:
            pass
        tier = g(p, 7)
        return ppr.get(tier)

    ihdr_use = ihdr.index("使用效果类型") if "使用效果类型" in ihdr else None
    iuse = {r[0]: g(r, ihdr_use) for r in dat(T("Item__Item.tsv"))} if ihdr_use is not None else {}

    def pack_gem_value(pid):
        """→ (钻石价值, 明细, 未估值, 外显件)。外显与纯兑换币都不计入钻石价值。"""
        p = packs.get(pid)
        if not p:
            return 0.0, [], [], []
        gid = g(p, 13) or pid
        total, detail, unknown, cos = 0.0, [], [], []
        for r in rw.get(gid, []):
            iid, num = g(r, 3), g(r, 5)
            try:
                n = float(num or 0)
            except ValueError:
                n = 0
            label = f"{iname.get(iid, iid)}({iid})×{num}"
            if iuse.get(iid) in COSMETIC_USE:
                cos.append(label)
                continue
            gv = gem.get(iid)
            if gv is None and iid in EXTRA_GEM:
                gv = EXTRA_GEM[iid][0]
            if gv is None:
                unknown.append(label)
            elif gv == 0:
                cos.append(label + "・纯兑换币不折钻")
            else:
                total += gv * n
                detail.append(f"{label}={int(gv*n)}钻")
        return total, detail, unknown, cos

    # ── 表1：节奏 ────────────────────────────────────
    t1 = [["周次", "开放时机", "模块", "性质", "投放位行数"]]
    cnt = defaultdict(int)
    for r in drops:
        cnt[g(r, 0)] += 1
    order = {"W1": 1, "W2": 2, "W3": 3, "W4": 4}
    for mod, (wk, day, kind) in sorted(SCHEDULE.items(), key=lambda kv: (order.get(kv[1][0], 9), kv[1][1])):
        t1.append([wk, day, mod, kind, cnt.get(mod, 0)])

    # ── 表2：价位带 ──────────────────────────────────
    band_rows = [["价位(USD)", "SKU数", "涉及模块（去重）", "Pack ID 列表"]]
    by_price = defaultdict(list)
    for pid, mod in pack_ids.items():
        u = pack_usd(pid)
        if u:
            by_price[u].append((pid, mod))
    for u in sorted(by_price):
        v = by_price[u]
        mods = list(OrderedDict.fromkeys(m for _, m in v))
        band_rows.append([f"${u:.2f}", len(v), " / ".join(mods[:6]) + (" …" if len(mods) > 6 else ""),
                          ",".join(p for p, _ in v)])

    # ── 表3：逐礼包 ROI（钻石口径）───────────────────
    roi_rows = [["模块", "Pack", "备注", "售价USD", "售价钻石(USD×500)", "可折钻内容物价值", "ROI(钻石口径)",
                 "vs正常带17-19x", "同价位横比", "可折钻明细", "外显/兑换币（不折钻）", "未估值道具(按0计)"]]
    unknown_all = defaultdict(set)
    calc = []
    for pid, mod in pack_ids.items():
        u = pack_usd(pid)
        if not u:
            continue
        val, detail, unk, cos = pack_gem_value(pid)
        cost = u * USD2GEM
        roi = val / cost if cost else 0
        calc.append((u, roi, pid, mod, cost, val, detail, unk, cos))
    band_med = defaultdict(list)
    for u, roi, *_ in calc:
        band_med[u].append(roi)
    for u, roi, pid, mod, cost, val, detail, unk, cos in sorted(calc, key=lambda x: (-x[0], -x[1])):
        judge = "偏低" if roi < ROI_BAND[0] else ("正常带" if roi <= ROI_BAND[1] else "偏高")
        if unk:
            judge += "・含未估值(实际更高)"
            for x in unk:
                unknown_all[mod].add(x)
        peers = sorted(band_med[u], reverse=True)
        rank = peers.index(roi) + 1 if roi in peers else 0
        roi_rows.append([mod, pid, g(packs[pid], 2), f"{u:.2f}", int(cost), int(val), f"{roi:.2f}x", judge,
                         f"${u:.2f}档共{len(peers)}个SKU・本包第{rank}高（该档中位 {sorted(peers)[len(peers)//2]:.2f}x）",
                         " ／ ".join(detail[:8]) + (" …" if len(detail) > 8 else ""),
                         " ／ ".join(cos) if cos else "",
                         " ／ ".join(unk) if unk else ""])

    # ── 表4：未估值道具汇总 ─────────────────────────
    unk_rows = [["模块", "未估值道具（钻石价值表查不到，ROI 里按 0 计 → 实际 ROI 只会更高）"]]
    for mod, s in unknown_all.items():
        unk_rows.append([mod, " ／ ".join(sorted(s))])

    outs = {"数值文档_01节奏.tsv": t1, "数值文档_02价位带.tsv": band_rows,
            "数值文档_03礼包ROI钻石口径.tsv": roi_rows, "数值文档_04未估值道具.tsv": unk_rows}
    for fn, rows in outs.items():
        p = os.path.join(a.outdir, fn)
        with open(p, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(rows)
        print(f"[OK] {fn}: {len(rows)-1} 行")
    print("识别到周年礼包:", len(pack_ids), "| 有售价的:", sum(1 for p in pack_ids if pack_usd(p)))

if __name__ == "__main__":
    main()
