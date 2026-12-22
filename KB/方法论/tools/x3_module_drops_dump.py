# -*- coding: utf-8 -*-
"""X3 节日「按模块的原始投放表」抽取器 —— 一个活动一张表，全部原样值。

与同目录 x3_raw_numbers_dump.py 的区别：
  - raw_numbers 按「表类型」组织（所有抽奖一节、所有累充一节）；
  - 本脚本按「活动模块」组织（福箱池1 一张表、弹珠一张表…），策划视角。

★铁律：只输出配置原样值。禁算概率%/期望/ROI/美元折算。
  权重、阈值、数量、限购一律照抄；道具名用 Item.TXT_名字 反查补可读性。

出口：
  --html <file>   每模块一张表的 HTML 片段
  --tsv  <file>   扁平 TSV（模块/投放位/道具ID/道具名/数量/权重或条件/原始坐标），供写 GSheet
用法：
  python x3_module_drops_dump.py --html f.html --tsv f.tsv    # 默认 --repo C:/x3-project
  （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
"""
import argparse, csv, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 模块清单：(AO, 名称, ActvType, ContentID)  —— 换节日改这里
MODULES = [
    ("101031", "周年福箱·池1(凌霜) W1-W2", 15, "1518"),
    ("101032", "周年福箱·池2(柳柳) W3-W4", 15, "1519"),
    ("101030", "弹珠·庆典弹弹乐 W2", 86, "8501"),
    ("101033", "扭蛋机 W2", 83, "8203"),
    ("101035", "扭蛋机 W4", 83, "8204"),
    ("103103", "挖孔·周年寻宝 W4", 81, "81002"),
    ("105015", "许愿池 W3(跨服)", 50, "5015"),
    ("102806", "大富翁·凌霜期 W1", 28, "2806"),
    ("102805", "大富翁·赛米拉期 W2", 28, "2805"),
    ("102807", "大富翁·柳柳期 W3", 28, "2807"),
    ("102809", "大富翁·海盗期 W4", 28, "2809"),
    ("101348", "巡游集市 W1", 13, "1348"),
    ("101349", "巡游集市 W2", 13, "1349"),
    ("101350", "巡游集市 W3", 13, "1350"),
    ("101351", "巡游集市 W4", 13, "1351"),
    ("101346", "珍宝集市·期1", 13, "1346"),
    ("101347", "珍宝集市·期2", 13, "1347"),
    ("100601", "周年累充·套1 W1-W2", 5, "601"),
    ("100602", "寻宝累充·套2 W3-W4", 5, "602"),
    ("100604", "罗盘累充(绑大富翁)", 5, "603"),
    ("103902", "每日充值任务 W3-W4", 5, "3902"),
    ("102257", "巡游通行证BP·期1", 22, "2257"),
    ("102258", "巡游通行证BP·期2", 22, "2258"),
    ("102259", "福箱通行证BP W1-W2", 22, "2259"),
    ("108202", "星光集结BP W2(跨服)", 82, "820002"),
    ("108203", "星光集结BP W4(跨服)", 82, "820003"),
    ("101408", "周年签到·期1", 14, "1408"),
    ("101409", "周年签到·期2", 14, "1409"),
    ("102995", "每日礼包 W1", 29, "3004"),
    ("102996", "每日礼包 W3", 29, "3005"),
    ("101037", "限时抢购·W1场", 84, "8205"),
    ("101038", "限时抢购·W3场", 84, "8206"),
    ("101833", "巡游拼图·期1", 18, "1833"),
    ("101834", "巡游拼图·期2", 18, "1834"),
    ("109102", "节日周卡 W2", 63, "61002"),
    ("105607", "拜访·庆典之约 W4", 65, "5608"),
    ("106105", "装饰阶梯·周年垂钓 W3", 63, "714"),
    ("103104", "门票阶梯礼包 W4", 63, "709"),
    ("10071706", "周年酒馆(跨服)", 7, "722"),
    ("101034", "扭蛋庆功积分 W2", 7, "723"),
    ("101036", "扭蛋庆功积分 W4", 7, "724"),
]

def rd(repo, rel):
    p = os.path.join(repo, "tsv", rel)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.reader(f, delimiter="\t", quotechar='"'))

def g(r, i):
    return r[i].strip() if len(r) > i else ""

def dat(rows):
    return [r for r in rows if r and r[0].strip().isdigit()]

