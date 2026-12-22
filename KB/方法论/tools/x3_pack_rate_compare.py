# -*- coding: utf-8 -*-
r"""X3 礼包投放横比器 —— 「这个道具在现役礼包里卖多少钱」+「连锁全链打通值多少」

## 为什么要有它
[[reference_x3_roi_valuation]] §四·五·五 定的规矩：**定量靠横比同道具的现役礼包族，
不是拿 ROI 倒推**。但每次要横比都得现写一段 Pack→Content→Reward 的展开代码
（2026-08-25 周年抢购案一轮里就现写了三遍）。固化成工具。

## 三个子命令
    item  <道具ID>            列出所有发这个道具的**付费**礼包，按价位排，给「个每美元」
    chain <ChainPack ID>      展开一条连锁，逐档 + **全链打通**的总花费/总价值/综合个每美元
    group <FlashSalePackGroup> 展开限时抢购的一个 PackGroup（含限量）
    bptrack --track 至尊     全表 BP「该轨估值 ÷ 解锁价」横切，抓超发唯一异类（2026-09-17 挖孔通行证案加）

    可加 --vs <ChainPack ID>  把 group/item 的档位与该连锁的**同价位档**逐档对比

## 口径（照 reference_x3_roi_valuation，别另编）
- 1 USD = 500 钻
- 单价表见下方 `UNIT`。★**没有独立直购包的道具不要给它编钻价**（§九），
  这里给 0 → 它不计入折钻 ROI，只看「个每美元」。宁可少算也别编。
- 「个每美元」是**无歧义**的口径，折钻 ROI 依赖单价表，两者别混用（§七）。

用法:
    python x3_pack_rate_compare.py item 1226                                   # 默认 --repo C:/x3-project，读磁盘
    python x3_pack_rate_compare.py item 1226 --branch origin/dev_festival      # git show 读该分支
    （2026-09-23 默认已切 x3-project；老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
     ☠ 带 --branch 时 git 一律在仓根跑、路径带 gdconfig/tsv/ 前缀：旧版 `--repo C:/x3-project/gdconfig --branch`
       会在嵌套的老仓 checkout 里 git show，**静默读到老仓**；现在自动回退到仓根。）
    python x3_pack_rate_compare.py chain 711 --repo ...
    python x3_pack_rate_compare.py group 82051 --repo ... --vs 711
"""
import argparse, csv, io, os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

sys.stdout.reconfigure(encoding="utf-8")

USD = 500.0        # 1 USD = 500 钻

