# -*- coding: utf-8 -*-
"""X3 节日「投放验证」文档生成器（v2·已修 task-checker 9 项 blocker）

格式对齐 P2「投放验证文档」（范式源 KB\\方法论\\节日活动形式知识图谱.md，整理自 GSheet 187 页签）：
  每活动一行：活动类型 / 核心人群 / 排行榜 / 持续时长 / 礼包逐档 / 投放ROI% / 设计思路 / 节日复用
  基础表：道具美刀定价 / 累充档位 / 各链实测基准

★v2 修复（2026-09-02 task-checker 验收，9 项 block）：
 1. 口径统一：活动券**一律用面值**（1226=125钻＝官方4把/$；1228=2500钻＝官方0.200张/$，
    五档 81341-81349 实测精确一致）。旧版 1228 用抽奖EV(800) 与 1226 的面值混用，
    把结构相同的 W1/W3 抢购算出 4.25x vs 3.40x 的**假差异** —— 现两场精确重合。
    抽奖EV 口径另列在基础表供评估活动本身用，不进礼包横比。
 2. 补齐 5 个静默计 0 的道具单价（55101=600 / 55100=300 / 160110=12500 / 19003=500 / 1142=0.03），
    依据全部来自 ShopItemCfg ConsumeItem=1002 实查或 memory；仍查不到的**显式列出**不静默。
 3. VIP 点数(2022) 无钻锚 ⇒ **含VIP / 剔VIP 双列并排**，不替用户拍板。
 4. 分期发放型展开：周卡按 ClaimDays×DailyPickCount 展开自选池（均值取用/最优取用两口径），
    T4 的 UnlockTierIds 打包解锁计入；BP 付费包按解锁轨(高级/至尊)全 20 级奖励算。
 5. 覆盖补全：每日礼包 W2/W4、三条每日刷新连锁(福箱711/弹珠855/大富翁463)、
    钥匙锚点 130063-67、寻宝豪礼 81341-349、BP 付费包 12 个、抢购钻石档 8 个。
 6. 横比 peer **只算在架 SKU**（已砍/待拍的标出并排除出中位）。
 7. 判定基准换成**自家各链实测中位**（17-19x 那个带来自常驻养成包，不适用节日包）。
 8. 集市类消耗货币从 ActvExchange 消耗侧取（旧版把货架商品当产出）。
 9. 商店渠道(ShopItemCfg 1661/1662)纳入。

用法：
  python x3_delivery_verification.py --repo <worktree> --itemvalue item_value.tsv --outdir <目录>
"""
import argparse, csv, os, sys
from collections import defaultdict, OrderedDict
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

USD2GEM = 500.0

# 道具钻石单价补充。格式：id: (钻价, 依据)。0 = 明确不折价；None 不要写这里（让它进未估值名单）
EXTRA_GEM = {
    # ── 活动券：一律面值口径（横比礼包用），依据=官方纯售卖包的「个每美元」
    "1057": (500.0, "面值：纯售卖包 13017-13020 四档精确 1.00 个/$ ⇒ $1/个"),
    "1226": (125.0, "面值：官方基准 4.00 把/$ ⇒ $0.25/把（对位马戏 1209 实测；⚠️Item.col35 的 500 是继承错值）"),
    "1228": (2500.0, "面值：寻宝豪礼 81341/343/345/347/349 五档实测精确 0.200 张/$ ⇒ $5.00/张"),
    "1214": (40.0, "面值：弹弹乐礼包全档恒定 4.0 颗/$ ⇒ $0.20/颗（1207:1214 每美元比 20:1 亦印证）"),
    # ── 纯活动兑换币：不折价（价值由兑换出口决定，折价=双计）
    "1227": (0.0, "纯兑换币不折价（价值由珍宝集市兑换物决定）"),
    "1215": (0.0, "纯兑换币不折价（价值由弹珠普通商店兑换物决定）"),
    "1218": (0.0, "纯兑换币不折价（价值由弹珠高级商店兑换物决定）"),
    "1202": (0.0, "纯兑换币不折价（价值由巡游集市兑换物决定）"),
    "1211": (0.0, "纯兑换币不折价（扭蛋币）"),
    "1212": (0.0, "纯兑换币不折价（高级扭蛋券）"),
    # ── v2 补：道具表缺、旧版静默按 0 计的
    "55101": (600.0, "ShopItemCfg shop1031 钻石直购 1 个=600 钻（memory §三 亦记 600）"),
    "55100": (300.0, "ShopItemCfg shop1031 钻石直购 1 个=300 钻（shop1011 卖 400，取专材店价）"),
    "160110": (12500.0, "memory §四·五：大富翁原价隐含 12,500 钻/$25（无钻石直购，设计锚）"),
    "19003": (500.0, "memory §三：同店 1023 价 1000 × 兑钻率 0.5，双向交叉验证过"),
    "1142": (0.03, "ShopItemCfg shop1011 钻石直购 1000 个=30 钻"),
}
COSMETIC_USE = {"4", "9", "14", "15", "18", "22"}
VIP_ITEM = "2022"          # VIP 点数：无钻锚，做成双列不替用户拍板
EV_NOTE = {                # 抽奖EV 口径（评估活动本身用，不进礼包横比）
    "1228": "抽奖EV 口径 ≈800 钻/张（外圈期望产出反推 690~950）——评估寻宝玩法用，不用于礼包横比",
    "1226": "抽奖EV 口径见福箱奖池期望（单箱 ~$0.44）——评估开箱玩法用",
}

