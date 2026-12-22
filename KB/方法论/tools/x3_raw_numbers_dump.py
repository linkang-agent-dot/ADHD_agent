# -*- coding: utf-8 -*-
"""X3 节日「配置原始数值」快照生成器 —— 只 dump 配置表里的原样值，零加工。

用途：把一个节日所有抽奖/累充/商店/BP/榜奖/礼包的**底层配置值**抽成 HTML 片段，
当作数值基线快照（回归、对账、交接时用）。

★铁律（改这个脚本的人务必守住）：
  - 只输出配置表里**原样**的数字与字符串；
  - **禁止**算概率百分比、期望值、ROI、等效实付、每美元、折算钻石；
  - 权重列原样给，只允许给「权重合计」（纯加总，标注清楚），供读者自己算；
  - 道具名允许用 Item 表反查补充可读性（不改任何数值）。

用法：
  python x3_raw_numbers_dump.py --out fragment.html    # 默认 --repo C:/x3-project
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
"""
import argparse, csv, html, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ── 周年庆 ID 清单（换节日改这里即可复用）────────────────────────────
MARBLE_CONTENT = "8501"
CRAFTING = ["1518", "1519"]
GACHA = ["8203", "8204"]
WISHING = "5015"
RECHARGE = [("601", "周年累充 W1-W2 (AO 100601)"), ("602", "寻宝累充 W3-W4 (AO 100602)"),
            ("603", "罗盘累充 D4起10天 (AO 100604)"), ("3902", "每日充值任务 (AO 103902)")]
BP_SCORE = [("2257", "巡游通行证BP 期1 (AO 102257)"), ("2258", "巡游通行证BP 期2 (AO 102258)"),
            ("2259", "福箱通行证BP W1-W2 (AO 102259)")]
BPFUND = [("820002", "星光集结 W2 (AO 108202)"), ("820003", "星光集结 W4 (AO 108203)")]
RANKS = [("2008", "弹珠 跨服榜"), ("2009", "弹珠 本服榜"), ("2010", "福箱池1 全服榜"),
         ("2011", "福箱池1 本服榜"), ("2012", "福箱池2 全服榜"), ("2013", "福箱池2 本服榜")]
SHOPS = [("1661", "弹珠 普通商店（弹珠币 1215）"), ("1662", "弹珠 高级商店（高级券 1218）")]
PACK_SETS = [
    ("福箱连锁 ChainPack 711", [str(i) for i in range(211109, 211120)]),
    ("福箱钥匙直购锚点", [str(i) for i in range(130063, 130068)]),
    ("弹珠礼包 Chain 855", [str(i) for i in range(231601, 231612)]),
    ("大富翁成就礼包 凌霜期", [str(i) for i in range(2801030, 2801041)]),
    ("大富翁存钱罐", ["280002", "280004", "280005"]),
    ("巡游/福箱 BP 付费包", ["130057", "130058", "130059", "130060", "130061", "130062"]),
    ("装饰阶梯 周年垂钓", ["211145", "211146", "211147"]),
]

def load(repo, rel):
    p = os.path.join(repo, "tsv", rel)
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="\t", quotechar='"'))

def data_rows(rows):
    return [r for r in rows if r and r[0].strip().isdigit()]

def g(r, i):
    return r[i].strip() if len(r) > i else ""

class Repo:
    def __init__(self, path):
        self.path = path
        self._c = {}
        ihdr = self.t("Item__Item.tsv")[4]
        ni = ihdr.index("TXT_名字") if "TXT_名字" in ihdr else 3
        ue = ihdr.index("使用效果类型") if "使用效果类型" in ihdr else None
        up = ihdr.index("使用效果参数") if "使用效果参数" in ihdr else None
        self.item_name, self.item_use, self.item_param = {}, {}, {}
        for r in data_rows(self.t("Item__Item.tsv")):
            self.item_name[r[0]] = g(r, ni)
            if ue is not None:
                self.item_use[r[0]] = g(r, ue)
            if up is not None:
                self.item_param[r[0]] = g(r, up)
        self.rw = {}
        for r in data_rows(self.t("Reward__Reward.tsv")):
            self.rw.setdefault(g(r, 1), []).append(r)

    def t(self, rel):
        if rel not in self._c:
            self._c[rel] = load(self.path, rel)
        return self._c[rel]

    def nm(self, iid):
        iid = str(iid).strip()
        return self.item_name.get(iid, "")

    def reward_text(self, gid):
        """奖励组 → '道具名(ID)×数量' 串。数量取配置的最小数量列(col5)，原样。"""
        out = []
        for r in self.rw.get(str(gid), []):
            iid, num = g(r, 3), g(r, 5)
            mx = g(r, 6)
            qty = num if (not mx or mx == num) else f"{num}~{mx}"
            out.append(f"{self.nm(iid) or iid}({iid})×{qty}")
        return " ／ ".join(out) if out else "—"