# 钻石单价。有纯售卖包/商店价支撑的才填；**没锚的一律留 0**（见模块串 §九）
UNIT = {
    # —— 2026-09-03 实测补锚（全档恒定个/$ ⇒ 官方基准锚，见 reference_x3_roi_valuation §十六）——
    "1214": 250,    # 庆典弹珠   2.00个/$ (庆典弹弹乐礼包付费1-5 全档恒定)
    "1211": 125,    # 节日扭蛋币 4.00个/$ (扭蛋高级券道具获取包 全档恒定)
    "1212": 125,    # 高级扭蛋券 4.00个/$ (同上)
    "1002": 1,        # 钻石
    "2022": 200,      # 100VIP点数
    "1057": 500,      # 航海罗盘（纯直购包 13017-13020 四档精确 1.00 个/$）
    "1209": 125,      # 马戏门票（纯抽奖券包 13025/13040/13026/13027/13028 恒定 4.00 个/$）
    "1226": 125,      # 周年庆典钥匙 = 1209 对位
    "1234": 125, "1242": 125,   # 万圣夜钥匙 / 黑五钥匙：福箱钥匙礼包族全档恒 4.00 个/$（130086-089 / 130109-111，11-13 补；之前没填=计 0 把每日礼包 ROI 算低 1）
    "8501001": 100,   # 挖孔能量铲（直售链 859：$9.99→50 / $19.99→100 / $49.99→250 恒 5.00 个/$）
    "1207": 850,      # 马戏寻宝券（外圈口径 690-950；端到端约 3300，两个口径别混）
    "1228": 850,      # 周年寻宝券 = 1207 对位
    "11004": 800,     # 1h 通用加速
    "55100": 50,      # 高级木板 —— 纯直购包「船只改装-升级材料-道具获取」$1.99→20/$19.99→200/$49.99→500 恒 10 个/$（10-20 由 300 改：300 无包支撑，按 300 算这组包 ROI=6 明显错）
    "1008": 0.01,     # 冒险阅历 —— 纯直购包「英雄经验-常规礼包」$4.99→20万…$99.99→500万 主流 5 万点/$（10-20 由 0.03 策划参考价改）
    "1142": 0.03,     # 驯养经验 —— 无纯直购包（海妖经验包都配足额钻石、经验白送），沿用策划参考价（10-20 核过）
    "1127": 100,      # 金海银元 —— 纯直购「金海银元快捷购买」$49.99→250/$99.99→500 恒 5 个/$（11-24 圣诞小额转盘补锚）
    "165905": 170,    # 英雄装备材料袋 —— 开袋自选 10 颗野性/精准/勇气/冒险之石(165901-04 各 17 钻)（11-24 补锚）
    "55101": 125,     # 神秘金属 —— 纯直购包「船只改装-升星材料-道具获取」$4.99→20/$29.99→120 恒 4 个/$（10-20 新增）
    # ── 2026-09-03 批量补锚：全部由「零钻·单一道具的纯直购包」反推（§九认可方式，不是编的）──
    #    复跑方式见 x3_pack_value_breakdown.py 的 --derive-anchors
    "7002": 1000,     # 异国美酒(英雄碎片) 三档 $19.99→10/$59.99→30/$99.99→50 恒 0.50 个/$
    "7001": 1000,     # 英雄美酒 同上 0.50 个/$
    "52003": 1000,    # 万能传奇信物 —— 船长豪礼 $49.99→25/$99.99→50 恒 0.50 个/$（原注释"无锚"已失效）
    "19003": 500,     # 传奇技能书 常规礼包 $4.99→5/$9.99→10/$19.99→20/$29.99→30 恒 1.00 个/$
    "19135": 1000,    # 英雄专属技能书 $19.99→10
    "1133": 5000,     # 争霸奖券 变强礼包 $19.99→2/$49.99→5/$99.99→10 恒 0.10 个/$
    "55102": 1000,    # 保护液 $9.99→5
    "1021": 500,      # 约会照片 $9.99→10
    "1029": 10000,    # 商会认证 $19.99→1
    "1022": 472,      # 永生玫瑰 玫瑰礼包族 ≈1.0 个/$（三档 1.002/1.1/1.06，取中位）
    "14000": 45,      # 遗失秘宝 黑市罐子 $4.99→50
    "160110": 2500,   # 诅咒的龙骸 $4.99→1
    "57002": 35,      # 技能冷却药剂
    "57005": 7,       # 速效治疗药水
    "160001": 500, "160005": 500, "160009": 500, "160013": 500,   # Ⅰ阶船只 勋章/船舱/火炮/装甲蓝图，各 $4.99→5
    "165901": 17, "165902": 17, "165903": 17, "165904": 17,       # 野性/精准/勇气/冒险之石 $4.99→150
    "4905001": 250, "4905002": 357, "4905003": 2500, "4905004": 6250,  # 地牢 翠潮/蓝渊/紫曜/金辉结晶
    # 指定英雄信物 51001-51099 统一 1000 钻/个（锚=信物-维奥莱特 4 个纯直购包恒 0.50 个/$）
    **{str(i): 1000 for i in range(51001, 51100)},
    # ⚠️ VIP点数 2022=200 是历史沿用值，**没有纯直购包背书**，但它在很多包里占 35~50% 价值
    #    ⇒ 任何"包内价值构成"结论都对它敏感，用前先复核（2026-09-03 挂账未解）
}