class Cfg:
    def __init__(self, repo):
        self.repo = repo
        self._c = {}
        ih = self.t("Item__Item.tsv")[4]
        ni = ih.index("TXT_名字") if "TXT_名字" in ih else 3
        self.nm = {r[0]: g(r, ni) for r in dat(self.t("Item__Item.tsv"))}
        self.rw = {}
        for r in dat(self.t("Reward__Reward.tsv")):
            self.rw.setdefault(g(r, 1), []).append(r)
        self.packs = {r[0]: r for r in dat(self.t("Pack__Pack.tsv"))}

    def t(self, rel):
        if rel not in self._c:
            self._c[rel] = rd(self.repo, rel)
        return self._c[rel]

    def name(self, iid):
        return self.nm.get(str(iid).strip(), "")

    def reward_rows(self, gid):
        """展开奖励组 → [(道具ID, 名字, 数量)]"""
        out = []
        for r in self.rw.get(str(gid).strip(), []):
            num, mx = g(r, 5), g(r, 6)
            qty = num if (not mx or mx == num) else f"{num}~{mx}"
            out.append((g(r, 3), self.name(g(r, 3)), qty))
        return out

    def pack_price(self, pid):
        p = self.packs.get(str(pid))
        if not p:
            return "（Pack不存在）"
        return g(p, 6) or ("档位" + g(p, 7))

    def pack_content(self, pid):
        p = self.packs.get(str(pid))
        return self.reward_rows(g(p, 13) or pid) if p else []

ROWS = []  # (模块, 投放位, 道具ID, 道具名, 数量, 权重/条件, 原始坐标)

def add(mod, slot, iid, qty, cond="", coord=""):
    ROWS.append([mod, slot, str(iid), C.name(iid), str(qty), str(cond), coord])

def add_group(mod, slot, gid, cond="", coord=""):
    for iid, nm, qty in C.reward_rows(gid):
        add(mod, slot, iid, qty, cond, coord or f"Reward组{gid}")

