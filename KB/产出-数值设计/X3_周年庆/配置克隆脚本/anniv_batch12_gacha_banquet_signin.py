# -*- coding: utf-8 -*-
"""周年庆 块A 批次12：扭蛋机 ×2 + 庆功宴 ×2 + 签到 ×2

用户 2026-08-24：「做了呗」（这三块不依赖任何拍板）

| 模块 | 数量 | AO | ContentID | 其它表 |
|---|---|---|---|---|
| 扭蛋机 | 2（W2 / W4） | **101033 / 101035** | ActvCircusGacha **8203 / 8204** | 奖池组 **82013·82014 / 82015·82016**｜RuleTips **40012** |
| 庆功宴（扭蛋返利·不出 UI） | 2 | **101034 / 101036** | ActvScoreMulti **723 / 724** | 积分组 **7231 / 7241**｜阶段榜 **RankCfg 2015 / 2016** |
| 签到 | 2（W1 凌霜 / W3 柳柳） | **101408 / 101409** | ActvLogin **1408 / 1409** | Reward **62901-62904** |

## 货币沿用不新建（与块B 已确认）
`1211 节日扭蛋币` / `1212 高级扭蛋券` **定名时就没带节日词**，跟 `1057 罗盘` / `1202 代币` /
`1208 彩虹星` 一个待遇 ⇒ 直接沿用，不建周年专属扭蛋货币。

## 复用 vs 克隆（每处都 dump 过内容才定，遵守 must-check 新条目）
| 源 | 内容实查 | 处置 |
|---|---|---|
| 扭蛋**免费池** 82011（6 行） | 罗盘/三加速/冒险阅历/硬木板，**全通用** | 仍**克隆**新组（期次要能独立调） |
| 扭蛋**付费池** 82012（6 行） | 🔴 含 **`1207 马戏团寻宝券`** | **克隆 + 1207→1228 周年寻宝券** |
| 庆功宴 14 档积分奖 30970-30983 | 全发 `1211 扭蛋币`，**纯货币无外显** | **直接复用**，不新建 |
| 庆功宴榜奖 12 档 30984-30995 | 三加速/技能书/3101，**全通用** | **直接复用**，不新建 |
| 签到日常奖 59815 / 第7天 59816 | 🔴 含 `1209 马戏门票` + `180083 马戏卡` | **新建 62901-62904**（按期换卡 + 1226 钥匙） |

## 庆功宴是绑定子活动，不提单
马戏 `ActvGroupSchedule 10008`：`101027 马戏扭蛋机 ← 101028 马戏庆功宴`。
庆功宴**代码上被扭蛋机关联做后台返利、不出 UI**（马戏 101028 备注原文：「扭蛋机101027的代码关联本积分活动做后台返利、不出UI，勿删本行配置」）
⇒ 周年同样绑定：`101033 ← 101034`、`101035 ← 101036`，**不提 iGame 单**。
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


def find(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i
    return -1


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


def maxid(lines, col=0):
    v = [int(ln.split("\t")[col]) for ln in lines
         if len(ln.split("\t")) > col and ln.split("\t")[col].strip().isdigit()]
    return max(v)


report = []

# ============================================================
# 一、扭蛋机 ×2
# ============================================================
GACHA = [  # AO, CID, 免费池, 付费池, 期名, 回收(末期才配)
    ("101033", "8203", "82013", "82014", "W2", ""),
    ("101035", "8204", "82015", "82016", "W4", "1211,2100|1212,2100"),
]
# 奖池组
p = T("ActvCircusGacha__ActvCircusGachaReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = {g: [ln.split("\t") for ln in lines if len(ln.split("\t")) > 5 and ln.split("\t")[1] == g]
       for g in ("82011", "82012")}
assert all(src.values()), "扭蛋源奖池 82011/82012 缺失"
have = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
row = maxid(lines) + 1
new, swapped = [], 0
for ao, cid, free_g, pay_g, label, rec in GACHA:
    for newg, oldg in ((free_g, "82011"), (pay_g, "82012")):
        assert newg not in have, "扭蛋奖池组已存在 " + newg
        for r0 in src[oldg]:
            r = list(r0)
            r[0] = str(row); row += 1
            r[1] = newg
            if r[2] == "1207":                 # 马戏团寻宝券 → 周年寻宝券
                r[2] = "1228"
                r[3] = "%s-周年寻宝券" % label
                swapped += 1
            new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("扭蛋奖池 OK: 82013/82014(W2) 82015/82016(W4) 共 %d 行；1207→1228 换了 %d 处" % (len(new), swapped))

# RuleTips 40012
p = T("RuleTips__RuleTips.tsv")
lines = read(p)
assert find(lines, "40012") == -1, "RuleTips 40012 已存在"
i = find(lines, "40002")
assert i > 0, "克隆源 RuleTips 40002 缺失"
r = lines[i].split("\t")
r[0] = "40012"
r[2] = "周年扭蛋机"
r[3] = ("<color=#18962D>【周年扭蛋机】</color>\\n"
        "<color=#18962D>【活动介绍】</color>\\n"
        "1.活动期间，可投入【节日扭蛋币】转动扭蛋机，获得随机奖励。\\n"
        "2.使用【高级扭蛋券】可转动高级奖池，奖励更丰厚。\\n"
        "3.参与周年庆活动可获得扭蛋币返利。\\n"
        "4.活动结束后，未使用的扭蛋币与扭蛋券将转化为资源。")
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines)
report.append("RuleTips OK: 40012 周年扭蛋机（逐条改语义，未照抄马戏 40002）")

# ActvCircusGacha 8203/8204
p = T("ActvCircusGacha__ActvCircusGacha.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i = find(lines, "8201")
assert i > 0
ins = []
for ao, cid, free_g, pay_g, label, rec in GACHA:
    assert find(lines, cid) == -1, "ActvCircusGacha 已存在 " + cid
    r = lines[i].split("\t")
    r[0] = cid
    r[5] = free_g
    r[6] = pay_g
    r[13] = "DK_img_Activity_anniv_gacha_icon"          # 写目标名待出图
    if len(r) > 14:
        r[14] = "26周年庆-扭蛋机%s；免费池%s/付费池%s（克隆马戏 8201，付费池 1207→1228）" % (label, free_g, pay_g)
    ins.append("\t".join(r))
lines[i + 1:i + 1] = ins
write(p, lines + tail)
report.append("ActvCircusGacha OK: 8203 / 8204")

# ============================================================
# 二、庆功宴 ×2（扭蛋返利·不出 UI·绑扭蛋机）
# ============================================================
BANQ = [("101034", "723", "7231", "2015", "W2"),
        ("101036", "724", "7241", "2016", "W4")]
# RankCfg 2015/2016（阶段榜）
p = T("Rank__RankCfg.tsv")
lines = read(p)
i = find(lines, "2007")
assert i > 0, "克隆源 RankCfg 2007 缺失"
ins = []
for ao, cid, sg, rk, label in BANQ:
    assert find(lines, rk) == -1, "RankCfg 已存在 " + rk
    r = lines[i].split("\t")
    r[0], r[1] = rk, "活动-26周年庆-扭蛋庆功积分排名%s" % label
    ins.append("\t".join(r))
lines[i + 1:i + 1] = ins
write(p, lines)
report.append("RankCfg OK: 2015 / 2016（克隆 2007）")

# RankRewardSlotCfg：12 档，奖励组 30984-30995 复用（已 dump 确认全通用）
p = T("Rank__RankRewardSlotCfg.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src2 = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 4 and ln.split("\t")[1] == "2007"]
assert len(src2) == 12, "榜 2007 档位数异常 %d" % len(src2)
have = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
row = maxid(lines) + 1
new = []
for ao, cid, sg, rk, label in BANQ:
    assert rk not in have, "RankRewardSlotCfg 已有 " + rk
    for r0 in src2:
        r = list(r0)
        r[0] = str(row); row += 1
        r[1] = rk
        if len(r) > 5:
            r[5] = r[5].replace("马戏扭蛋庆功", "26周年庆-扭蛋庆功%s" % label)
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("RankRewardSlotCfg OK: 榜 2015/2016 各 12 档（奖励组 30984-30995 复用，已确认全通用）")

# ActvScoreGroup 7231/7241：14 档，Reward 30970-30983 复用（纯 1211 货币）
p = T("ActvScore__ActvScoreGroup.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src3 = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 3 and ln.split("\t")[1] == "7211"]
assert len(src3) == 14, "积分组 7211 档数异常 %d" % len(src3)
have = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
new = []
for ao, cid, sg, rk, label in BANQ:
    assert sg not in have, "ActvScoreGroup 已存在 " + sg
    for k, r0 in enumerate(src3, 1):
        r = list(r0)
        r[0] = sg + "%02d" % k
        r[1] = sg
        if len(r) > 4:
            r[4] = "26周年庆-扭蛋庆功积分%s" % label
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvScoreGroup OK: 7231 / 7241 各 14 档（Reward 30970-30983 复用，纯 1211 货币）")

# ActvScoreMulti 新行
p = T("ActvScore__ActvScoreMulti.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i = find(lines, "7211")
assert i > 0, "克隆源 ActvScoreMulti 7211 缺失"
ins = []
for ao, cid, sg, rk, label in BANQ:
    assert find(lines, sg) == -1, "ActvScoreMulti 已存在 " + sg
    r = lines[i].split("\t")
    r[0] = sg
    r[1] = "26周年庆-扭蛋庆功积分%s" % label
    r[2] = cid
    r[6] = sg
    r[8] = rk
    ins.append("\t".join(r))
lines[i + 1:i + 1] = ins
write(p, lines + tail)
report.append("ActvScoreMulti OK: 7231(活动723) / 7241(活动724)，1 阶段 30 天，阶段榜 2015/2016")

# ============================================================
# 三、签到 ×2
# ============================================================
SIGN = [("101408", "1408", "62901", "62902", "180084", "月下定心", "W1 凌霜"),
        ("101409", "1409", "62903", "62904", "180087", "周年私誓", "W3 柳柳")]
# Reward：日常组（1226 钥匙 ×1）+ 第7天组（本期卡 + 1226）
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
have = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
rid = 16103500
new = []
for ao, cid, dg, d7g, card, cardname, label in SIGN:
    for g in (dg, d7g):
        assert g not in have, "Reward 组已存在 " + g
    rows_ = [(dg, "1226", "周年庆典钥匙", 1)]
    rows_ += [(d7g, card, cardname + "（纪念卡）", 1), (d7g, "1226", "周年庆典钥匙", 1)]
    for g, it, nm, num in rows_:
        new.append("\t".join([str(rid), g, "1", it, "%s-%s" % (label, nm), str(num),
                              "", "1", "10000", "", "", "", "", "", str(rid)]))
        rid += 1
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 签到组 62901-62904 共 %d 行（日常发 1226 钥匙 / 第7天加本期卡）" % len(new))

# ActvLogin 1408/1409：各 7 天
p = T("ActvLogin__ActvLogin.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src4 = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 8 and ln.split("\t")[1] == "1407"]
assert len(src4) == 7, "签到源 1407 天数异常 %d" % len(src4)
have = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
row = maxid(lines) + 1
new = []
for ao, cid, dg, d7g, card, cardname, label in SIGN:
    assert cid not in have, "ActvLogin 已存在 " + cid
    for day, r0 in enumerate(src4, 1):
        r = list(r0)
        r[0] = str(row); row += 1
        r[1] = cid
        r[4] = cardname if day == 7 else "周年庆典钥匙"      # 展示道具名
        r[7] = d7g if day == 7 else dg
        if len(r) > 9:
            r[9] = "26周年庆签到%s-第%d天%s" % (label, day, "(纪念卡)" if day == 7 else "")
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvLogin OK: 1408 / 1409 各 7 天（第 1-6 天共用日常组，第 7 天发本期卡）")

# ============================================================
# 四、AO 六行 + 庆功宴绑定行
# ============================================================
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
for ao in ("101033", "101034", "101035", "101036", "101408", "101409"):
    assert find(lines, ao) == -1, "AO 已存在 " + ao
i_gacha, i_banq, i_sign = find(lines, "101027"), find(lines, "101028"), find(lines, "101407")
assert i_gacha > 0 and i_banq > 0 and i_sign > 0, "克隆源 AO 缺失"
ins = []
for ao, cid, free_g, pay_g, label, rec in GACHA:                 # 扭蛋机
    r = lines[i_gacha].split("\t")
    r[0] = ao
    r[1] = "26周年庆-扭蛋机%s" % label
    r[2] = "周年扭蛋机"
    r[3] = "投入扭蛋币，转动周年扭蛋机赢取豪华奖励！"
    r[4] = cid
    r[7] = "0"
    r[13] = "40012"
    r[21] = "DK_img_Activity_anniv_gacha_icon"
    r[22] = "DK_img_Activity_anniversary_bg_2"
    r[31] = ""                                                    # 高级扭蛋券礼包链待过审
    r[38] = "148"
    r[44] = rec                                                   # 回收只 W4
    ins.append("\t".join(r))
for ao, cid, sg, rk, label in BANQ:                               # 庆功宴
    r = lines[i_banq].split("\t")
    r[0] = ao
    r[1] = "26周年庆-扭蛋庆功积分%s(扭蛋机代码关联做后台返利·不出UI·勿删)" % label
    r[2] = "周年庆功宴"
    r[3] = "全情投入周年庆典，赢取扭蛋币尽情抽奖！"
    r[4] = cid
    r[7] = "0"
    r[20] = rk
    r[21] = "DK_img_Activity_anniv_gacha_icon"
    r[22] = "DK_img_Activity_anniversary_bg_2"
    ins.append("\t".join(r))
for ao, cid, dg, d7g, card, cardname, label in SIGN:              # 签到
    r = lines[i_sign].split("\t")
    r[0] = ao
    r[1] = "26周年庆-签到%s(第7天发纪念卡)" % label
    r[2] = "周年签到"
    r[3] = "活动期间每日登录，连续签到 7 天赢取周年纪念卡！"
    r[4] = cid
    r[7] = "0"
    r[21] = "DK_img_Activity_anniv_checkin_icon"
    r[22] = "DK_img_Activity_anniversary_bg_2"
    r[33] = "1226"
    r[38] = "148"
    ins.append("\t".join(r))
lines[i_sign + 1:i_sign + 1] = ins
write(p, lines)
report.append("AO OK: 扭蛋 101033/101035 · 庆功 101034/101036 · 签到 101408/101409（全挂 hub 148 / TC=0）")

# 绑定行：庆功宴 ← 扭蛋机
p = T("ActvOnline__ActvGroupSchedule.tsv")
lines = read(p)
lines, tail = tail_split(lines)
have = {(ln.split("\t")[2], ln.split("\t")[4]) for ln in lines if len(ln.split("\t")) > 4}
row = maxid(lines) + 1
new = []
for (gao, _, _, _, glabel, _), (bao, _, _, _, blabel) in zip(GACHA, BANQ):
    assert (gao, bao) not in have
    new.append("\t".join([str(row), "1", gao, "26周年庆-扭蛋机%s" % glabel,
                          bao, "扭蛋庆功积分%s" % blabel, "0", "2", ""]))
    row += 1
lines.extend(new)
write(p, lines + tail)
report.append("ActvGroupSchedule OK: 101034←101033 / 101036←101035 → 庆功宴**不提单**")

print("== 周年庆 批次12（扭蛋×2 + 庆功×2 + 签到×2）完成 ==")
for x in report:
    print("  +", x)
print("""
提单口径：扭蛋机 ×2 提 2 单｜签到 ×2 提 2 单｜庆功宴 ×2 **不提**（绑扭蛋机、不出 UI）
⇒ 块A 提单累计 = 大富翁4 + 巡游BP2 + 珍宝集市2 + 外圈内圈1 + 福箱2 + 扭蛋2 + 签到2 = **15 单**
   （巡游集市4 / 拼图2 / 门票阶梯1 / 庆功宴2 都不提）

待补：
  - 扭蛋机入口图标 `DK_img_Activity_anniv_gacha_icon` / 签到 `DK_img_Activity_anniv_checkin_icon`（图未跑）
  - AO 101033/101035 的 c31（高级扭蛋券礼包链，马戏是 ChainPack 707）—— 待数值过审
  - 数值全部马戏 1:1（扭蛋奖池权重、庆功 14 档积分门槛 5000→400万、签到 7 天梯度），待过审
""")