def load(repo, branch=None):
    """branch=None 读工作区；给了 branch 就用 git show 读该分支（免切分支/免开 worktree）。

    ☠ 2026-09-01 实证：主仓常停在别人的在途分支上，直接读工作区会把
    「该分支没有的道具」当成「这个道具没有付费包锚」—— 静默误判成 0 结果。
    查只存在于别的分支的道具（如 dev_festival 上的节日货币）一律带 --branch。
    """
    # ☠ 2026-09-23：git 读取必须在仓根 + gdconfig/tsv/ 前缀（x3-project/gdconfig 是老仓嵌套 checkout）；
    #   磁盘读取用 <仓>/gdconfig/tsv。两者都拒绝老仓。
    if branch:
        root = RR.resolve(repo)
    else:
        gd = RR.gdconfig_dir(repo)

    def tbl(f):
        if branch:
            rel = RR.TSV + f
            out = subprocess.run(["git", "-C", root, "show", "%s:%s" % (branch, rel)],
                                 capture_output=True)
            if out.returncode != 0:
                sys.exit("读不到 %s:%s（仓根 %s）-> %s" % (branch, rel, root, out.stderr.decode("utf-8", "replace")[:200]))
            return list(csv.reader(io.StringIO(out.stdout.decode("utf-8", "replace")), delimiter="	"))
        p = os.path.join(gd, "tsv", f)
        return list(csv.reader(io.open(p, encoding="utf-8", newline=""), delimiter="	"))
    d = {}
    d["price"] = {r[0]: int(r[1]) for r in tbl("Pack__PackPrice.tsv")[6:] if r and r[0].isdigit()}
    d["item"] = {r[0]: r[1] for r in tbl("Item__Item.tsv")[6:] if r and r[0].isdigit()}
    rw = {}
    for r in tbl("Reward__Reward.tsv")[6:]:
        if len(r) > 5 and r[1].isdigit():
            rw.setdefault(r[1], []).append(r)
    d["reward"] = rw
    d["pack"] = {r[0]: r for r in tbl("Pack__Pack.tsv")[6:] if r and r[0].isdigit() and len(r) > 13}
    d["chain"] = {r[0]: r for r in tbl("Pack__ChainPack.tsv")[6:] if r and r[0].isdigit()}
    try:
        d["bps"] = tbl("ActvBattlePassScore__BattlePassScore.tsv")
        d["bpr"] = tbl("ActvBattlePassScore__BattlePassScoreReward.tsv")
    except Exception:
        d["bps"], d["bpr"] = [], []
    try:
        d["fsp"] = tbl("ActvFlashSale__ActvFlashSalePack.tsv")
    except Exception:
        d["fsp"] = []
    return d


def dollars(d, pack_row):
    return d["price"].get(pack_row[7], 0) / 100.0


def contents(d, pack_row):
    return d["reward"].get(pack_row[13], [])


def value(d, items):
    """折钻总值。单价表里没有的道具计 0，并回报它 —— 免得静默低估。"""
    v, unknown = 0.0, set()
    for x in items:
        u = UNIT.get(x[3])
        if u is None:
            unknown.add("%s(%s)" % (d["item"].get(x[3], x[3]), x[3]))
        else:
            v += u * float(x[5] or 0)
    return v, unknown


def desc(d, items):
    return " + ".join("%s×%s" % (d["item"].get(x[3], x[3]), x[5]) for x in items)


def line(d, dd, items, item_id=None, extra=""):
    v, unk = value(d, items)
    roi = ("%.2f" % (v / (dd * USD))) if dd else "  -  "
    rate = ""
    if item_id:
        n = sum(float(x[5] or 0) for x in items if x[3] == item_id)
        rate = ("%.2f 个/$" % (n / dd)) if dd and n else ""
    return "  $%-8.2f %-52s %-12s ROI %-6s %s" % (dd, desc(d, items)[:52], rate, roi, extra), unk


def cmd_item(d, a):
    print("=== 发【%s %s】的付费礼包（按价位排）===" % (a.target, d["item"].get(a.target, "?")))
    rows = []
    for r in d["pack"].values():
        items = contents(d, r)
        n = sum(float(x[5] or 0) for x in items if x[3] == a.target)
        dd = dollars(d, r)
        if n and dd:
            rows.append((dd, n / dd, r, items, n))
    if not rows:
        print("  （没有发这个道具的付费包 —— 也就是说它没有官方直购锚，只能按 EV 反推）")
        return
    allunk = set()
    for dd, rate, r, items, n in sorted(rows):
        s, unk = line(d, dd, items, a.target, "Pack %-8s %s" % (r[0], r[2][:22]))
        allunk |= unk
        print(s)
    rates = sorted({round(x[1], 2) for x in rows})
    print("\n  个每美元区间: %s" % rates)
    if len(rates) == 1:
        print("  ⇒ 全档恒定 %.2f 个/$ ⇒ **这就是官方基准锚**（可当 ROI 1.0 的单价用）" % rates[0])
    else:
        print("  ⇒ 多档不一致：最低 %.2f = 常规档，高于它的是「甜档」，倍率 = 实际/最低" % rates[0])
    if allunk:
        print("  ⚠️ 单价表里没有的道具（折钻 ROI 已把它们计 0，是低估）: %s" % sorted(allunk))