H = []
def w(s=""):
    H.append(s)

def esc(s):
    return html.escape(str(s))

def table(headers, rows, note=""):
    w('<div style="overflow-x:auto"><table>')
    w("<tr>" + "".join(f"<th>{esc(h)}</th>" for h in headers) + "</tr>")
    for r in rows:
        w("<tr>" + "".join(f"<td>{c if isinstance(c, str) and c.startswith('<') else esc(c)}</td>" for c in r) + "</tr>")
    w("</table></div>")
    if note:
        w(f'<div class="note">{note}</div>')

def sec(n, title, desc=""):
    w(f'<div class="shead"><div class="n2">{n}</div><div><h3>{esc(title)}</h3>'
      + (f"<p>{esc(desc)}</p>" if desc else "") + "</div></div>")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    R = Repo(RR.gdconfig_dir(a.repo))   # 拒老仓

    w('<div class="note2"><b>本页只放配置表原样值</b>：所有数字直接取自 <code>tsv/</code>，'
      '<b>未做任何概率换算、期望值、ROI、美元折算</b>。权重列给原值，表尾「权重合计」只是各行权重的直接加总（供自行计算，不代表概率口径）。'
      '道具名由 <code>Item</code> 表反查补充，数值一字未动。生成脚本 <code>KB\\方法论\\tools\\x3_raw_numbers_dump.py</code>（可复跑）。</div>')

    # ── 一、弹珠 ─────────────────────────────────────────
    sec("01", "抽奖 · 弹珠「庆典弹弹乐」ActvMarble " + MARBLE_CONTENT, "主表参数原样；弹珠的落点靠发射角+物理模拟，奖励组本身无权重列。")
    mrows = data_rows(R.t("ActvMarble__ActvMarble.tsv"))
    hdr = R.t("ActvMarble__ActvMarble.tsv")[4]
    marble = next((r for r in mrows if r[0] == MARBLE_CONTENT), None)
    if marble:
        pairs = [(g(hdr, i), g(marble, i)) for i in range(len(hdr))
                 if g(hdr, i) and g(marble, i) and not g(hdr, i).startswith("DK_")]
        table(["字段", "配置值"], pairs)
        groups = [(g(hdr, 7), g(marble, 7)), (g(hdr, 9), g(marble, 9)), (g(hdr, 14), g(marble, 14)),
                  (g(hdr, 18), g(marble, 18)), (g(hdr, 28), g(marble, 28))]
        mr = {}
        for r in data_rows(R.t("ActvMarble__ActvMarbleReward.tsv")):
            mr.setdefault(g(r, 1), []).append(r)
        rows = []
        for label, gid in groups:
            for gg in [x for x in gid.replace("|", ",").split(",") if x.strip()]:
                for r in mr.get(gg.strip(), []):
                    iid = g(r, 3)
                    rows.append([label, gg, g(r, 2), f"{R.nm(iid)}({iid})", g(r, 4), g(r, 5)])
        table(["用途", "奖励组", "序号", "道具", "数量", "界面排序"], rows,
              "以上为弹珠各奖励组的逐行原始配置（道具ID+数量），未做任何概率/期望换算。")
        ang = [r for r in data_rows(R.t("ActvMarble__ActvMarbleAngle.tsv")) if g(r, 1) in
               [x.strip() for x in (g(marble, 6) + "," + g(marble, 17)).replace("|", ",").split(",") if x.strip()]]
        if ang:
            byg = {}
            for r in ang:
                byg.setdefault(g(r, 1), []).append(r)
            rows = [[gid, len(v), " / ".join(sorted({g(x, 2) for x in v}, key=lambda s: int(s) if s.isdigit() else 0)),
                     f"{min(int(g(x,3) or 0) for x in v)} ~ {max(int(g(x,3) or 0) for x in v)}",
                     sum(int(g(x, 4) or 0) for x in v)] for gid, v in byg.items()]
            table(["发射角组", "行数", "发射口下标", "角度范围", "权重合计"], rows,
                  "发射角表是弹珠随机性的真源（每行=一个发射口的一个角度+权重）；此处只汇总行数/角度范围/权重合计，逐行 86+ 条见 tsv。")

    # ── 二、福箱 ─────────────────────────────────────────
    sec("02", "抽奖 · 周年福箱 ActvCrafting " + " / ".join(CRAFTING), "开箱消耗、奖池十格（含权重与保底原值）、阶段奖阈值。")
    crows = data_rows(R.t("ActvCrafting__ActvCrafting.tsv"))
    chdr = R.t("ActvCrafting__ActvCrafting.tsv")[4]
    rows = []
    for cid in CRAFTING:
        r = next((x for x in crows if x[0] == cid), None)
        if r:
            rows.append([cid, f"{R.nm(g(r,1))}({g(r,1)})", g(r, 2), f"{R.nm(g(r,3))}({g(r,3)})", g(r, 4), g(r, 5), g(r, 6), g(r, 13)])
    table(["ActvCrafting", "制作消耗道具", "单次消耗数量", "制作的商品", "奖励池组", "阶段奖励组", "本服排行榜", "进阶皮肤ID"], rows)
    crd = {}
    for r in data_rows(R.t("ActvCrafting__ActvCraftingReward.tsv")):
        crd.setdefault(g(r, 1), []).append(r)
    for cid in CRAFTING:
        c = next((x for x in crows if x[0] == cid), None)
        if not c:
            continue
        gid = g(c, 4)
        rws = crd.get(gid, [])
        rows = [[g(r, 0), f"{R.nm(g(r,2))}({g(r,2)})", g(r, 4), g(r, 5), g(r, 6), g(r, 7), g(r, 8)] for r in rws]
        tot = sum(int(g(r, 6) or 0) for r in rws)
        table([f"奖池{gid} 行ID", "道具", "数量", "价值(配置列)", "权重", "是否超级大奖", "界面排序"], rows,
              f"权重合计 = <b>{tot}</b>（各行权重直接加总，非概率）。「价值」是配置表自带的列，原样照录。")
    ord_ = {}
    for r in data_rows(R.t("ActvCrafting__ActvCraftingOtherReward.tsv")):
        ord_.setdefault(g(r, 1), []).append(r)
    rows = []
    for cid in CRAFTING:
        c = next((x for x in crows if x[0] == cid), None)
        if not c:
            continue
        for r in ord_.get(g(c, 5), []):
            rows.append([g(c, 5), g(r, 3), g(r, 2), R.reward_text(g(r, 2))])
    table(["阶段奖组", "需要开箱次数", "奖励组", "奖励内容（原样）"], rows)

    # ── 三、扭蛋机 ───────────────────────────────────────
    sec("03", "抽奖 · 扭蛋机 ActvCircusGacha " + " / ".join(GACHA), "消耗、单抽/10连数量、免费池与付费池奖励组（含权重原值）。")
    grows = data_rows(R.t("ActvCircusGacha__ActvCircusGacha.tsv"))
    rows = []
    for gid in GACHA:
        r = next((x for x in grows if x[0] == gid), None)
        if r:
            rows.append([gid, f"{R.nm(g(r,1))}({g(r,1)})", f"{R.nm(g(r,2))}({g(r,2)})", g(r, 3), g(r, 4),
                         g(r, 5), g(r, 6), g(r, 7), g(r, 8), g(r, 9), g(r, 10)])
    table(["ContentID", "抽奖消耗道具", "付费池加扣道具", "单抽消耗", "10连消耗", "免费池组", "付费池组", "免费池每日上限", "触发礼包抽数", "礼包ID", "本服排行榜"], rows)
    grd = {}
    for r in data_rows(R.t("ActvCircusGacha__ActvCircusGachaReward.tsv")):
        grd.setdefault(g(r, 1), []).append(r)
    for gid in GACHA:
        c = next((x for x in grows if x[0] == gid), None)
        if not c:
            continue
        for label, col in (("免费池", 5), ("付费池", 6)):
            for grp in [x.strip() for x in g(c, col).replace("|", ",").split(",") if x.strip()]:
                rws = grd.get(grp, [])
                if not rws:
                    continue
                rows = [[g(r, 0), f"{R.nm(g(r,2))}({g(r,2)})", g(r, 4), g(r, 5), g(r, 6)] for r in rws]
                tot = sum(int(g(r, 5) or 0) for r in rws)
                table([f"{gid} {label} 组{grp} 行ID", "道具", "数量", "权重", "界面排序"], rows,
                      f"权重合计 = <b>{tot}</b>（直接加总）。")

    # ── 四、许愿池 ───────────────────────────────────────
    try:
        wrows = data_rows(R.t("ActvWishingPool__ActvWishingPool.tsv"))
        whdr = R.t("ActvWishingPool__ActvWishingPool.tsv")[4]
        wr = next((r for r in wrows if r[0] == WISHING), None)
        if wr:
            sec("04", "抽奖 · 许愿池 ActvWishingPool " + WISHING, "主表参数 + 奖池逐行权重原值。")
            table(["字段", "配置值"], [(g(whdr, i), g(wr, i)) for i in range(len(whdr))
                                   if g(whdr, i) and g(wr, i) and not g(whdr, i).startswith("DK_")])
            prd, phdr = {}, R.t("ActvWishingPool__ActvWishingPoolReward.tsv")[4]
            for r in data_rows(R.t("ActvWishingPool__ActvWishingPoolReward.tsv")):
                prd.setdefault(g(r, 1), []).append(r)
            for grp, rws in prd.items():
                if not any(grp == g(wr, i) for i in range(len(wr))):
                    continue
                rows = [[g(r, 0)] + [g(r, i) for i in range(1, min(len(phdr), 8))] for r in rws]
                table([f"奖池组{grp} 行ID"] + [g(phdr, i) or f"col{i}" for i in range(1, min(len(phdr), 8))], rows)
    except FileNotFoundError:
        pass

    # ── 五、累充 ─────────────────────────────────────────
    sec("05", "累充 · 各套档位阈值与奖励（ActvTask + Reward 原样）", "「任务计数」列＝该档累计充值阈值；奖励内容为 Reward 组逐行原值。")
    trows = data_rows(R.t("ActvTask__ActvTask.tsv"))
    for cid, label in RECHARGE:
        rws = [r for r in trows if g(r, 2) == cid]
        if not rws:
            continue
        rows = [[g(r, 0), g(r, 3), g(r, 4), g(r, 5), g(r, 7), g(r, 8), R.reward_text(g(r, 8))] for r in rws]
        table([f"{label} · Task行ID", "任务事件类型", "任务计数(阈值)", "额外参数1", "计数追踪起始", "奖励组", "奖励内容（原样）"], rows)

    # ── 六、BP ───────────────────────────────────────────
    sec("06", "通行证 BP · 等级/积分需求/三轨奖励组（BattlePassScoreReward 原样）")
    bsr = {}
    for r in data_rows(R.t("ActvBattlePassScore__BattlePassScoreReward.tsv")):
        bsr.setdefault(g(r, 1), []).append(r)
    bs = data_rows(R.t("ActvBattlePassScore__BattlePassScore.tsv"))
    for cid, label in BP_SCORE:
        b = next((r for r in bs if r[0] == cid), None)
        if not b:
            continue
        table([f"{label} 主表", "值"], [("积分获取方式", g(b, 3)), ("购买礼包", g(b, 4)), ("奖励组", g(b, 5)),
                                     ("可购买等级", g(b, 6)), ("积分模式", g(b, 7))])
        rws = bsr.get(g(b, 5), [])
        rows = [[g(r, 2), g(r, 3), g(r, 4), R.reward_text(g(r, 4)), g(r, 5), R.reward_text(g(r, 5)),
                 g(r, 6), R.reward_text(g(r, 6)), g(r, 7)] for r in rws]
        table([f"组{g(b,5)} 等级", "积分需求", "免费组", "免费内容", "高级组", "高级内容", "至尊组", "至尊内容", "升级钻石价"], rows)
    bf = data_rows(R.t("ActvBpFund__ActvBpFund.tsv"))
    rows = []
    for cid, label in BPFUND:
        r = next((x for x in bf if x[0] == cid), None)
        if r:
            rows.append([label, cid, g(r, 1), g(r, 2), g(r, 3), g(r, 4), g(r, 5), g(r, 6)])
    if rows:
        table(["星光集结", "ContentID", "是否开启", "购买礼包", "等级奖励组", "全服集结奖励组", "积分获取方式", "可购买等级"], rows)
        bfr = {}
        for r in data_rows(R.t("ActvBpFundReward__ActvBpFundReward.tsv")):
            bfr.setdefault(g(r, 1), []).append(r)
        bhdr = R.t("ActvBpFundReward__ActvBpFundReward.tsv")[4]
        for cid, label in BPFUND:
            r = next((x for x in bf if x[0] == cid), None)
            if not r:
                continue
            rws = bfr.get(g(r, 3), [])
            if rws:
                rows = [[g(x, i) for i in range(min(len(bhdr), 8))] for x in rws]
                table([g(bhdr, i) or f"col{i}" for i in range(min(len(bhdr), 8))], rows,
                      f"{label} 等级奖励组 {g(r,3)} 逐行原值。")

    # ── 七、榜奖 ─────────────────────────────────────────
    sec("07", "排行榜 · 名次段与奖励组（RankRewardSlotCfg + Reward 原样）")
    slots = data_rows(R.t("Rank__RankRewardSlotCfg.tsv"))
    for rid, label in RANKS:
        rws = [r for r in slots if g(r, 1) == rid]
        if not rws:
            continue
        rows = [[g(r, 0), f"{g(r,2)} ~ {g(r,3)}", g(r, 4), R.reward_text(g(r, 4))] for r in rws]
        table([f"{label}（RankCfg {rid}） 行ID", "名次段", "奖励组", "奖励内容（原样）"], rows)

    # ── 八、商店 ─────────────────────────────────────────
    sec("08", "兑换商店 · 券价/数量/限购（ShopItemCfg 原样）")
    srows = data_rows(R.t("Shop__ShopItemCfg.tsv"))
    for sid, label in SHOPS:
        rws = sorted([r for r in srows if g(r, 1) == sid], key=lambda x: -int(g(x, 4) or 0))
        rows = [[g(r, 0), g(r, 2), g(r, 4), f"{R.nm(g(r,10))}({g(r,10)})", g(r, 13), g(r, 14),
                 f"{R.nm(g(r,15))}({g(r,15)})", g(r, 19), g(r, 20) or "（空=不限）", g(r, 3)] for r in rws]
        table([f"{label} 行ID", "备注", "排序", "道具", "每份数量", "价格", "消耗货币", "单次上限", "限购次数", "IsOn"], rows)

    # ── 九、礼包 ─────────────────────────────────────────
    sec("09", "礼包 · 价格档与内容物（Pack + Reward 原样）",
        "「价格(美元备注列)」是表里给人看的备注；「PackPrice档位」才是程序用的档位 ID。")
    packs = {r[0]: r for r in data_rows(R.t("Pack__Pack.tsv"))}
    for label, ids in PACK_SETS:
        rows = []
        for pid in ids:
            p = packs.get(pid)
            if not p:
                rows.append([pid, "❌不存在", "", "", "", ""])
                continue
            rows.append([pid, g(p, 2), g(p, 6), g(p, 7), g(p, 12), R.reward_text(g(p, 13) or pid)])
        table([f"{label} · Pack", "备注", "价格(美元备注列)", "PackPrice档位", "IsOn", "内容物（原样）"], rows)

    # ── 十、每个活动的核心投放 ────────────────────────────
    # 「核心投放」= 该活动产出里 UseEffect 属外显/收藏类的道具（客观规则，非人工挑选）
    COSMETIC_USE = {"4": "头像框", "9": "行军船皮", "14": "主城皮/航迹", "15": "纪念卡", "18": "头衔", "22": "英雄皮肤"}
    sec("10", "每个活动的核心投放（外显/收藏类，按 Item.使用效果类型 客观筛出）",
        "规则：把该活动全部产出位（奖池/阶段奖/榜奖/商店/礼包/BP轨）里的道具，按 Item 表「使用效果类型」筛 4/9/14/15/18/22 六类；数量与位置均原样。")

    def cos_of(iids):
        out = []
        for iid in iids:
            u = R.item_use.get(str(iid), "")
            if u in COSMETIC_USE:
                out.append((iid, R.nm(iid), COSMETIC_USE[u], R.item_param.get(str(iid), "")))
        return out

    def rw_items(gid):
        return [g(r, 3) for r in R.rw.get(str(gid), [])]

    plan = []  # (活动, 产出位, 道具, 名字, 类别, UseParameter)
    # 福箱：奖池 + 阶段奖 + 双榜
    for cid, aoname in ((("1518"), "福箱池1 (AO 101031)"), (("1519"), "福箱池2 (AO 101032)")):
        c = next((x for x in crows if x[0] == cid), None)
        if not c:
            continue
        for r in crd.get(g(c, 4), []):
            for it in cos_of([g(r, 2)]):
                plan.append((aoname, f"开箱奖池{g(c,4)} 行{g(r,0)}（权重{g(r,6)}）") + it)
        for r in ord_.get(g(c, 5), []):
            for it in cos_of(rw_items(g(r, 2))):
                plan.append((aoname, f"阶段奖 累计{g(r,3)}次") + it)
    for rid, label in RANKS:
        for r in [x for x in slots if g(x, 1) == rid]:
            for it in cos_of(rw_items(g(r, 4))):
                plan.append((label + f" (RankCfg {rid})", f"名次 {g(r,2)}~{g(r,3)}") + it)
    # 商店
    for sid, label in SHOPS:
        for r in [x for x in srows if g(x, 1) == sid]:
            for it in cos_of([g(r, 10)]):
                plan.append((label, f"{g(r,14)} {R.nm(g(r,15))} · 限购{g(r,20) or '不限'}" + ("" if g(r, 3) == "1" else " ⚠️已下架")) + it)
    # 累充
    for cid, label in RECHARGE:
        for r in [x for x in trows if g(x, 2) == cid]:
            for it in cos_of(rw_items(g(r, 8))):
                plan.append((label, f"阈值 {g(r,4)}") + it)
    # BP 三轨
    for cid, label in BP_SCORE:
        b = next((r for r in bs if r[0] == cid), None)
        if not b:
            continue
        for r in bsr.get(g(b, 5), []):
            for col, tname in ((4, "免费轨"), (5, "高级轨"), (6, "至尊轨")):
                for it in cos_of(rw_items(g(r, col))):
                    plan.append((label, f"{tname} Lv{g(r,2)}（需{g(r,3)}分）") + it)
    # 礼包
    for label, ids in PACK_SETS:
        for pid in ids:
            p = packs.get(pid)
            if not p:
                continue
            for it in cos_of(rw_items(g(p, 13) or pid)):
                plan.append((label, f"Pack {pid}（{g(p,6) or '档位'+g(p,7)}）") + it)
    # 弹珠奖励组
    if marble:
        for label, col in (("普通关槽位", 7), ("幸运环", 9), ("洞口解锁", 14), ("福利关槽位", 18), ("任务档位", 28)):
            for grp in [x.strip() for x in g(marble, col).replace("|", ",").split(",") if x.strip()]:
                for r in mr.get(grp, []):
                    for it in cos_of([g(r, 3)]):
                        plan.append(("弹珠 (AO 101030)", f"{label} 组{grp}") + it)

    seen, rows = set(), []
    for a_, pos, iid, nm, kind, param in plan:
        k = (a_, pos, iid)
        if k in seen:
            continue
        seen.add(k)
        rows.append([a_, pos, f"{nm}({iid})", kind, param])
    table(["活动", "产出位置（原样）", "投放道具", "外显类别", "UseParameter"], rows,
          f"共 {len(rows)} 条外显投放。⚠️此表只筛「外显/收藏类」，货币与养成材料不在内（那些见前面各节的完整奖池/奖励表）。")

    frag = "\n".join(H)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(frag)
    print(f"[OK] 写出 {len(frag)} 字节 -> {a.out}")

if __name__ == "__main__":
    main()