def expand(ao, mod, atype, cid):
    """按 ActvType 展开该活动的全部投放位"""
    # 15 福箱
    if atype == 15:
        cr = next((r for r in dat(C.t("ActvCrafting__ActvCrafting.tsv")) if r[0] == cid), None)
        if not cr:
            return
        add(mod, "开箱消耗（每次）", g(cr, 1), g(cr, 2), "消耗", f"ActvCrafting{cid}.单次消耗")
        pool = g(cr, 4)
        for r in dat(C.t("ActvCrafting__ActvCraftingReward.tsv")):
            if g(r, 1) == pool:
                add(mod, "开箱奖池", g(r, 2), g(r, 4), f"权重{g(r,6)}" + ("・超级大奖" if g(r, 7) == "1" else ""),
                    f"CraftingReward{pool} 行{g(r,0)}")
        for r in dat(C.t("ActvCrafting__ActvCraftingOtherReward.tsv")):
            if g(r, 1) == g(cr, 5):
                add_group(mod, f"阶段奖（累计开箱{g(r,3)}次）", g(r, 2), f"需{g(r,3)}次", f"OtherReward{g(cr,5)} 行{g(r,0)}")
    # 86 弹珠
    elif atype == 86:
        m = next((r for r in dat(C.t("ActvMarble__ActvMarble.tsv")) if r[0] == cid), None)
        if not m:
            return
        add(mod, "普通关消耗（每颗）", g(m, 1), 1, "消耗", f"ActvMarble{cid}")
        add(mod, "福利关消耗", g(m, 15), 1, "消耗", f"ActvMarble{cid}")
        mr = {}
        for r in dat(C.t("ActvMarble__ActvMarbleReward.tsv")):
            mr.setdefault(g(r, 1), []).append(r)
        for label, col in (("普通关槽位掉落", 7), ("幸运环奖励", 9), ("洞口解锁奖励", 14), ("福利关槽位掉落", 18), ("任务档位奖励", 28)):
            for grp in [x.strip() for x in g(m, col).replace("|", ",").split(",") if x.strip()]:
                for r in mr.get(grp, []):
                    add(mod, label, g(r, 3), g(r, 4), f"序号{g(r,2)}", f"MarbleReward组{grp} 行{g(r,0)}")
        if g(m, 27):
            add(mod, "任务档位阈值", "—", "—", "阈值 " + g(m, 27), f"ActvMarble{cid}.任务档位阈值")
    # 83 扭蛋
    elif atype == 83:
        gc = next((r for r in dat(C.t("ActvCircusGacha__ActvCircusGacha.tsv")) if r[0] == cid), None)
        if not gc:
            return
        add(mod, "抽奖消耗（单抽）", g(gc, 1), g(gc, 3), "消耗", f"Gacha{cid}")
        add(mod, "抽奖消耗（10连）", g(gc, 1), g(gc, 4), "消耗", f"Gacha{cid}")
        for label, col in (("免费池", 5), ("付费池", 6)):
            for grp in [x.strip() for x in g(gc, col).replace("|", ",").split(",") if x.strip()]:
                for r in dat(C.t("ActvCircusGacha__ActvCircusGachaReward.tsv")):
                    if g(r, 1) == grp:
                        add(mod, label, g(r, 2), g(r, 4), f"权重{g(r,5)}", f"GachaReward组{grp} 行{g(r,0)}")
    # 81 挖孔寻宝
    elif atype == 81:
        pc = next((r for r in dat(C.t("ActvPioneerCity__ActvPioneerCity.tsv")) if r[0] == cid), None)
        if not pc:
            return
        add(mod, "外圈消耗（单抽）", g(pc, 1), g(pc, 2), "消耗", f"PioneerCity{cid}")
        add(mod, "内圈消耗（单抽）", g(pc, 5), g(pc, 6), "消耗", f"PioneerCity{cid}")
        add(mod, "大奖", g(pc, 8), g(pc, 9), f"内圈可完成{g(pc,10)}次・直中万分比{g(pc,14)}", f"PioneerCity{cid}")
        for label, col in (("外圈奖励组", 3), ("内圈奖励组", 7), ("内圈循环奖励组", 16)):
            for grp in [x.strip() for x in g(pc, col).replace("|", ",").split(",") if x.strip()]:
                add_group(mod, label, grp, f"软保底{g(pc,12)}/硬保底{g(pc,13)}", f"{label}{grp}")
    # 50 许愿池
    elif atype == 50:
        wp = next((r for r in dat(C.t("ActvWishingPool__ActvWishingPool.tsv")) if r[0] == cid), None)
        wh = C.t("ActvWishingPool__ActvWishingPool.tsv")[4] if C.t("ActvWishingPool__ActvWishingPool.tsv") else []
        if not wp:
            return
        pr = C.t("ActvWishingPool__ActvWishingPoolReward.tsv")
        prh = pr[4] if pr else []
        wi = prh.index("道具ID") if "道具ID" in prh else 2
        wn = prh.index("道具数量") if "道具数量" in prh else 3
        ww = prh.index("权重") if "权重" in prh else None
        for r in dat(pr):
            if g(r, 1) in [g(wp, i) for i in range(len(wp))]:
                add(mod, "许愿奖池", g(r, wi), g(r, wn), (f"权重{g(r,ww)}" if ww else ""), f"WishingPoolReward组{g(r,1)} 行{g(r,0)}")
        for r in dat(C.t("ActvWishingPool__ActvWishingPoolStageReward.tsv")):
            if g(r, 1) in [g(wp, i) for i in range(len(wp))]:
                add_group(mod, "许愿阶段奖", g(r, 2) or g(r, 3), "", f"StageReward组{g(r,1)} 行{g(r,0)}")
    # 28 大富翁
    elif atype == 28:
        v = next((r for r in dat(C.t("ActvVoyage__ActvVoyage.tsv")) if r[0] == cid), None)
        if not v:
            return
        for label, col in (("普通抽卡道具", 3), ("精准抽卡道具", 4), ("神秘宝藏道具", 5), ("珍珠贝道具", 11)):
            if g(v, col):
                add(mod, label + "（消耗/货币）", g(v, col), "—", "消耗", f"ActvVoyage{cid}")
        for r in dat(C.t("ActvVoyage__ActvVoyageOtherReward.tsv")):
            if g(r, 2) == g(v, 6):
                add_group(mod, f"掷骰累计奖（累计{g(r,4)}）", g(r, 3), f"需{g(r,4)}", f"VoyageOtherReward{g(v,6)} 行{g(r,0)}")
        for label, col in (("存钱罐礼包1", 10), ("存钱罐礼包2", 13), ("存钱罐礼包3", 14)):
            pid = g(v, col)
            if pid:
                for iid, nm, qty in C.pack_content(pid):
                    add(mod, f"{label}（{C.pack_price(pid)}）", iid, qty, "付费", f"Pack{pid}")
        if g(v, 17):
            add(mod, "纪念卡预览ID", g(v, 17), "—", "展示", f"ActvVoyage{cid}.纪念卡预览")
    # 13 兑换集市
    elif atype == 13:
        for r in dat(C.t("ActvExchange__ActvExchange.tsv")):
            if g(r, 1) == cid:
                add(mod, f"兑换（限购{g(r,8)}）", g(r, 3), g(r, 5),
                    f"耗 {C.name(g(r,6))}({g(r,6)})×{g(r,7)}", f"ActvExchange{cid} 行{g(r,0)}")
    # 5 累充/每日充值
    elif atype == 5:
        for r in dat(C.t("ActvTask__ActvTask.tsv")):
            if g(r, 2) == cid:
                add_group(mod, f"档位（阈值{g(r,4)}）", g(r, 8), f"任务类型{g(r,3)}・阈值{g(r,4)}", f"ActvTask行{g(r,0)}")
        for r in dat(C.t("ActvKvkTask__ActvKvkTask.tsv")):
            if g(r, 1) == cid:
                add_group(mod, f"每日档位（计数{g(r,4)}）", g(r, 8), f"任务类型{g(r,3)}・参数1={g(r,5)}", f"ActvKvkTask行{g(r,0)}")
    # 22 BP
    elif atype == 22:
        b = next((r for r in dat(C.t("ActvBattlePassScore__BattlePassScore.tsv")) if r[0] == cid), None)
        if not b:
            return
        for pid in [x.strip() for x in g(b, 4).replace("|", ",").split(",") if x.strip()]:
            for iid, nm, qty in C.pack_content(pid):
                add(mod, f"付费包（{C.pack_price(pid)}）", iid, qty, "付费", f"Pack{pid}")
        for r in dat(C.t("ActvBattlePassScore__BattlePassScoreReward.tsv")):
            if g(r, 1) == g(b, 5):
                for col, tn in ((4, "免费轨"), (5, "高级轨"), (6, "至尊轨")):
                    add_group(mod, f"{tn} Lv{g(r,2)}", g(r, col), f"需{g(r,3)}分", f"BPSReward{g(b,5)} 行{g(r,0)}")
    # 82 星光集结
    elif atype == 82:
        b = next((r for r in dat(C.t("ActvBpFund__ActvBpFund.tsv")) if r[0] == cid), None)
        if not b:
            return
        for pid in [x.strip() for x in g(b, 2).replace("|", ",").split(",") if x.strip()]:
            for iid, nm, qty in C.pack_content(pid):
                add(mod, f"购买礼包（{C.pack_price(pid)}）", iid, qty, "付费", f"Pack{pid}")
        bh = C.t("ActvBpFundReward__ActvBpFundReward.tsv")
        hh = bh[4] if bh else []
        for r in dat(bh):
            if g(r, 1) == g(b, 3):
                for i, cn in enumerate(hh):
                    if "奖励" in cn and g(r, i):
                        add_group(mod, f"{cn} Lv{g(r,2)}", g(r, i), "", f"BpFundReward{g(b,3)} 行{g(r,0)}")
        for r in dat(C.t("ActvBpFundServerReward__ActvBpFundServerReward.tsv")):
            if g(r, 1) == g(b, 4):
                for i in range(2, min(len(r), 6)):
                    if g(r, i) and g(r, i) in C.rw:
                        add_group(mod, "全服集结奖", g(r, i), "", f"BpFundServerReward{g(b,4)} 行{g(r,0)}")
    # 14 签到
    elif atype == 14:
        for r in dat(C.t("ActvLogin__ActvLogin.tsv")):
            if g(r, 1) == cid:
                add_group(mod, f"第{g(r,2)}天", g(r, 7), f"补签钻石{g(r,8)}", f"ActvLogin行{g(r,0)}")
    # 29 每日礼包
    elif atype == 29:
        a = next((r for r in dat(C.t("ActvPack__ActvPack.tsv")) if r[0] == cid), None)
        if not a:
            return
        for pid in [x.strip() for x in g(a, 2).replace("|", ",").split(",") if x.strip()]:
            for iid, nm, qty in C.pack_content(pid):
                add(mod, f"礼包 {pid}（{C.pack_price(pid)}）", iid, qty, "付费/免费档", f"Pack{pid}")
        for col in (3, 4, 5):
            if g(a, col):
                add_group(mod, "最终奖励", g(a, col), "", f"ActvPack{cid}")
    # 84 限时抢购
    elif atype == 84:
        fs = next((r for r in dat(C.t("ActvFlashSale__ActvFlashSale.tsv")) if r[0] == cid), None)
        if not fs:
            return
        for r in dat(C.t("ActvFlashSale__ActvFlashSalePack.tsv")):
            if g(r, 1) == g(fs, 10):
                pid = g(r, 2)
                for iid, nm, qty in C.pack_content(pid):
                    add(mod, f"货架 {pid}（价格类型{g(r,3)}・{g(r,4)}・全服限量{g(r,5)}）", iid, qty,
                        f"价{g(r,4)}", f"FlashSalePack行{g(r,0)}")
        for label, col in (("分享奖励", 4), ("助力奖励", 6), ("抽奖池", 7)):
            for grp in [x.strip() for x in g(fs, col).replace("|", ",").split(",") if x.strip()]:
                add_group(mod, label, grp, f"助力档位{g(fs,5)}" if col == 6 else "", f"ActvFlashSale{cid}")
    # 18 拼图：阶段奖励组 → ActvPuzzleReward（col3=BD_组, col4=奖励id→Reward组）；任务组 → ActvPuzzleTask
    elif atype == 18:
        p = next((r for r in dat(C.t("ActvPuzzle__ActvPuzzle.tsv")) if r[0] == cid), None)
        if not p:
            return
        stage, taskg = g(p, 1), g(p, 2)
        for r in dat(C.t("ActvPuzzle__ActvPuzzleReward.tsv")):
            if g(r, 3) == stage:
                add_group(mod, f"拼图阶段奖（排布{g(r,1)} 序号{g(r,2)}）", g(r, 4), "", f"ActvPuzzleReward组{stage} 行{g(r,0)}")
        for r in dat(C.t("ActvPuzzle__ActvPuzzleTask.tsv")):
            if g(r, 2) == taskg:
                add_group(mod, f"拼图任务（{g(r,1) or '任务'}・计数{g(r,4)}）", g(r, 8),
                          f"类型{g(r,3)}・格({g(r,10)},{g(r,11)})・跳过消耗{g(r,12)}", f"ActvPuzzleTask组{taskg} 行{g(r,0)}")
    # 63 阶梯礼包 / 周卡
    elif atype == 63:
        cp = next((r for r in dat(C.t("Pack__ChainPack.tsv")) if r[0] == cid), None)
        if cp:
            for pid in [x.strip() for x in g(cp, 4).replace("|", ",").split(",") if x.strip()]:
                for iid, nm, qty in C.pack_content(pid):
                    add(mod, f"链档 {pid}（{C.pack_price(pid)}）", iid, qty, "阶梯", f"ChainPack{cid}")
            return
        wc = next((r for r in dat(C.t("ActvWeeklyCard__ActvWeeklyCard.tsv")) if r[0] == cid), None)
        if wc:
            add(mod, "周卡参数", "—", "—", f"领取天数{g(wc,2)}・每日自选{g(wc,3)}・奖池候选{g(wc,4)}", f"ActvWeeklyCard{cid}")
            for r in dat(C.t("ActvWeeklyCard__ActvWeeklyCardTier.tsv")):
                if g(r, 1) == cid or g(r, 0).startswith(cid):
                    for i in range(2, min(len(r), 8)):
                        if g(r, i) in C.packs:
                            for iid, nm, qty in C.pack_content(g(r, i)):
                                add(mod, f"档位礼包 {g(r,i)}（{C.pack_price(g(r,i))}）", iid, qty, "付费", f"WeeklyCardTier行{g(r,0)}")
                        elif g(r, i) in C.rw:
                            add_group(mod, f"档位奖励 行{g(r,0)}", g(r, i), "", f"WeeklyCardTier行{g(r,0)}")
    # 65 拜访
    elif atype == 65:
        vp = next((r for r in dat(C.t("ActvVisitPack__ActvVisitPack.tsv")) if r[0] == cid), None)
        if not vp:
            return
        for pid in [x.strip() for x in g(vp, 2).replace("|", ",").split(",") if x.strip()]:
            for iid, nm, qty in C.pack_content(pid):
                add(mod, f"门头礼包 {pid}（{C.pack_price(pid)}）", iid, qty, "付费", f"Pack{pid}")
        for grp in [x.strip() for x in g(vp, 3).replace("|", ",").split(",") if x.strip()]:
            add_group(mod, "阶段奖励", grp, "", f"ActvVisitPack{cid}")
        if g(vp, 4):
            add(mod, "邀请函道具", g(vp, 4), g(vp, 5), "每日数量", f"ActvVisitPack{cid}")
        for grp in [x.strip() for x in g(vp, 6).replace("|", ",").split(",") if x.strip()]:
            add_group(mod, "邀请函奖励", grp, "", f"ActvVisitPack{cid}")
    # 7 积分赛（酒馆/庆功）
    elif atype == 7:
        for r in dat(C.t("ActvScore__ActvScoreMulti.tsv")):
            if g(r, 2) == cid:
                for grp in [x.strip() for x in g(r, 6).replace("|", ",").split(",") if x.strip()]:
                    for sg in dat(C.t("ActvScore__ActvScoreGroup.tsv")):
                        if g(sg, 1) == grp:
                            for i in range(2, min(len(sg), 8)):
                                if g(sg, i) in C.rw:
                                    add_group(mod, f"{g(r,3) or '阶段'}{g(r,4)} 积分组{grp}", g(sg, i), "", f"ScoreGroup行{g(sg,0)}")
                if g(r, 8):
                    add(mod, "阶段排行榜ID", "—", "—", "榜 " + g(r, 8), f"ScoreMulti行{g(r,0)}")