def chain_rollup(d, cid, item_id=None):
    c = d["chain"][cid]
    spend = tot = n_item = n_free = 0.0
    per = []
    allunk = set()
    for pid in c[4].split("|"):
        r = d["pack"].get(pid)
        if not r:
            per.append(("  🔴 Pack %s 不存在" % pid, set()))
            continue
        dd = dollars(d, r)
        items = contents(d, r)
        v, unk = value(d, items)
        allunk |= unk
        spend += dd
        tot += v
        if item_id:
            k = sum(float(x[5] or 0) for x in items if x[3] == item_id)
            n_item += k
            if not dd:
                n_free += k
        per.append(line(d, dd, items, item_id))
    return c, spend, tot, n_item, n_free, per, allunk


def cmd_chain(d, a, item_id=None):
    c, spend, tot, n_item, n_free, per, unk = chain_rollup(d, a.target, item_id)
    print("=== ChainPack %s %s ===" % (a.target, c[1]))
    for s, _ in per:
        print(s)
    print("\n  ★全链打通：花费 $%.2f (=%.0f钻)  总价值 %.0f钻  ⇒ **全链 ROI %.2f**"
          % (spend, spend * USD, tot, tot / (spend * USD)))
    if item_id and n_item:
        print("  %s 合计 %.0f 个（免费档白送 %.0f）⇒ **综合 %.2f 个/$**"
              % (d["item"].get(item_id, item_id), n_item, n_free, n_item / spend))
    if unk:
        print("  ⚠️ 单价表里没有的道具（ROI 已计 0，是低估）: %s" % sorted(unk))
    return c, spend, tot


def cmd_group(d, a, item_id=None):
    rows = [r for r in d["fsp"][6:] if len(r) > 6 and r[1] == a.target and r[3] != "0"]
    print("=== 限时抢购 PackGroup %s（只列直购档）===" % a.target)
    for r in sorted(rows, key=lambda x: int(x[6])):
        pk = d["pack"].get(r[2])
        if not pk:
            continue
        dd = d["price"].get(r[4], 0) / 100.0
        items = d["reward"].get(r[2], [])
        s, _ = line(d, dd, items, item_id, "全服限量 %s" % r[5])
        print(s)


TRACKS = [("免费", 4), ("高级", 5), ("至尊", 6)]   # BattlePassScoreReward 三轨列位