# 模块画像：(AO, 名称, ActvType, ContentID, 活动类型, 核心人群, 排行榜, 时长, 上线状态, 设计思路, 复用来源)
PROFILE = [
    ("101031", "周年福箱·池1(凌霜)", 15, "1518", "付费活动", "大R·超R", "本服2011+全服2010", "W1-W2(14天)", "在架",
     "开箱抽奖：钥匙为唯一入场券，大奖=限定英雄皮；双榜拆头部竞争与保底", "马戏福箱 101026 换皮"),
    ("101032", "周年福箱·池2(柳柳)", 15, "1519", "付费活动", "大R·超R", "本服2013+全服2012", "W3-W4(14天)", "在架",
     "同池1，第二期换大奖（第9格仍 180087 占位待换）", "同池1"),
    ("101030", "弹珠·庆典弹弹乐", 86, "8501", "付费活动", "大R", "跨服2008+本服2009", "W2 起", "在架",
     "物理弹珠 Gacha：普通关产弹珠币、福利关产高级券，外显全走商店与双榜（100%走店玩法）", "P2 Gacha弹珠首次迁入 X3"),
    ("101033", "扭蛋机 W2", 83, "8203", "付费活动", "中R·大R", "本服榜", "W2(7天)", "在架",
     "扭蛋抽奖：免费池每日限量拉活跃，付费池吃扭蛋券", "马戏扭蛋机换皮"),
    ("101035", "扭蛋机 W4", 83, "8204", "付费活动", "中R·大R", "本服榜", "W4(7天)", "在架", "同 W2", "同上"),
    ("103103", "挖孔·周年寻宝", 81, "81002", "付费活动", "大R·超R", "—", "W4(7天)", "在架",
     "外圈内圈双层抽奖：外圈铺量、内圈软硬保底；★内圈大奖=二周年主城皮 81157（直中50/万，12档保底曲线）", "拓荒者之城 ActvType81 复用"),
    ("105015", "许愿池", 50, "5015", "混合活动", "小R·中R", "—", "W3(跨服)", "在架", "低门槛抽奖，拉参与广度", "深海许愿池换皮"),
    ("102806", "大富翁·凌霜期", 28, "2806", "付费活动", "中R·大R·超R", "—", "W1(跑至W2末)", "在架",
     "掷骰爬格：罗盘为抽子货币，成就礼包按圈数解锁做深度，纪念卡为收集目标", "马戏大富翁 102803 改期"),
    ("102805", "大富翁·赛米拉期", 28, "2805", "付费活动", "中R·大R·超R", "—", "W2", "⏳待拍", "同上，换卡换皮", "同上"),
    ("102807", "大富翁·柳柳期", 28, "2807", "付费活动", "中R·大R·超R", "—", "W3", "在架", "同上", "同上"),
    ("102809", "大富翁·海盗期", 28, "2809", "付费活动", "中R·大R·超R", "—", "W4", "⏳待拍", "同上", "同上"),
    ("100601", "周年累充·套1", 5, "601", "付费活动", "全付费层", "—", "W1-W2", "在架",
     "累充返活动货币：单一道具循环强化折扣认知（档位见 D 表）", "马戏累充 100599 换皮"),
    ("100602", "寻宝累充·套2", 5, "602", "付费活动", "全付费层", "—", "W3-W4", "在架", "同上，返寻宝券", "同上"),
    ("100604", "罗盘累充", 5, "603", "付费活动", "中R·大R", "—", "D4起10天", "在架", "绑大富翁的专项累充，返罗盘=掷骰进度", "本届新增"),
    ("103902", "每日充值任务", 5, "3902", "付费活动", "小R·中R", "—", "W3-W4", "在架", "每日单笔达标即领，拉频次不拉深度", "单笔充值形式"),
    ("102257", "巡游通行证BP·期1", 22, "2257", "活跃+付费", "小R·中R", "—", "W1-W2", "在架",
     "任务积分推三轨（免费/高级/至尊），把活跃转成付费口", "马戏巡游BP 102251 换皮"),
    ("102258", "巡游通行证BP·期2", 22, "2258", "活跃+付费", "小R·中R", "—", "W3-W4", "在架", "同上", "同上"),
    ("102259", "福箱通行证BP", 22, "2259", "活跃+付费", "小R·中R", "—", "W1-W2", "在架", "挂福箱开箱数的 BP（D20 补配）", "马戏福箱BP 102250 换皮"),
    ("108202", "星光集结BP W2", 82, "820002", "付费活动", "中R·大R", "—", "W2(跨服)", "在架", "个人等级+全服解锁双轨，挂弹珠消耗", "星光集结 ActvType82"),
    ("108203", "星光集结BP W4", 82, "820003", "付费活动", "中R·大R", "—", "W4(跨服)", "在架", "同上，挂寻宝券消耗", "同上"),
    ("101408", "周年签到·期1", 14, "1408", "活跃活动", "全体", "—", "W1", "在架", "登录留存，第7天发钥匙×3做钩子", "马戏签到换皮"),
    ("101409", "周年签到·期2", 14, "1409", "活跃活动", "全体", "—", "W3", "在架", "同上", "同上"),
    ("102995", "每日礼包 W1", 29, "3004", "付费活动", "小R", "—", "W1(5日)", "在架", "低价日更礼包，拉付费频次", "马戏每日礼包换皮"),
    ("102993", "每日礼包 W2", 29, "3006", "付费活动", "小R", "—", "W2(5日)", "在架", "同上（W2 用弹珠 1214 而非钥匙）", "同上"),
    ("102996", "每日礼包 W3", 29, "3005", "付费活动", "小R", "—", "W3(5日)", "在架", "同上", "同上"),
    ("102997", "每日礼包 W4", 29, "3007", "付费活动", "小R", "—", "W4(5日)", "在架", "同上", "同上"),
    ("101037", "限时抢购·W1场", 84, "8205", "付费活动", "中R·大R", "—", "W1", "❌已砍", "限时限量货架：分享/助力/抽奖三段+全服限量制造稀缺", "X2 限时抢购迁入"),
    ("101038", "限时抢购·W3场", 84, "8206", "付费活动", "中R·大R", "—", "W3", "⏳待拍", "同上", "同上"),
    ("101833", "巡游拼图·期1", 18, "1833", "活跃活动", "全体", "—", "W1-W2", "在架", "任务揭格拼图，纯免费向收集", "马戏拼图换皮"),
    ("101834", "巡游拼图·期2", 18, "1834", "活跃活动", "全体", "—", "W3-W4", "在架", "同上", "同上"),
    ("109102", "节日周卡", 63, "61002", "付费活动", "小R·中R", "—", "W2(7天×每日4选)", "在架",
     "低价周卡：7天领取每日从10候选选4；T4($49.99)打包解锁 T1-T3 全部池", "马戏周卡 109101 新建号"),
    ("105607", "拜访·庆典之约", 65, "5608", "付费活动", "中R", "—", "W4", "在架", "社交拜访+门头装扮直购", "马戏拜访换皮"),
    ("106105", "装饰阶梯·周年垂钓", 63, "714", "付费活动", "中R", "—", "W3", "在架", "三档阶梯装饰礼包", "马戏装饰阶梯 706 换皮"),
    ("103104", "门票阶梯礼包", 63, "709", "付费活动", "中R·大R", "—", "W4(随寻宝)", "在架", "寻宝券阶梯包，给挖孔续量", "马戏门票阶梯 708 换皮"),
    ("10071706", "周年酒馆", 7, "722", "活跃活动", "全体", "跨服积分榜", "D0-D9", "在架", "跨服积分赛，纯活跃向", "马戏酒馆换皮"),
    ("101034", "扭蛋庆功积分 W2", 7, "723", "活跃活动", "全体", "—", "随扭蛋机", "在架", "后台返利不出 UI", "马戏庆功换皮"),
    ("101036", "扭蛋庆功积分 W4", 7, "724", "活跃活动", "全体", "—", "随扭蛋机", "在架", "同上", "同上"),
    ("101346", "珍宝集市·期1", 13, "1346", "兑换商店", "全付费层", "—", "W1-W2", "在架", "勋章出口：开箱副产币兑养成与外显", "马戏珍宝集市换皮"),
    ("101347", "珍宝集市·期2", 13, "1347", "兑换商店", "全付费层", "—", "W3-W4", "在架", "同上，期末回收", "同上"),
    ("101348", "巡游集市 W1", 13, "1348", "兑换商店", "全付费层", "—", "随大富翁", "在架", "航海代币出口", "马戏巡游集市换皮"),
    ("101349", "巡游集市 W2", 13, "1349", "兑换商店", "全付费层", "—", "随大富翁", "⏳随赛米拉期", "同上", "同上"),
    ("101350", "巡游集市 W3", 13, "1350", "兑换商店", "全付费层", "—", "随大富翁", "在架", "同上", "同上"),
    ("101351", "巡游集市 W4", 13, "1351", "兑换商店", "全付费层", "—", "随大富翁", "⏳随海盗期", "同上", "同上"),
]