def main():
    global C
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO, help="x3-project 仓根/worktree（默认 %(default)s）")
    ap.add_argument("--html")
    ap.add_argument("--tsv")
    a = ap.parse_args()
    C = Cfg(RR.gdconfig_dir(a.repo))   # 拒老仓；下游按 <gdconfig>/tsv/ 读

    ao_tbl = {r[0]: r for r in dat(C.t("ActvOnline__ActvOnline.tsv"))}
    # 榜奖挂到对应模块
    rank_owner = {"2008": "101030", "2009": "101030", "2010": "101031", "2011": "101031",
                  "2012": "101032", "2013": "101032"}
    slots = dat(C.t("Rank__RankRewardSlotCfg.tsv"))

    out_html, per_mod = [], {}
    for ao, mod, atype, cid in MODULES:
        before = len(ROWS)
        expand(ao, mod, atype, cid)
        for r in slots:
            if rank_owner.get(g(r, 1)) == ao:
                for iid, nm, qty in C.reward_rows(g(r, 4)):
                    add(mod, f"排行榜 {g(r,1)} 名次{g(r,2)}~{g(r,3)}", iid, qty, f"榜{g(r,1)}", f"RankSlot行{g(r,0)}")
        per_mod[(ao, mod, atype, cid)] = ROWS[before:]

    if a.html:
        out_html.append('<div class="note2"><b>按模块的原始投放表</b>：每个活动一张，行=一个投放位。'
                        '数量/权重/阈值/限购全部取自配置表原值，<b>未做概率换算、期望值、ROI、美元折算</b>。'
                        '「原始坐标」列可直接定位回 tsv。生成器 <code>KB\\方法论\\tools\\x3_module_drops_dump.py</code>。</div>')
        for (ao, mod, atype, cid), rows in per_mod.items():
            exists = ao in ao_tbl
            out_html.append(f'<div class="shead"><div class="n2">{ao}</div><div><h3>{html.escape(mod)}</h3>'
                            f'<p>ActvType {atype} · ContentID {cid} · {"AO 存在" if exists else "⚠️AO 不存在"} · 投放位 {len(rows)} 行</p></div></div>')
            if not rows:
                out_html.append('<div class="note">（该活动在配置里没有可展开的投放位，或内容表缺行）</div>')
                continue
            out_html.append('<div style="overflow-x:auto"><table><tr><th>投放位</th><th>道具ID</th><th>道具名</th><th>数量</th><th>权重/条件</th><th>原始坐标</th></tr>')
            for r in rows:
                out_html.append("<tr>" + "".join(f"<td>{html.escape(str(x))}</td>" for x in r[1:]) + "</tr>")
            out_html.append("</table></div>")
        open(a.html, "w", encoding="utf-8").write("\n".join(out_html))
        print(f"[OK] HTML 片段 {os.path.getsize(a.html)} 字节 -> {a.html}")

    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8", newline="") as f:
            wr = csv.writer(f, delimiter="\t", lineterminator="\n")
            wr.writerow(["模块", "投放位", "道具ID", "道具名", "数量", "权重/条件", "原始坐标"])
            wr.writerows(ROWS)
        print(f"[OK] TSV {len(ROWS)} 行 -> {a.tsv}")
    print("模块数:", len(per_mod), "| 有投放位的模块:", sum(1 for v in per_mod.values() if v))

if __name__ == "__main__":
    main()