def cmd_bptrack(d, a):
    """战令/通行证「某一轨内容估值 ÷ 解锁价」全表横切 —— 抓超发的唯一异类。

    2026-09-17 挖孔通行证案固化：单看一条 BP「至尊轨 650 铲 + 15,000 钻」判不出贵贱，
    要把全表 BP 的同一轨都折成美元除以解锁包价来看。

    ☠ **结论对 UNIT 锚极度敏感，别手搓锚**：同一天我先用自编的 $0.25/罗盘 跑，得到"基线 2.8-3.6x、
    挖孔 8.0x 是唯一异类"；换成本文件 ratified 的 1057=500钻($1.00) 后，基线变成 **2.8x-10.0x**
    （马戏巡游 10.0x / 周年巡游 7.9x / 尼罗 6.5x），挖孔 8.0x **落在区间内、不是异类**。
    ⇒ 跑完先看清单里有没有靠"钻石已兑付满售价"撑起来的虚高锚（如 1057 的 13017 包），
      再决定这条横切能不能当证据。含不可定价道具的行已单列，别拿它们的数字当结论。

    ✅ **不吃锚的替代判据（更硬）**：克隆型 BP 直接比「源 BP 各轨货币数 → 新 BP 各轨货币数」的换算率。
      挖孔案：免费 7→7(1.00x)、高级 35→42(1.20x)、至尊 128→650(**5.08x**) —— 同一次克隆三套换算率，
      与任何外部单价无关，这才是真正站得住的信号。
    """
    lv = {}
    for r in d["bpr"][6:]:
        if r and len(r) > 7 and r[1].strip().isdigit():
            lv.setdefault(r[1], []).append(r)
    ti = [x for x in TRACKS if x[0] == a.track]
    if not ti:
        sys.exit("--track 只能是 免费 / 高级 / 至尊")
    tname, tcol = ti[0]
    # 解锁包：Pack 列第 1 个 = 高级轨解锁，第 2 个 = 至尊轨解锁；免费轨无解锁价
    pidx = {"高级": 0, "至尊": 1}.get(tname)
    out = []
    for r in d["bps"][6:]:
        if not r or not r[0].strip().isdigit() or len(r) < 6 or r[2] != "1":
            continue
        g = r[5].strip()
        if g not in lv:
            continue
        v, unk = 0.0, set()
        for row in lv[g]:
            iv, iu = value(d, d["reward"].get(row[tcol], []))
            v += iv
            unk |= iu
        packs = [p for p in r[4].split("|") if p]
        dd = 0.0
        if pidx is not None and len(packs) > pidx and packs[pidx] in d["pack"]:
            dd = dollars(d, d["pack"][packs[pidx]])
        out.append((v / (dd * USD) if dd else 0.0, r[0], r[1][:26], packs[pidx] if pidx is not None and len(packs) > pidx else "", dd, v, unk))
    clean = sorted([o for o in out if not o[6] and o[4]], key=lambda o: o[0])
    dirty = [o for o in out if o[6] and o[4]]
    print("=== BP【%s轨】内容估值 / 解锁价 —— 可完整定价的 %d 条（基线看这里）===" % (tname, len(clean)))
    for roi, bid, note, pid, dd, v, _ in clean:
        print("  %-8s %-26s 解锁包 %-9s $%-7.2f 估值 $%-8.2f  **%.1fx**" % (bid, note, pid, dd, v / USD, roi))
    if clean:
        lo, hi = clean[0][0], clean[-1][0]
        print("  ⇒ 基线区间 %.1fx – %.1fx；离群判据：超出上界 1.5 倍即需给出设计理由" % (lo, hi))
    print()
    print("--- 含不可定价道具、只能参考的 %d 条 ---" % len(dirty))
    for roi, bid, note, pid, dd, v, unk in sorted(dirty, key=lambda o: o[0]):
        print("  %-8s %-26s $%-7.2f 可量化 $%-8.2f (%.1fx) 未计价: %s"
              % (bid, note, dd, v / USD, roi, ",".join(sorted(unk))[:46]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["item", "chain", "group", "bptrack"])
    ap.add_argument("target", nargs="?", default="")
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根/worktree 根或其 gdconfig 目录（默认 C:/x3-project；老仓一律拒绝）")
    ap.add_argument("--item", help="chain/group 模式下，重点跟踪的道具 ID")
    ap.add_argument("--track", default="至尊", help="bptrack 模式：免费/高级/至尊，默认至尊")
    ap.add_argument("--vs", help="拿一条 ChainPack 做同价位逐档对比")
    ap.add_argument("--branch", help="改读该分支(git show)，不切分支/不开 worktree。查只存在于 dev_festival 的节日货币必须带，否则读的是主仓当前分支、会静默报「无付费包锚」")
    a = ap.parse_args()
    d = load(a.repo, a.branch)

    if a.mode == "bptrack":
        cmd_bptrack(d, a)
        return 0
    if a.mode == "item":
        cmd_item(d, a)
    elif a.mode == "chain":
        cmd_chain(d, a, a.item)
    else:
        cmd_group(d, a, a.item)

    if a.vs and a.mode in ("group", "item"):
        c, spend, tot = None, 0, 0
        cc = d["chain"][a.vs]
        at = {}
        for pid in cc[4].split("|"):
            r = d["pack"].get(pid)
            if not r:
                continue
            dd = dollars(d, r)
            if dd:
                v, _ = value(d, contents(d, r))
                n = sum(float(x[5] or 0) for x in contents(d, r) if x[3] == a.item) if a.item else 0
                at[dd] = (n, v)
        print("\n=== 与 ChainPack %s《%s》同价位逐档对比 ===" % (a.vs, cc[1]))
        src = ([r for r in d["fsp"][6:] if len(r) > 6 and r[1] == a.target and r[3] != "0"]
               if a.mode == "group" else [])
        for r in sorted(src, key=lambda x: int(x[6])):
            dd = d["price"].get(r[4], 0) / 100.0
            items = d["reward"].get(r[2], [])
            n = sum(float(x[5] or 0) for x in items if x[3] == a.item) if a.item else 0
            if dd not in at or not n:
                continue
            cn, cv = at[dd]
            v, _ = value(d, items)
            print("  $%-8.2f 连锁 %-5.0f ROI %.2f  ｜  本组 %-5.0f ROI %.2f  ⇒ 量 %.2f× / ROI %.2f×"
                  % (dd, cn, cv / (dd * USD), n, v / (dd * USD), n / cn,
                     (v / (dd * USD)) / (cv / (dd * USD))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
