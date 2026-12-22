# -*- coding: utf-8 -*-
"""周年庆 块B 批次5：酒馆积分赛（跨服，任务书 §三-17，D0–D9）
   ＋ 顺带把 ActvGroup 148 的边框/页签换成周年真件（见 §0）

克隆源 = 马戏 AO 10071705 / ScoreID 720。

新 ID（全部现查空闲后写入）：
   AO 10071706 / ContentID **722**
   ActvScoreMulti 7221-7227（7 阶段）
   ActvScoreGroup 72211-72274（7 阶段 × 4 档 = 28 行）
   Reward 786056-786059（阶段积分奖 4 档）

⚠️ **ContentID 不能顺延到 721** —— 721 已被 AO 101028「26马戏节-扭蛋庆功积分」占用
   （那行是扭蛋机 101027 的后台返利关联行，任务书 §A2-9 标注「绑定·勿删·不提单」）。
   所以跳到 722。这正是任务书 §四-3「ID 段位必须现查空闲，禁抄旧档案」那条。

★ 硬约束：7 个阶段的 StageDuration 之和必须 == 活动时长，否则导表报错。
   马戏 = 1+1+2+1+2+1+2 = 10 天，周年排期也是 D0–D9 共 10 天 → 原样照抄，脚本末尾有断言。

复用不克隆（都是通用件，非节日专属）：
   - TaskID 串（1801|301|...）＝通用任务池
   - ScoreMulti.RankID 601-607＝通用阶段榜；AO.RankID 131＝通用总榜（元旦/深海/马戏都用它）
   - RuleTips 1015＝通用积分赛规则，正文零节日词、零道具名（已逐条核过），符合
     must-check「RuleTips 禁共用」的例外（那条禁的是带源活动语义的文案）

★ MailID：马戏 10071705 / 深海 10071704 / 元旦 10071701 **全是空的**——历代都漏。
   本行补 101109（阶段榜奖励走邮件发放，MailID 空 = 服务端静默吞，
   见 feedback_x3_actv_mailid_check）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

CID = "722"
SM = [str(7221 + i) for i in range(7)]          # ActvScoreMulti 行 id ＝ ScoreGroup 值
RWD = [str(786056 + i) for i in range(4)]       # 4 个档位奖励组

# ---- 0. ActvGroup 148：边框/页签/mask 换成周年真件（ActvGroup 114「周年盛宴」整套）----
#     114 是**去年周年庆自己的**美术，Display/Path 双注册已核全绿，不是马戏残留 → 直接用，省 5 张图。
#     HUD 入口图标仍保留新 DK（那是本届 identity，二周年/海盗主题，必须新出）。
f = "ActvOnline__ActvGroup.tsv"
lines = read(f)
i = find_idx(lines, 148)
r = list(lines[i].split("\t"))
assert r[3] == "DK_img_Activity_anniv_hud_icon", "148 入口图标被改过，先确认: " + r[3]
src = list(lines[find_idx(lines, 114)].split("\t"))
for col in (5, 6, 7, 8, 9, 10):                 # TopFrame/BottomFrame/ExitBtn/LightTab/DarkTab/BgMask
    r[col] = src[col]
lines[i] = "\t".join(r)
write(f, lines)
print("ActvGroup 148 OK: 边框/页签/退出键/mask ← ActvGroup 114 周年真件（入口图标仍为待出新 DK）")

# ---- 1. Reward 786056-059（克隆马戏 786045-048，1209→1226）----
f = "Reward__Reward.tsv"
lines = read(f)
assert_absent(lines, RWD, "Reward组", col=1)
seq = reward_seq(lines)
out = []
for i in range(4):
    rows, seq = clone_reward_group(lines, 786045 + i, RWD[i], seq, MAP_KEY, "26周年-酒馆-阶段积分奖")
    out += rows
append_block(f, lines, out)
print("Reward OK: 786056-059（庆典券 x1/2/3/4）共%d行 seq..%d" % (len(out), seq - 1))

# ---- 2. ActvScoreMulti 7221-7227 ----
f = "ActvScore__ActvScoreMulti.tsv"
lines = read(f)
assert_absent(lines, SM, "ScoreMulti")
assert_absent(lines, [CID], "ScoreMulti ContentID", col=2)
rows = []
for i in range(7):
    r = list(lines[find_idx(lines, 7201 + i)].split("\t"))
    r[0] = SM[i]
    r[1] = "26周年庆-跨服酒馆"
    r[2] = CID
    r[6] = SM[i]          # ScoreGroup
    rows.append("\t".join(r))
anchor = find_idx(lines, 7211)          # 插在扭蛋庆功那行后面，保持 72xx 段连续
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("ScoreMulti OK: 7221-7227 (CID%s，阶段时长/任务串/榜 601-607 全照马戏)" % CID)

# ---- 3. ActvScoreGroup 72211-72274 ----
f = "ActvScore__ActvScoreGroup.tsv"
lines = read(f)
new_ids = ["722%d%d" % (s + 1, d + 1) for s in range(7) for d in range(4)]
assert_absent(lines, new_ids, "ScoreGroup")
rows = []
for s in range(7):
    for d in range(4):
        r = list(lines[find_idx(lines, "72%d%d" % (s + 1, d + 1))].split("\t"))
        r[0] = "722%d%d" % (s + 1, d + 1)
        r[1] = SM[s]
        r[3] = RWD[d]
        r[4] = "26周年庆-跨服酒馆-阶段%d" % (s + 1)
        rows.append("\t".join(r))
anchor = find_idx(lines, 7274)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("ScoreGroup OK: 72211-72274 共%d行（AimScore 门槛照马戏原样）" % len(rows))

# ---- 4. AO 10071706 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [10071706], "AO")
r = list(lines[find_idx(lines, 10071705)].split("\t"))
r[0] = "10071706"
r[1] = "26周年庆-周年酒馆"
r[2] = "周年酒馆"
r[3] = "参与周年庆典活动，为你的酒馆赢得声誉！"
r[4] = CID
r[17] = "101109"                                   # ★历代都空，此处补
r[21] = "DK_img_Activity_anniv_tavern_icon"
r[22] = "DK_img_Activity_anniv_tavern_bg"
r[33] = IT_KEY + "|" + IT_MEDAL                    # c33 展示道具（头号复发坑）
r[38] = GROUP
r[43] = "1"          # ★政策：节日活动一律 shield=1。**必须显式写**，不能沿克隆源行——
                     #  源行现在是空的（台账 八：137 行 shield 政策回归未修）。
lines.insert(find_idx(lines, 10071705) + 1, "\t".join(r))
write(f, lines)
print("AO OK: 10071706 (CID%s / 跨服 / RankID131 沿用 / MailID=101109 已补)" % CID)

# ---- 5. i18n ----
t = I18n()
t.add("TXT_ActvOnline_ActvName_10071706",
      ["周年酒馆", "Anniversary Tavern", "Taberna de Aniversario", "Taverne d'Anniversaire",
       "Kedai Anniversary", "Jubiläumstaverne", "주년 주점", "週年酒館",
       "Юбилейная таверна", "Ювілейна таверна", "アニバーサリー酒場",
       "Taverna dell'Anniversario", "Rocznicowa Tawerna", "Taverna de Aniversário",
       "Yıl Dönümü Tavernası", "โรงเตี๊ยมครบรอบ"])
t.add2("TXT_ActvOnline_ActvDesc_10071706", "参与周年庆典活动，为你的酒馆赢得声誉！",
       "Join Anniversary events to win fame for your tavern!")
t.flush()

# ---- 6. 收工断言 ----
SMR = read("ActvScore__ActvScoreMulti.tsv")
dur = []
for ln in SMR:
    fl = ln.split("\t")
    if len(fl) > 5 and fl[0] in SM:
        dur.append(int(fl[5]))
assert len(dur) == 7, "阶段数不对: %d" % len(dur)
assert sum(dur) == 10, "★阶段时长和 = %d ≠ 10 天，导表会报错！明细 %s" % (sum(dur), dur)
print("断言 · 阶段时长 %s，和 = %d 天 ✓（D0–D9）" % ("+".join(map(str, dur)), sum(dur)))

SGR = read("ActvScore__ActvScoreGroup.tsv")
cnt = sum(1 for ln in SGR if ln.split("\t")[0].startswith("722") and len(ln.split("\t")[0]) == 5)
assert cnt == 28, "ScoreGroup 行数不对: %d" % cnt
RR = read("Reward__Reward.tsv")
old = [ln.split("\t")[3] for ln in RR
       if len(ln.split("\t")) > 3 and ln.split("\t")[1] in RWD and ln.split("\t")[3] in ("1207", "1209", "1210")]
assert not old, "阶段奖仍有马戏道具残留: %s" % old
print("断言 · ScoreGroup 28 行 ✓ · 阶段奖零马戏道具残留 ✓")
print("ALL DONE batch5")
