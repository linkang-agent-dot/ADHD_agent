# -*- coding: utf-8 -*-
"""周年庆 块B 批次8：拜访礼包（任务书 §三-14，W4 跟海盗主题）

克隆源 = 马戏 AO 105606 / ActvVisitPack 5607 / Pack 211046。

新 ID：
   AO 105607 / ActvVisitPack **5608** / StageReward 组 **8**（VisitPackReward 行 149-152）
   Pack **211142**（门头包 $99.99）/ Reward 组 **211142**（门头三件套 + 钻 + VIP）
   Reward 组 **2091**（每次拜访）/ **2092**（里程碑）
   RuleTips **16064**
   邀请函 Item 1229 + ItemObtain 100554 已在 batch1 建好

★★ 门头三件套 = **占位，非定稿**（用户 2026-08-24 拍板：「奖励道具配置先用马戏的，先别复用」）
   - 仓里**没有海盗主题门头三件套**（152001-152029 全扫过：马戏团/皇宫/橡木/樱花/自由意志/
     灵潮/海滨假日/深海波纹/团圆/圣诞/新春，无海盗），美术还没出。
   - 所以本批**照搬马戏那套樱花家具 152007/152008/152009 当占位**，
     但**另建 Reward 组 211142，不共用马戏的 211046** —— 海盗资源到了只改我这组，零风险不碰马戏。
   - 🔴 任务书原文：马戏那版樱花家具是「照抄春风品酒没换的已知错误」。**周年不能就这么上**，
     W4 上线前必须换成海盗主题。待换清单见文末，一条 `grep 樱花` 能扫全。

复用不克隆：TaskTypeID 333（被拜访次数）/ 里程碑门槛 10·20·30·50 次 / 每日 1 张邀请函 ×5 上限
★ 弹窗图铁律：Pack 的 MainBg(c30) 必须留空（由 prefab 写死），c19 永久售卖窗必须留空 —— 脚本带断言
★ ServerMergeShield 显式填 1（政策；别照抄源行，源行现在是空的，见台账 八）
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

# ★2026-08-25 RuleTips 让号 16047-16049 -> 16062-16064：新基线上 16047 已被 26世界杯占，
#   为保持三条连号，整组后移到 16062-16064（16061=块A 周年福箱，紧邻）。


I18N_ONLY = "--i18n-only" in sys.argv

# 门头三件套占位（= 马戏原样，待换海盗）
PLACEHOLDER_FURNITURE = {"152007": "樱花地板（地板）", "152008": "樱花浮雕（横梁）", "152009": "樱花墙纸（墙纸）"}
THEME_PLACEHOLDER = "樱花"          # 文案里同步用它，保证「配置发什么 = 文案说什么」始终自洽

if not I18N_ONLY:
    # ---- 1. Reward 组 2091（每次拜访）/ 2092（里程碑）/ 211142（门头包）----
    f = "Reward__Reward.tsv"
    lines = read(f)
    assert_absent(lines, ["2091", "2092", "211142"], "Reward组", col=1)
    seq = reward_seq(lines)
    assert 16103759 <= seq <= 16104999, "★Reward 行 id 越出块B 段位！当前 %d" % seq
    out = []
    rows, seq = clone_reward_group(lines, 2069, "2091", seq, MAP_KEY, "26周年-拜访-每次奖")
    out += rows
    rows, seq = clone_reward_group(lines, 2070, "2092", seq, MAP_KEY, "26周年-拜访-里程碑")
    out += rows
    # 门头包：家具**不换**（占位），只改备注标记
    rows, seq = clone_reward_group(lines, 211046, "211142", seq, None, None)
    fixed = []
    for r in rows:
        fl = r.split("\t")
        if fl[3] in PLACEHOLDER_FURNITURE:
            fl[4] = PLACEHOLDER_FURNITURE[fl[3]] + "【待换海盗】"
        fixed.append("\t".join(fl))
    out += fixed
    assert seq <= 16104999, "★Reward 行 id 写超块B 段位"
    append_block(f, lines, out)
    print("Reward OK: 2091(庆典券x1) / 2092(庆典券x5) / 211142(门头三件套【占位·待换海盗】+钻5万+VIP500)")

    # ---- 2. Pack 211142 ----
    f = "Pack__Pack.tsv"
    lines = read(f)
    assert_absent(lines, [211142], "Pack")
    r = list(lines[find_idx(lines, 211046)].split("\t"))
    r[0] = "211142"
    r[2] = "26周年庆-拜访门头礼包99.99"
    r[13] = "211142"
    r[35] = "周年庆典之约"
    assert not r[30], "★MainBg(c30) 非空，违反弹窗图铁律：" + r[30]
    assert not r[19], "★c19 永久售卖窗非空，活动窗外可买：" + r[19]
    lines.insert(find_idx(lines, 211046) + 1, "\t".join(r))
    write(f, lines)
    print("Pack OK: 211142（$99.99；MainBg 空 / 永久售卖窗空 双断言过）")

    # ---- 3. ActvVisitPack 5608 ----
    f = "ActvVisitPack__ActvVisitPack.tsv"
    lines = read(f)
    assert_absent(lines, [5608], "VisitPack")
    r = list(lines[find_idx(lines, 5607)].split("\t"))
    r[0] = "5608"
    r[1] = "26周年庆-周年之约"
    r[2] = "211142"        # PackID
    r[3] = "8"             # StageReward 组
    r[4] = IT_INVIT        # InvationItem = 1229 周年邀请函
    r[6] = "2091"          # InvationReward = 每次拜访奖
    r[7] = ("活动期间，每天可领取一份<color=#5C9729>周年邀请函</color>。"
            "拜访拥有<color=#5C9729>%s</color>门头装扮的酒馆，可获得额外奖励！" % THEME_PLACEHOLDER)
    r[8] = "DK_img_Activity_anniv_visit_pack"
    lines.insert(find_idx(lines, 5607) + 1, "\t".join(r))
    write(f, lines)
    print("VisitPack OK: 5608（邀请函1229 / 每日1张上限5 / 每次奖2091）")

    # ---- 4. ActvVisitPackReward 组 8（行 149-152）----
    f = "ActvVisitPack__ActvVisitPackReward.tsv"
    lines = read(f)
    assert_absent(lines, [149, 150, 151, 152], "VisitPackReward")
    rows = []
    for n, src in enumerate((145, 146, 147, 148)):
        r = list(lines[find_idx(lines, src)].split("\t"))
        r[0] = str(149 + n)
        r[1] = "8"
        r[5] = "2092"
        rows.append("\t".join(r))
    anchor = find_idx(lines, 148)
    lines[anchor + 1:anchor + 1] = rows
    write(f, lines)
    print("VisitPackReward OK: 组8 行149-152（被拜访 10/20/30/50 次 → 2092）")

    # ---- 5. RuleTips 16064 ----
    f = "RuleTips__RuleTips.tsv"
    lines = read(f)
    assert_absent(lines, [16064], "RuleTips")
    r = list(lines[find_idx(lines, 16045)].split("\t"))
    r[0] = "16064"
    for j in range(1, len(r)):
        if r[j]:
            r[j] = r[j].replace("马戏", "周年")
    lines.insert(find_idx(lines, 16063) + 1, "\t".join(r))
    write(f, lines)
    print("RuleTips OK: 16064")

    # ---- 6. AO 105607 ----
    f = "ActvOnline__ActvOnline.tsv"
    lines = read(f)
    assert_absent(lines, [105607], "AO")
    r = list(lines[find_idx(lines, 105606)].split("\t"))
    r[0] = "105607"
    r[1] = "26周年庆-周年庆典之约(拜访)"
    r[2] = "周年庆典之约"
    r[3] = "领取周年邀请函拜访酒馆，赢取珍稀奖励！"
    r[4] = "5608"
    r[13] = "16064"
    r[17] = "101109"
    r[21] = "DK_img_Activity_anniv_visit_icon"
    r[22] = "DK_img_Activity_anniv_visit_bg"
    r[33] = IT_KEY + "|1057"        # c33 展示道具（对位马戏 1209|1057）
    r[38] = GROUP
    r[43] = "1"                     # ★政策 shield=1
    lines.insert(find_idx(lines, 105606) + 1, "\t".join(r))
    write(f, lines)
    print("AO OK: 105607（CID5608 / RT16064 / c33=%s|1057 / grp=%s / shield=1 / MailID=101109）" % (IT_KEY, GROUP))

# ---- 7. i18n ----（支持 --i18n-only 单独补跑：tsv 已写但 i18n 崩掉时用）
t = I18n()
t.add("TXT_ActvOnline_ActvName_105607",
      ["周年庆典之约", "Anniversary Rendezvous", "Cita de Aniversario", "Rendez-vous d'Anniversaire",
       "Janji Anniversary", "Jubiläums-Rendezvous", "주년 축제의 약속", "週年慶典之約",
       "Юбилейное свидание", "Ювілейне побачення", "アニバーサリーの約束",
       "Appuntamento dell'Anniversario", "Rocznicowe Spotkanie", "Encontro de Aniversário",
       "Yıl Dönümü Buluşması", "นัดพบครบรอบ"])
t.add2("TXT_ActvOnline_ActvDesc_105607", "领取周年邀请函拜访酒馆，赢取珍稀奖励！",
       "Claim Anniversary Invitations to visit taverns and win rare rewards!")
t.add("TXT_RuleTips_Title_16064", t.langs_of("TXT_ActvOnline_ActvName_105607"))
t.add2("TXT_RuleTips_Content_16064",
       "活动期间，每天可领取一份【周年邀请函】。拜访拥有【%s】门头装扮的酒馆可兑换额外奖励；"
       "累计被拜访次数达到指定值，还可领取里程碑奖励！" % THEME_PLACEHOLDER,
       "During the event, claim one [Anniversary Invitation] daily. Visit taverns decorated with the "
       "[Cherry Blossom] entrance to exchange for extra rewards. Reach visit milestones to claim milestone rewards!")
t.add("TXT_Pack_Name_211142", t.langs_of("TXT_Pack_Name_211046") or
      ["周年庆典礼包", "Anniversary Festival Pack"] + [""] * 14)
t.flush()

# ---- 8. 收工断言 ----
RR = read("Reward__Reward.tsv")
def grp(g):
    return [ln.split("\t") for ln in RR if len(ln.split("\t")) > 5 and ln.split("\t")[1] == g]
assert len(grp("2091")) == 1 and grp("2091")[0][3] == IT_KEY, "每次拜访奖不对"
assert len(grp("2092")) == 1 and grp("2092")[0][3] == IT_KEY, "里程碑奖不对"
head = grp("211142")
assert len(head) == 5, "门头包内容行数不对: %d" % len(head)
furn = sorted(r[3] for r in head if r[3] in PLACEHOLDER_FURNITURE)
assert furn == ["152007", "152008", "152009"], "门头三件套缺失: %s" % furn
old = [r[3] for r in head + grp("2091") + grp("2092") if r[3] in ("1207", "1209", "1210", "1213")]
assert not old, "仍有马戏道具残留: %s" % old
print("断言 · 每次/里程碑奖已换庆典券 ✓ · 门头三件套齐 3 件 ✓ · 零马戏货币残留 ✓")

AO = read("ActvOnline__ActvOnline.tsv")
row = [ln.split("\t") for ln in AO if ln.split("\t")[0] == "105607"][0]
assert row[43] == "1" and row[17] == "101109", "shield/MailID 未按政策填"
print("断言 · shield=1 + MailID=101109 ✓")

print("""
🔴 W4 上线前必须换的（海盗资源到了改这 4 处，一条 `grep 樱花` 能全扫出来）：
   1. Reward 组 211142 的三行家具 152007/152008/152009 → 海盗三件套（新 Item）
   2. ActvVisitPack 5608 的 DailyRewardDesc（col7）里的「樱花」
   3. i18n TXT_RuleTips_Content_16064 里的「樱花 / Cherry Blossom」
   4. Item 1229 周年邀请函的 Desc（batch1 建的，现写的是【海盗高帆】—— 与占位不一致，
      要么随家具一起改成最终态，要么先统一成【樱花】；见台账 十一）
""")
print("ALL DONE batch8")
