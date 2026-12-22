# -*- coding: utf-8 -*-
"""周年庆 块B 批次3：每日礼包（进度礼包）×2 期（任务书 §三-13）

  W1 期  AO 102995 / CID 3004 / TC 160102 / Pack 800015-019 / Reward 40521(日包) 40621(买全终奖)
  W3 期  AO 102996 / CID 3005 / TC 160103 / Pack 800020-024 / Reward 40522        40622

数值：照马戏 102994 1:1（$4.99×5，日包=罗盘10+钥匙20+钻2500+VIP25，终奖=钥匙100）；只换 1209→1226。
★ MailID=101109 必填（X3NEW-1829「终奖无人领」事故口径，Type29 到期未领走邮件补发）。
★ ActvType=29 固定 7 天一期，TC TriggerType=5 触发式，别改 Duration。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *

PERIODS = (
    # (AO, CID, TC, pack_base, rw_day, rw_final, 期名, 中文备注)
    ("102995", "3004", "160102", 800015, "40521", "40621", "W1", "26周年庆-每日礼包W1"),
    ("102996", "3005", "160103", 800020, "40522", "40622", "W3", "26周年庆-每日礼包W3"),
)

# ---- 1. Reward 40521/40621 + 40522/40622 ----
f = "Reward__Reward.tsv"
lines = read(f)
assert_absent(lines, [p[4] for p in PERIODS] + [p[5] for p in PERIODS], "Reward组", col=1)
seq = reward_seq(lines)
out = []
for _, _, _, _, rd, rf, tag, note in PERIODS:
    rows, seq = clone_reward_group(lines, 40520, rd, seq, MAP_KEY, note)
    out += rows
    rows, seq = clone_reward_group(lines, 40620, rf, seq, MAP_KEY, note + "-买全终奖")
    out += rows
append_block(f, lines, out)
print("Reward OK: 40521/40621 + 40522/40622 共%d行 seq..%d" % (len(out), seq - 1))

# ---- 2. TimeCycle 160102 / 160103 ----
f = "TimeCycle__TimeCycle.tsv"
lines = read(f)
assert_absent(lines, [160102, 160103], "TC")
rows = []
for _, _, tc, _, _, _, _, _ in PERIODS:
    r = list(lines[find_idx(lines, 160101)].split("\t"))
    r[0] = tc
    rows.append("\t".join(r))
anchor = find_idx(lines, 160101)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("TC OK: 160102 / 160103 (TrigT=5 触发式 / 6d23h59m59s，type29 合法)")

# ---- 3. Pack 800015-024 ----
f = "Pack__Pack.tsv"
lines = read(f)
assert_absent(lines, list(range(800015, 800025)), "Pack")
rows = []
for _, _, _, base, rd, _, tag, _ in PERIODS:
    for i in range(5):
        r = list(lines[find_idx(lines, 800010 + i)].split("\t"))
        r[0] = str(base + i)
        r[2] = "周年每日礼包%s-第%d日" % (tag, i + 1)
        r[13] = rd                      # Content = 本期日包奖励组
        if len(r) > 35 and r[35]:
            r[35] = "周年每日礼包"      # c35 主数据名（dim.iap 用，纯中文）
        rows.append("\t".join(r))
anchor = find_idx(lines, 800014)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("Pack OK: 800015-024 ($4.99 ×10)")

# ---- 4. ActvPack 3004 / 3005 ----
f = "ActvPack__ActvPack.tsv"
lines = read(f)
assert_absent(lines, [3004, 3005], "ActvPack")
rows = []
for _, cid, _, base, _, rf, _, _ in PERIODS:
    r = list(lines[find_idx(lines, 3003)].split("\t"))
    r[0] = cid
    r[2] = "|".join(str(base + i) for i in range(5))
    r[3] = rf
    rows.append("\t".join(r))
anchor = find_idx(lines, 3003)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("ActvPack OK: 3004 / 3005 (5包 + Final)")

# ---- 5. AO 102995 / 102996 ----
f = "ActvOnline__ActvOnline.tsv"
lines = read(f)
assert_absent(lines, [102995, 102996], "AO")
rows = []
for ao, cid, tc, _, _, _, tag, note in PERIODS:
    r = list(lines[find_idx(lines, 102994)].split("\t"))
    r[0] = ao
    r[1] = note
    r[2] = "周年每日礼包"
    r[3] = "购买每日礼包，集齐全部即可获得海量周年庆典券与丰厚奖励！"
    r[4] = cid
    r[7] = tc
    r[17] = "101109"        # ★MailID 必填
    r[21] = "DK_img_Activity_anniv_schedule_icon"
    r[22] = "DK_img_Activity_anniv_schedule_bg"
    r[38] = GROUP
    r[43] = "1"          # ★政策：节日活动一律 shield=1。**必须显式写**，不能沿克隆源行——
                         #  源行现在是空的（台账 八：137 行 shield 政策回归未修）。
    rows.append("\t".join(r))
anchor = find_idx(lines, 102994)
lines[anchor + 1:anchor + 1] = rows
write(f, lines)
print("AO OK: 102995(W1) / 102996(W3)，MailID=101109 已配")

# ---- 6. i18n ----
t = I18n()
name16 = ["周年每日礼包", "Anniversary Daily Pack", "Paquete Diario de Aniversario", "Pack Quotidien d'Anniversaire",
          "Paket Harian Anniversary", "Tägliches Jubiläumspaket", "주년 일일 패키지", "週年每日禮包",
          "Юбилейный ежедневный набор", "Ювілейний щоденний набір", "アニバーサリーデイリーパック",
          "Pacchetto Giornaliero dell'Anniversario", "Rocznicowy Pakiet Dzienny", "Pacote Diário de Aniversário",
          "Yıl Dönümü Günlük Paketi", "แพ็คประจำวันครบรอบ"]
for ao in ("102995", "102996"):
    t.add("TXT_ActvOnline_ActvName_" + ao, name16)
    t.add2("TXT_ActvOnline_ActvDesc_" + ao,
           "周年庆典期间每日超值礼包，买满5日更有豪华大奖！",
           "Daily value packs during the Anniversary. Purchase all 5 days for a luxurious grand prize!")
t.add("TXT_Pack_Name_800015", name16)
for pid in list(range(800016, 800025)):
    t.add("TXT_Pack_Name_%d" % pid, name16)
t.flush()
print("ALL DONE batch3")
