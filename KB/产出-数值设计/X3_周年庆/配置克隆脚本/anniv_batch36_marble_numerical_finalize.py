# -*- coding: utf-8 -*-
"""周年庆庆典弹弹乐：礼包、福利关、累充、商店、排行榜最终数值。

用户口径（2026-08-31）：
  - 弹珠锚点 = 4.99 美元 / 10 颗 = 0.5 美元/颗。
  - 福利关按实机输出 87.98 高级券/超级弹珠，约 20 美元触发一次。
  - 高级商店不放养成；航迹从高级兑换移除，改为本服榜前 50 永久奖励。
  - 跨服榜前 50 给黑帆掠夺者船只皮肤。
  - 普通商店限量项按约 1x（纪念卡例外、首批英雄信物 2x），不限量回收约 0.2x。

只改 TSV，不碰 xlsx。脚本依赖 anniv_common 的行级安全写法与 LF 保真。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anniv_common import *


def row_by_id(lines, rid, col=0):
    return lines[find_idx(lines, rid, col)].split("\t")


def append_rows_preserve_tail(lines, rows):
    tail = lines.pop() if lines and lines[-1] == "" else None
    lines.extend(rows)
    if tail is not None:
        lines.append(tail)


# ---------------------------------------------------------------------------
# 1) 连锁礼包：付费档 4.99/9.99/19.99/49.99/99.99 = 10/20/40/100/200 颗；
#    免费档按旧量砍半并向上取整 = 1/3/5/10/25/50。
# ---------------------------------------------------------------------------
reward_file = "Reward__Reward.tsv"
reward_lines = read(reward_file)
marble_by_group = {
    "231601": "1", "231602": "10", "231603": "3", "231604": "20",
    "231605": "5", "231606": "40", "231607": "10", "231608": "100",
    "231609": "25", "231610": "200", "231611": "50",
}
for group_id, amount in marble_by_group.items():
    hits = []
    for i, ln in enumerate(reward_lines):
        f = ln.split("\t")
        if len(f) > 5 and f[1] == group_id and f[3] == "1214":
            hits.append(i)
    assert len(hits) == 1, "礼包组%s 的庆典弹珠行数量异常: %s" % (group_id, hits)
    f = reward_lines[hits[0]].split("\t")
    f[5] = amount
    reward_lines[hits[0]] = "\t".join(f)


# ---------------------------------------------------------------------------
# 2) 排行榜：跨服榜前50=黑帆掠夺者， 本服榜前50=黑帆航迹。
#    新外显放 DisplayOrder=1，原材料顺延到 2~6；51~100 不给外显。
# ---------------------------------------------------------------------------
rank_cosmetics = {
    "2075": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第1名"),
    "2076": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第2名"),
    "2077": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第3名"),
    "2078": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第4-5名"),
    "2079": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第6-10名"),
    "2080": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第11-20名"),
    "2081": ("15165", "黑帆掠夺者（永久）", "庆典弹弹乐-跨服排名奖励 第21-50名"),
    "2083": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第1名"),
    "2084": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第2名"),
    "2085": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第3名"),
    "2086": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第4-5名"),
    "2087": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第6-10名"),
    "2088": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第11-20名"),
    "2089": ("15170", "黑帆航迹（永久）", "庆典弹弹乐-本服排名奖励 第21-50名"),
}
for group_id in rank_cosmetics:
    assert not any(
        len(f := ln.split("\t")) > 3 and f[1] == group_id and f[3] in ("15165", "15170")
        for ln in reward_lines
    ), "排行榜组%s 已有黑帆外显，拒绝重复追加" % group_id

rank_group_order = [str(x) for x in range(2075, 2091)]
material_by_group = {}
for group_id in rank_group_order:
    rows = [ln.split("\t") for ln in reward_lines
            if len(ln.split("\t")) > 14 and ln.split("\t")[1] == group_id]
    assert len(rows) == 5, "排行榜组%s 原材料行数应为5，实际%s" % (group_id, len(rows))
    material_by_group[group_id] = sorted(rows, key=lambda x: int(x[14]))

# reward_def.py 强制同一 RewardID 组内的行 ID 连续。不能把外显单独追加到表尾；
# 必须把 16 个排行榜组整体搬到新的连续块，再按组写 6/5 行。
cosmetic_template = list(material_by_group["2075"][0])
reward_lines = [
    ln for ln in reward_lines
    if not (len(ln.split("\t")) > 1 and ln.split("\t")[1] in rank_group_order)
]
seq = reward_seq(reward_lines)
new_rank_rows = []
for group_id in rank_group_order:
    has_cosmetic = group_id in rank_cosmetics
    if has_cosmetic:
        item_id, item_name, note = rank_cosmetics[group_id]
        r = list(cosmetic_template)
        r[0] = str(seq)
        r[1] = group_id
        r[3] = item_id
        r[4] = item_name
        r[5] = "1"
        r[6] = ""
        r[7] = "1"
        r[8] = "10000"
        r[11] = note
        r[12] = ""
        r[13] = ""
        r[14] = "1"
        new_rank_rows.append("\t".join(r))
        seq += 1
    for material in material_by_group[group_id]:
        r = list(material)
        r[0] = str(seq)
        if has_cosmetic:
            r[14] = str(int(r[14]) + 1)
        new_rank_rows.append("\t".join(r))
        seq += 1


# ---------------------------------------------------------------------------
# 3) 弹珠专属累充：$5/$10/$20/$50/$100/$200，累计总返珠 5/10/20/50/100/200。
#    只认庆典弹弹乐 5 个 IAP 档；同时把它们补进周年三条通用累充白名单。
# ---------------------------------------------------------------------------
AO_ID = "101039"
CID = "8502"
TASK_IDS = ["850211", "850212", "850213", "850214", "850215", "850216"]
RWD_GROUPS = ["850250", "850251", "850252", "850253", "850254", "850255"]
PAID_PACKS = ["231602", "231604", "231606", "231608", "231610"]

assert_absent(reward_lines, RWD_GROUPS, "弹弹乐累充 Reward 组", col=1)
incremental_balls = [5, 5, 10, 30, 50, 100]
new_cumulative_rows = []
template = row_by_id(reward_lines, "16010001")
for group_id, amount in zip(RWD_GROUPS, incremental_balls):
    r = list(template)
    r[0] = str(seq)
    r[1] = group_id
    r[3] = "1214"
    r[4] = "庆典弹珠"
    r[5] = str(amount)
    r[6] = ""
    r[7] = "1"
    r[8] = "10000"
    r[11] = "庆典弹弹乐-专属累充"
    r[12] = ""
    r[13] = ""
    r[14] = "1"
    new_cumulative_rows.append("\t".join(r))
    seq += 1

append_rows_preserve_tail(reward_lines, new_rank_rows + new_cumulative_rows)
write(reward_file, reward_lines)
print("Reward OK: 礼包弹珠量11档 + 排行榜外显14组 + 弹弹乐累充6组")


# ActvTask
task_file = "ActvTask__ActvTask.tsv"
task_lines = read(task_file)
assert_absent(task_lines, TASK_IDS, "弹弹乐累充任务")
thresholds = [500, 1000, 2000, 5000, 10000, 20000]
task_template = row_by_id(task_lines, "60111")
new_tasks = []
for idx, (task_id, threshold, group_id) in enumerate(zip(TASK_IDS, thresholds, RWD_GROUPS), 1):
    r = list(task_template)
    r[0] = task_id
    r[2] = CID
    r[3] = "902"
    r[4] = str(threshold)
    r[5] = CID
    r[6] = ""
    r[7] = "1"
    r[8] = group_id
    r[9] = ""
    r[10] = str(7 - idx)
    new_tasks.append("\t".join(r))
append_rows_preserve_tail(task_lines, new_tasks)
write(task_file, task_lines)
print("ActvTask OK: 5/10/20/50/100/200美元六档，TaskType902 / ContentID8502")


# RuleTips 40013
rule_file = "RuleTips__RuleTips.tsv"
rule_lines = read(rule_file)
assert_absent(rule_lines, ["40013"], "RuleTips")
r = list(row_by_id(rule_lines, "16062"))
r[0] = "40013"
r[1] = ""
r[2] = "弹弹乐累充"
r[3] = "活动期间，购买【庆典弹弹乐】连锁礼包可累计充值积分，达到指定积分即可领取庆典弹珠。"
append_rows_preserve_tail(rule_lines, ["\t".join(r)])
write(rule_file, rule_lines)


# ActvOnline 101039；绑定主活动后跟随同窗开启。
ao_file = "ActvOnline__ActvOnline.tsv"
ao_lines = read(ao_file)
assert_absent(ao_lines, [AO_ID], "ActvOnline")
r = list(row_by_id(ao_lines, "100601"))
r[0] = AO_ID
r[1] = "26周年庆-弹弹乐专属累充(绑定101030)"
r[2] = "弹弹乐累充"
r[3] = "累计充值领取庆典弹珠！"
r[4] = CID
r[7] = "0"
r[13] = "40013"
r[31] = ""
r[33] = "1214"
r[35] = "990"
r[38] = "148"
r[39] = ""
r[43] = "1"
r[46] = "1"
r[49] = "|".join(PAID_PACKS)
append_rows_preserve_tail(ao_lines, ["\t".join(r)])

# 周年三条通用累充也必须计入新 IAP 包。
for ao_id in ("100601", "100602", "100604"):
    i = find_idx(ao_lines, ao_id)
    f = ao_lines[i].split("\t")
    ids = [x for x in f[49].split("|") if x]
    for pack_id in PAID_PACKS:
        if pack_id not in ids:
            ids.append(pack_id)
    f[49] = "|".join(ids)
    ao_lines[i] = "\t".join(f)
write(ao_file, ao_lines)
print("ActvOnline OK: 新增101039；100601/100602/100604 补入5个弹弹乐IAP包")


# ActvGroupSchedule 10729：主弹弹乐 101030 → 子累充 101039，同起同止。
schedule_file = "ActvOnline__ActvGroupSchedule.tsv"
schedule_lines = read(schedule_file)
assert_absent(schedule_lines, ["10729"], "ActvGroupSchedule")
assert not any(
    len(f := ln.split("\t")) > 4 and f[2] == "101030" and f[4] == AO_ID
    for ln in schedule_lines
), "101030→101039 绑定已存在"
r = list(row_by_id(schedule_lines, "10728"))
r[0] = "10729"
r[1] = "1"
r[2] = "101030"
r[3] = "26周年庆-庆典弹弹乐"
r[4] = AO_ID
r[5] = "弹弹乐累充"
r[6] = "0"
r[7] = "2"
r[8] = ""
append_rows_preserve_tail(schedule_lines, ["\t".join(r)])
write(schedule_file, schedule_lines)
print("ActvGroupSchedule OK: 101030→101039 同起同止")


# ---------------------------------------------------------------------------
# 4) 福利关约 20 美元触发一次：按普通关各口实机/标定概率反推 CaveTargets。
# ---------------------------------------------------------------------------
marble_file = "ActvMarble__ActvMarble.tsv"
marble_lines = read(marble_file)
i = find_idx(marble_lines, "8501")
f = marble_lines[i].split("\t")
assert f[12] == "0,1,2,3,4,5,6", "CaveSlots 非预期"
f[13] = "39,45,6,6,15,36,40"
marble_lines[i] = "\t".join(f)
write(marble_file, marble_lines)
print("ActvMarble OK: CaveTargets=39,45,6,6,15,36,40（均值约70.30球/福利关）")

# 高级券整体缩尺 10 倍：只缩展示量级，概率与兑换ROI不变。
marble_reward_file = "ActvMarble__ActvMarbleReward.tsv"
marble_reward_lines = read(marble_reward_file)
welfare_rewards = {
    "8501301": "5", "8501302": "7", "8501303": "10", "8501304": "20",
    "8501305": "10", "8501306": "7", "8501307": "5",
}
for reward_id, amount in welfare_rewards.items():
    i = find_idx(marble_reward_lines, reward_id)
    f = marble_reward_lines[i].split("\t")
    assert f[1] == "85013" and f[3] == "1218", "福利关奖励行异常: %s" % reward_id
    f[4] = amount
    marble_reward_lines[i] = "\t".join(f)
write(marble_reward_file, marble_reward_lines)
print("ActvMarbleReward OK: 福利关高级券投放整体除以10")


# ---------------------------------------------------------------------------
# 5) 商店。高级商店明确不放航迹：15170 只在本服榜。
# ---------------------------------------------------------------------------
shop_file = "Shop__ShopItemCfg.tsv"
shop_lines = read(shop_file)
shop_specs = [
    # id, shop, note, sort, item, qty, price, consume, buymax, limit, original, discount
    ("1661001", "1661", "弹弹乐-周年私誓纪念卡", 12, "180087", 1, 1500, "1215", 1, 1, "", ""),
    ("1661002", "1661", "弹弹乐-万能传奇信物首批五折", 11, "52003", 1, 685, "1215", 5, 5, "1370", "-50%"),
    ("1661003", "1661", "弹弹乐-传奇英雄装备宝箱", 10, "166004", 1, 9570, "1215", 3, 3, "", ""),
    ("1661004", "1661", "弹弹乐-诅咒的龙骸", 9, "160110", 1, 6835, "1215", 10, 10, "", ""),
    ("1661005", "1661", "弹弹乐-通用技能碎片", 8, "55000", 1, 2735, "1215", 20, 20, "", ""),
    ("1661006", "1661", "弹弹乐-万能传奇信物", 7, "52003", 1, 1370, "1215", 20, 20, "", ""),
    ("1661007", "1661", "弹弹乐-神秘金属", 6, "55101", 1, 165, "1215", 50, 50, "", ""),
    ("1661008", "1661", "弹弹乐-传奇技能书", 5, "19003", 1, 275, "1215", 100, 100, "", ""),
    ("1661009", "1661", "弹弹乐-高级木板", 4, "55100", 1, 82, "1215", 300, 300, "", ""),
    ("1661010", "1661", "弹弹乐-30分钟通用加速不限量", 3, "11003", 1, 550, "1215", 999999, "", "", ""),
    ("1661011", "1661", "弹弹乐-硬木板1000不限量", 2, "1015", 1000, 41, "1215", 999999, "", "", ""),
    ("1661012", "1661", "弹弹乐-冒险阅历1000不限量", 1, "1008", 1000, 41, "1215", 999999, "", "", ""),
    ("1662001", "1662", "弹弹乐-星辉蛋糕城永久", 6, "81157", 1, 2500, "1218", 1, 1, "", ""),
    ("1662002", "1662", "弹弹乐-周年庆典主城永久返场", 5, "81111", 1, 2500, "1218", 1, 1, "", ""),
    ("1662003", "1662", "弹弹乐-弹珠造型路障锥", 4, "1222", 1, 250, "1218", 1, 1, "", ""),
    ("1662004", "1662", "弹弹乐-弹珠造型星辉", 3, "1223", 1, 250, "1218", 1, 1, "", ""),
    ("1662005", "1662", "弹弹乐-弹珠造型冬青", 2, "1224", 1, 250, "1218", 1, 1, "", ""),
    ("1662006", "1662", "弹弹乐-弹珠造型南瓜", 1, "1225", 1, 250, "1218", 1, 1, "", ""),
]
existing = {ln.split("\t")[0]: i for i, ln in enumerate(shop_lines) if ln}
template = row_by_id(shop_lines, "1661001")
new_shop_rows = []
for spec in shop_specs:
    sid, shop_id, note, sort, item, qty, price, currency, buymax, limit, original, discount = spec
    r = list(shop_lines[existing[sid]].split("\t")) if sid in existing else list(template)
    assert len(r) == 28, "ShopItem列数异常: %s -> %d" % (sid, len(r))
    r[0] = sid
    r[1] = shop_id
    r[2] = note
    r[3] = "1"
    r[4] = str(sort)
    r[5] = "1"
    r[6] = "1"
    r[7] = "1"
    r[8] = ""
    r[9] = "1"
    r[10] = item
    r[11] = ""
    r[12] = ""
    r[13] = str(qty)
    r[14] = str(price)
    r[15] = currency
    r[16] = ""
    r[17] = original
    r[18] = discount
    r[19] = str(buymax)
    r[20] = str(limit)
    r[21] = ""
    r[22] = ""
    r[23] = ""
    r[24] = ""
    r[25] = ""
    r[26] = "{}"
    r[27] = ""
    line = "\t".join(r)
    if sid in existing:
        shop_lines[existing[sid]] = line
    else:
        new_shop_rows.append(line)
append_rows_preserve_tail(shop_lines, new_shop_rows)
write(shop_file, shop_lines)
print("Shop OK: 普通12项；高级2主城+4弹珠造型；黑帆航迹未进商店")

# 返场主城 81111 已迁入弹珠高级商店，移除大富翁 Content 1348 的旧兑换行，
# 避免同一期活动出现双渠道、双币种售卖。
exchange_file = "ActvExchange__ActvExchange.tsv"
exchange_lines = read(exchange_file)
old_exchange_rows = [
    ln for ln in exchange_lines
    if len(ln.split("\t")) > 3 and ln.split("\t")[0] == "134800"
]
assert len(old_exchange_rows) == 1, "旧兑换 134800 数量异常: %s" % len(old_exchange_rows)
old_fields = old_exchange_rows[0].split("\t")
assert old_fields[1] == "1348" and old_fields[3] == "81111", "旧兑换 134800 内容异常"
exchange_lines = [ln for ln in exchange_lines if not (len(ln.split("\t")) > 0 and ln.split("\t")[0] == "134800")]
write(exchange_file, exchange_lines)
print("ActvExchange OK: 移除 Content1348 的 81111 旧渠道")


# ---------------------------------------------------------------------------
# 6) i18n：活动名/说明与规则标题/正文共用翻译行。
# ---------------------------------------------------------------------------
t = I18n()
t.add(
    "TXT_ActvOnline_ActvName_101039|TXT_RuleTips_Title_40013",
    [
        "弹弹乐累充", "Marble Top-Up Bonus", "Bono de Recarga de Canicas",
        "Bonus de Recharge de Billes", "Bonus Isi Ulang Kelereng",
        "Murmel-Aufladebonus", "구슬 누적 충전", "彈珠累充",
        "Бонус пополнения «Шарики»", "Бонус поповнення «Кульки»",
        "ビー玉チャージ特典", "Bonus Ricarica Biglie", "Bonus Doładowania Kulek",
        "Bônus de Recarga de Bolinhas", "Bilye Yükleme Bonusu", "โบนัสเติมเงินลูกแก้ว",
    ],
)
t.add(
    "TXT_ActvOnline_ActvDesc_101039",
    [
        "累计充值领取庆典弹珠！", "Top up to earn Celebration Marbles!",
        "¡Recarga para obtener Canicas de Celebración!",
        "Rechargez pour obtenir des Billes de célébration !",
        "Isi ulang untuk mendapatkan Kelereng Perayaan!",
        "Lade auf und erhalte Festmurmeln!", "충전하고 축제 구슬을 획득하세요!",
        "累計充值領取慶典彈珠！", "Пополняйте счёт и получайте праздничные шарики!",
        "Поповнюйте рахунок і отримуйте святкові кульки!",
        "累計チャージで祝典ビー玉を獲得しよう！",
        "Ricarica per ottenere Biglie Celebrative!",
        "Doładowuj, aby zdobywać kulki festiwalowe!",
        "Recarregue para receber Bolinhas de Celebração!",
        "Yükleme yaparak Kutlama Bilyeleri kazan!", "เติมเงินสะสมเพื่อรับลูกแก้วฉลอง!",
    ],
)
t.add(
    "TXT_RuleTips_Content_40013",
    [
        "活动期间，购买【庆典弹弹乐】连锁礼包可累计充值积分，达到指定积分即可领取庆典弹珠。",
        "During the event, purchase Celebration Marble chain packs to earn top-up points and claim Celebration Marbles at the specified milestones.",
        "Durante el evento, compra paquetes encadenados de Canicas de Celebración para conseguir puntos de recarga y reclamar Canicas de Celebración en los hitos indicados.",
        "Pendant l'événement, achetez les packs en chaîne Billes de célébration pour gagner des points de recharge et obtenir des Billes de célébration aux paliers indiqués.",
        "Selama event, beli paket berantai Kelereng Perayaan untuk memperoleh poin isi ulang dan klaim Kelereng Perayaan pada target tertentu.",
        "Kaufe während des Events Festmurmel-Kettenpakete, um Aufladepunkte zu sammeln und an den Meilensteinen Festmurmeln zu erhalten.",
        "이벤트 기간에 축제 구슬 연쇄 패키지를 구매해 충전 포인트를 쌓고, 지정 단계에서 축제 구슬을 받으세요.",
        "活動期間，購買【慶典彈彈樂】連鎖禮包可累計充值積分，達到指定積分即可領取慶典彈珠。",
        "Во время события покупайте цепочки наборов с праздничными шариками, накапливайте очки пополнения и получайте шарики за достижение этапов.",
        "Під час події купуйте ланцюжки наборів зі святковими кульками, накопичуйте очки поповнення та отримуйте кульки за досягнення етапів.",
        "イベント期間中、祝典ビー玉チェーンパックを購入してチャージポイントを貯め、指定ポイント到達で祝典ビー玉を受け取れます。",
        "Durante l'evento, acquista i pacchetti a catena Biglie Celebrative per ottenere punti ricarica e riscattare Biglie Celebrative ai traguardi indicati.",
        "Podczas wydarzenia kupuj pakiety łańcuchowe kulek festiwalowych, zdobywaj punkty doładowania i odbieraj kulki po osiągnięciu progów.",
        "Durante o evento, compre pacotes encadeados de Bolinhas de Celebração para obter pontos de recarga e resgatar bolinhas nos marcos indicados.",
        "Etkinlik boyunca Kutlama Bilyesi zincir paketlerini satın alarak yükleme puanı kazan ve hedeflerde Kutlama Bilyeleri al.",
        "ในช่วงกิจกรรม ซื้อแพ็กต่อเนื่องลูกแก้วฉลองเพื่อสะสมแต้มเติมเงิน และรับลูกแก้วฉลองเมื่อถึงแต้มที่กำหนด",
    ],
)
t.flush()


# ---------------------------------------------------------------------------
# 7) 端到端断言。
# ---------------------------------------------------------------------------
reward_check = read(reward_file)
for group_id, (item_id, _, _) in rank_cosmetics.items():
    rows = [ln.split("\t") for ln in reward_check if len(ln.split("\t")) > 14 and ln.split("\t")[1] == group_id]
    assert sum(1 for x in rows if x[3] == item_id and x[5] == "1") == 1
    orders = [x[14] for x in rows]
    assert len(orders) == len(set(orders)), "排行榜组%s DisplayOrder重复" % group_id
for group_id in ("2082", "2090"):
    rows = [ln.split("\t") for ln in reward_check if len(ln.split("\t")) > 3 and ln.split("\t")[1] == group_id]
    assert not any(x[3] in ("15165", "15170") for x in rows), "51-100错误投放外显"

shop_check = read(shop_file)
high_rows = [ln.split("\t") for ln in shop_check if len(ln.split("\t")) > 15 and ln.split("\t")[1] == "1662"]
assert {x[10] for x in high_rows} == {"81157", "81111", "1222", "1223", "1224", "1225"}
assert all(x[10] != "15170" for x in high_rows), "黑帆航迹仍在高级商店"
assert sum(int(x[14]) for x in high_rows) == 6000, "高级商店总价应为6000"
exchange_check = read(exchange_file)
assert not any(
    len(x := ln.split("\t")) > 3 and x[1] == "1348" and x[3] == "81111"
    for ln in exchange_check
), "81111 仍留在大富翁 Content1348"

ao_check = row_by_id(read(ao_file), AO_ID)
assert ao_check[4] == CID and ao_check[49] == "|".join(PAID_PACKS)
task_check = [row_by_id(read(task_file), tid) for tid in TASK_IDS]
assert all(x[3] == "902" and x[5] == CID and x[7] == "1" for x in task_check)

marble_check = row_by_id(read(marble_file), "8501")
assert marble_check[13] == "39,45,6,6,15,36,40"
welfare_check = {
    x[0]: x[4]
    for ln in read(marble_reward_file)
    if len(x := ln.split("\t")) > 4 and x[1] == "85013"
}
assert welfare_check == welfare_rewards, "福利关高级券缩尺结果异常"
print("断言通过：航迹仅本服榜 · 船皮仅跨服榜 · 高级商店6,000券且无航迹 · 高级券投放/价格同比除10 · 累充902隔离 · 福利洞阈值生效")
print("ALL DONE batch36 marble numerical finalize")