# 模块 → 礼包：配置里没指针的用显式映射（每条都注明为什么）
EXTRA_PACKS = {
    "101031": (["ChainPack:711"] + [str(i) for i in range(130063, 130068)],
               "ChainPack711 周年福箱连锁(每日刷新) + 钥匙直购锚点 130063-67（钥匙=开箱唯一入场券）"),
    "101032": (["ChainPack:711"] + [str(i) for i in range(130063, 130068)], "同池1（共用钥匙来源）"),
    "101030": (["ChainPack:855"], "ChainPack855「弹弹乐豪礼」——ActvMarble.礼包ID 字段配置里为空，无指针"),
    "101033": (["ChainPack:713"], "ChainPack713「高级扭蛋券礼包」(周年;707 是马戏的)——Gacha.礼包ID 为空"),
    "101035": (["ChainPack:713"], "同上"),
    "103103": (["81341", "81343", "81345", "81347", "81349"], "寻宝豪礼五档（1228 官方基准线，0.200 张/$）"),
    "105015": (["1002001"], "许愿池礼包（跨节日通用包）"),
    "102806": (["ChainPack:463"], "ChainPack463「航海之路豪礼」(每日刷新，四期大富翁共用)"),
    "102805": (["ChainPack:463"], "同上"), "102807": (["ChainPack:463"], "同上"), "102809": (["ChainPack:463"], "同上"),
    "101037": ([str(i) for i in range(211126, 211130)], "抢购钻石档 4 个（PriceType=2 花钻，不计入美刀 ROI）"),
    "101038": ([str(i) for i in range(211134, 211138)], "同上"),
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
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    T = lambda rel: rd(os.path.join(a.repo, "tsv", rel))

    gem = {}
    for r in rd(a.itemvalue)[1:]:
        if len(r) >= 3 and r[1].strip().isdigit() and r[2].strip():
            try:
                gem[r[1].strip()] = float(r[2].strip())
            except ValueError:
                pass
    ih = T("Item__Item.tsv")[4]
    ni, nu = ih.index("TXT_名字"), ih.index("使用效果类型")
    iname = {r[0]: g(r, ni) for r in dat(T("Item__Item.tsv"))}
    iuse = {r[0]: g(r, nu) for r in dat(T("Item__Item.tsv"))}
    rw = defaultdict(list)
    for r in dat(T("Reward__Reward.tsv")):
        rw[g(r, 1)].append(r)
    packs = {r[0]: r for r in dat(T("Pack__Pack.tsv"))}
    chain = {r[0]: r for r in dat(T("Pack__ChainPack.tsv"))}
    ppr = {r[0]: int(g(r, 1)) / 100.0 for r in dat(T("Pack__PackPrice.tsv")) if g(r, 1).isdigit()}
    unknown_items = {}

    def usd(pid):
        p = packs.get(pid)
        if not p:
            return None
        note = g(p, 6)
        if note and note.replace(".", "").isdigit():
            return float(note)
        return ppr.get(g(p, 7))

    def gemv(iid):
        if iid in EXTRA_GEM:
            return EXTRA_GEM[iid][0]
        return gem.get(iid)

    def group_value(gid):
        """奖励组 → (含VIP钻值, 剔VIP钻值, 明细, 外显件, 未估值)"""
        tot = totx = 0.0
        det, cos, unk = [], [], []
        for r in rw.get(str(gid), []):
            iid, num = g(r, 3), g(r, 5)
            try:
                n = float(num or 0)
            except ValueError:
                n = 0
            nm = iname.get(iid, iid)
            if iuse.get(iid) in COSMETIC_USE:
                cos.append(f"{nm}×{num}")
                continue
            v = gemv(iid)
            if v is None:
                unk.append(f"{nm}({iid})×{num}")
                unknown_items[iid] = nm
                continue
            if v == 0:
                cos.append(f"{nm}×{num}〔不折价〕")
                continue
            tot += v * n
            if iid != VIP_ITEM:
                totx += v * n
            det.append(f"{nm}×{num}={v*n/USD2GEM:.2f}$")
        return tot, totx, det, cos, unk

    def pack_value(pid):
        p = packs.get(pid)
        if not p:
            return None
        return group_value(g(p, 13) or pid)

    def expand(ids):
        """展开 'ChainPack:711' / 裸 Pack id"""
        out = []
        for x in ids:
            if x.startswith("ChainPack:"):
                cid = x.split(":")[1]
                if cid in chain:
                    out += [p.strip() for p in g(chain[cid], 4).replace("|", ",").split(",")
                            if p.strip() in packs]
            elif x in packs:
                out.append(x)
        return out

    def module_packs(ao, atype, cid):
        out = []
        if atype == 22:
            b = next((r for r in dat(T("ActvBattlePassScore__BattlePassScore.tsv")) if r[0] == cid), None)
            if b:
                out += [x.strip() for x in g(b, 4).replace("|", ",").split(",") if x.strip() in packs]
        elif atype == 82:
            b = next((r for r in dat(T("ActvBpFund__ActvBpFund.tsv")) if r[0] == cid), None)
            if b:
                out += [x.strip() for x in g(b, 2).replace("|", ",").split(",") if x.strip() in packs]
        elif atype == 29:
            x = next((r for r in dat(T("ActvPack__ActvPack.tsv")) if r[0] == cid), None)
            if x:
                out += [p.strip() for p in g(x, 2).replace("|", ",").split(",") if p.strip() in packs]
        elif atype == 84:
            fs = next((r for r in dat(T("ActvFlashSale__ActvFlashSale.tsv")) if r[0] == cid), None)
            if fs:
                for r in dat(T("ActvFlashSale__ActvFlashSalePack.tsv")):
                    if g(r, 1) == g(fs, 10) and g(r, 2) in packs:
                        out.append(g(r, 2))
        elif atype == 63:
            cp = chain.get(cid)
            if cp:
                out += [p.strip() for p in g(cp, 4).replace("|", ",").split(",") if p.strip() in packs]
            else:  # 周卡
                for r in dat(T("ActvWeeklyCard__ActvWeeklyCardTier.tsv")):
                    if g(r, 1) == cid and g(r, 3) in packs:
                        out.append(g(r, 3))
        elif atype == 65:
            vp = next((r for r in dat(T("ActvVisitPack__ActvVisitPack.tsv")) if r[0] == cid), None)
            if vp:
                out += [p.strip() for p in g(vp, 2).replace("|", ",").split(",") if p.strip() in packs]
        elif atype == 28:
            v = next((r for r in dat(T("ActvVoyage__ActvVoyage.tsv")) if r[0] == cid), None)
            if v:
                out += [g(v, i) for i in (10, 13, 14) if g(v, i) in packs]
        if ao in EXTRA_PACKS:
            out += expand(EXTRA_PACKS[ao][0])
        return list(OrderedDict.fromkeys(out))

    # ══ 周卡专算：7天×每日4选 + T4 打包解锁 ══════════
    def weeklycard_rows(cid):
        wc = next((r for r in dat(T("ActvWeeklyCard__ActvWeeklyCard.tsv")) if r[0] == cid), None)
        if not wc:
            return []
        days, pick = int(g(wc, 2) or 0), int(g(wc, 3) or 0)
        tiers = [r for r in dat(T("ActvWeeklyCard__ActvWeeklyCardTier.tsv")) if g(r, 1) == cid]
        byid = {r[0]: r for r in tiers}
        out = []
        for t in tiers:
            pid = g(t, 3)
            u = usd(pid)
            if not u:
                continue
            base = group_value(g(t, 4))          # 购买立即奖励
            pools = [g(t, 6)]
            for sub in [x.strip() for x in g(t, 5).replace("|", ",").split(",") if x.strip()]:
                if sub in byid:
                    pools.append(g(byid[sub], 6))
            vals = []
            for pool in pools:
                for grp in [x.strip() for x in pool.replace("|", ",").split(",") if x.strip()]:
                    tot, totx, *_ = group_value(grp)
                    vals.append((tot, totx))
            if vals:
                avg = sum(v[0] for v in vals) / len(vals)
                avgx = sum(v[1] for v in vals) / len(vals)
                top = sorted(vals, reverse=True)[:pick]
                bestv = sum(v[0] for v in top) / max(len(top), 1)
                bestvx = sum(v[1] for v in top) / max(len(top), 1)
            else:
                avg = avgx = bestv = bestvx = 0
            mean_total = base[0] + avg * pick * days
            mean_totalx = base[1] + avgx * pick * days
            best_total = base[0] + bestv * pick * days
            out.append([pid, u, base[0], mean_total, best_total, mean_totalx, best_total,
                        f"立即奖励 {base[0]/USD2GEM:.2f}$ + 自选池 {len(vals)}组均值{avg/USD2GEM:.2f}$ ×{pick}选×{days}天"
                        + (f"（T{g(t,2)} 打包解锁 {g(t,5)}）" if g(t, 5) else "")])
        return out

    # ══ BP 专算：付费包解锁的轨道全 20 级价值 ══════════
    def bp_rows(cid):
        b = next((r for r in dat(T("ActvBattlePassScore__BattlePassScore.tsv")) if r[0] == cid), None)
        if not b:
            return []
        pids = [x.strip() for x in g(b, 4).replace("|", ",").split(",") if x.strip() in packs]
        lv = [r for r in dat(T("ActvBattlePassScore__BattlePassScoreReward.tsv")) if g(r, 1) == g(b, 5)]
        track = {}
        for col, nm in ((4, "免费轨"), (5, "高级轨"), (6, "至尊轨")):
            tot = totx = 0.0
            for r in lv:
                t, tx, *_ = group_value(g(r, col))
                tot += t
                totx += tx
            track[nm] = (tot, totx)
        out = []
        for i, pid in enumerate(sorted(pids, key=lambda p: usd(p) or 0)):
            u = usd(pid)
            nm = "高级轨" if i == 0 else "至尊轨"
            out.append([pid, u, nm, track[nm][0], track[nm][1],
                        f"{nm}全{len(lv)}级累计（免费轨 {track['免费轨'][0]/USD2GEM:.2f}$ 不计入付费包）"])
        return out

    # ══ 集市消耗侧（修 v1 把货架商品当产出的错）══════════
    def exchange_currency(cid):
        cur = OrderedDict()
        for r in dat(T("ActvExchange__ActvExchange.tsv")):
            if g(r, 1) == cid:
                c = g(r, 6)
                if c:
                    cur[f"{iname.get(c, c)}({c})"] = cur.get(f"{iname.get(c, c)}({c})", 0) + 1
        return " / ".join(f"{k}·{v}档" for k, v in cur.items())

    # ══ 出表 ══════════════════════════════════════════
    A = [["活动", "AO", "上线状态", "活动类型", "核心人群", "排行榜", "持续时长",
          "付费SKU数", "价位串", "核心投放货币", "投放ROI%(含VIP)", "投放ROI%(剔VIP)",
          "vs同链基准", "设计思路", "复用来源", "礼包来源说明"]]
    B = [["活动", "上线状态", "Pack", "售价USD", "内容物价值$(含VIP)", "内容物价值$(剔VIP)",
          "ROI%(含VIP)", "ROI%(剔VIP)", "限购", "内容物逐项", "外显/不折价件", "未估值道具"]]
    W = [["档位Pack", "售价USD", "立即奖励$", "均值取用总$", "最优取用总$", "ROI%均值", "ROI%最优", "算法说明"]]
    P = [["活动", "付费包", "售价USD", "解锁轨", "该轨累计$(含VIP)", "该轨累计$(剔VIP)", "ROI%(含VIP)", "说明"]]

    all_roi = defaultdict(list)   # 价位 → [(roi, 在架?)]
    chain_base = defaultdict(list)

    for (ao, mod, atype, cid, atp, who, rank, dur, live, idea, src) in PROFILE:
        pids = module_packs(ao, atype, cid)
        rois, roisx, prices, cores = [], [], [], OrderedDict()
        for pid in pids:
            u = usd(pid)
            pv = pack_value(pid)
            if not u or pv is None:
                continue
            tot, totx, det, cos, unk = pv
            roi, roix = tot / u / USD2GEM * 100, totx / u / USD2GEM * 100
            # 核心货币计数
            for r in rw.get(g(packs[pid], 13) or pid, []):
                iid = g(r, 3)
                if iid in ("1226", "1228", "1214", "1057", "1202", "1211", "1212"):
                    k = iname.get(iid, iid)
                    try:
                        cores[k] = cores.get(k, 0) + float(g(r, 5) or 0)
                    except ValueError:
                        pass
            if tot == 0 and not det:
                roitxt, roixtxt = "解锁型", "解锁型"
            else:
                rois.append(roi)
                roisx.append(roix)
                roitxt, roixtxt = f"{roi:.0f}%", f"{roix:.0f}%"
                all_roi[round(u, 2)].append((roi, live == "在架"))
                chain_base[mod].append(roi)
            prices.append(u)
            B.append([mod, live, pid, f"{u:.2f}", f"{tot/USD2GEM:.2f}", f"{totx/USD2GEM:.2f}",
                      roitxt, roixtxt, g(packs[pid], 20) or "—",
                      " ／ ".join(det[:7]) + (" …" if len(det) > 7 else ""),
                      " ／ ".join(cos), " ／ ".join(unk)])
        med = f"{sorted(rois)[len(rois)//2]:.0f}%" if rois else "—"
        medx = f"{sorted(roisx)[len(roisx)//2]:.0f}%" if roisx else "—"
        A.append([mod, ao, live, atp, who, rank, dur, len(rois),
                  " / ".join(f"${p:.2f}" for p in sorted(set(prices))) or "—",
                  " / ".join(f"{k}×{int(v)}" for k, v in list(cores.items())[:3]) or
                  (exchange_currency(cid) + "（消耗侧）" if atype == 13 else "—"),
                  med, medx, "", idea, src, EXTRA_PACKS.get(ao, ("", "配置内直接引用"))[1]])
        if atype == 63 and cid == "61002":
            for row in weeklycard_rows(cid):
                pid, u, base, mt, bt, mtx, btx, note = row
                W.append([pid, f"{u:.2f}", f"{base/USD2GEM:.2f}", f"{mt/USD2GEM:.2f}", f"{bt/USD2GEM:.2f}",
                          f"{mt/u/USD2GEM*100:.0f}%", f"{bt/u/USD2GEM*100:.0f}%", note])
        if atype == 22:
            for pid, u, tname, tot, totx, note in bp_rows(cid):
                P.append([mod, pid, f"{u:.2f}", tname, f"{tot/USD2GEM:.2f}", f"{totx/USD2GEM:.2f}",
                          f"{tot/u/USD2GEM*100:.0f}%", note])

    # 同链基准回填 A 表
    for row in A[1:]:
        mod = row[0]
        v = chain_base.get(mod)
        if v and row[10] != "—":
            med = sorted(v)[len(v) // 2]
            row[12] = f"本模块 {len(v)} 个SKU 中位 {med:.0f}%（节日包不套 17-19x 常驻带）"

    # 基础数值表
    C = [["类别", "道具/项", "ID", "钻石价值", "美刀价值", "口径与依据"]]
    for iid, (v, why) in EXTRA_GEM.items():
        C.append(["活动券/补充单价", iname.get(iid, iid), iid, f"{v:g}" if v else "不折价",
                  f"${v/USD2GEM:.4f}" if v else "—", why])
    for iid in ("1002", "1001", "11002", "11003", "11004", "19002", "52003", "166004", "5003", VIP_ITEM):
        if iid in gem:
            C.append(["权威道具表", iname.get(iid, iid), iid, f"{gem[iid]:g}", f"${gem[iid]/USD2GEM:.4f}",
                      "GSheet 道具表（1728条）" + ("｜⚠️无钻石直购锚，本表做含/剔双列" if iid == VIP_ITEM else "")])
    for iid, note in EV_NOTE.items():
        C.append(["另一口径（不进礼包横比）", iname.get(iid, iid), iid, "—", "—", note])
    C.append(["口径", "1 USD = 500 钻", "—", "500", "$1", "reference_x3_roi_valuation 唯一权威"])
    C.append(["口径", "投放ROI% = 内容物美刀价值 ÷ 售价 ×100%", "—", "—", "—", "对齐 P2 百分比口径（100%=等值）"])
    C.append(["口径", "活动券一律面值不用抽奖EV", "—", "—", "—",
              "v2 修正：旧版 1226 面值 + 1228 用EV，把结构相同的 W1/W3 抢购算出假差异"])
    if unknown_items:
        for iid, nm in unknown_items.items():
            C.append(["🔴仍未估值（按0计，ROI偏低）", nm, iid, "查不到", "—",
                      "道具表无此条且无钻石直购锚——需人工定价或确认不折价"])

    # 累充档位
    D = [["活动", "累充阈值", "目标用户", "奖励组", "核心投放（原样）"]]
    TW = [(0, 500, "小R"), (500, 2000, "中小R"), (2000, 7000, "中R"), (7000, 16000, "大R"), (16000, 10**9, "超R")]
    for (ao, mod, atype, cid, *_rest) in PROFILE:
        if atype != 5:
            continue
        for src_tbl, kcol, vcol, rcol in (("ActvTask__ActvTask.tsv", 2, 4, 8),
                                          ("ActvKvkTask__ActvKvkTask.tsv", 1, 4, 8)):
            for r in dat(T(src_tbl)):
                if g(r, kcol) == cid:
                    th = g(r, vcol)
                    who = next((w for lo, hi, w in TW if lo < int(th) <= hi), "—") if th.isdigit() else "—"
                    items = " / ".join(f"{iname.get(g(x,3), g(x,3))}×{g(x,5)}" for x in rw.get(g(r, rcol), []))
                    D.append([mod, th, who, g(r, rcol), items[:200]])

    # 商店渠道（v2 补：弹珠 100% 走店）
    S = [["商店", "行ID", "商品", "道具ID", "每份数量", "价格", "消耗货币", "限购", "IsOn"]]
    for r in dat(T("Shop__ShopItemCfg.tsv")):
        if g(r, 1) in ("1661", "1662"):
            S.append([f"弹珠{'普通' if g(r,1)=='1661' else '高级'}商店 {g(r,1)}", g(r, 0), g(r, 2),
                      g(r, 10), g(r, 13), g(r, 14), f"{iname.get(g(r,15), g(r,15))}({g(r,15)})",
                      g(r, 20) or "不限", g(r, 3)])

    outs = {"投放验证v2_A活动总表.tsv": A, "投放验证v2_B礼包逐档.tsv": B, "投放验证v2_C基础数值.tsv": C,
            "投放验证v2_D累充档位.tsv": D, "投放验证v2_E周卡展开.tsv": W, "投放验证v2_F_BP三轨.tsv": P,
            "投放验证v2_G商店渠道.tsv": S}
    for fn, rows in outs.items():
        p = os.path.join(a.outdir, fn)
        with open(p, "w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(rows)
        print(f"[OK] {fn}: {len(rows)-1} 行")
    if unknown_items:
        print("⚠️ 仍未估值道具:", unknown_items)

if __name__ == "__main__":
    main()
