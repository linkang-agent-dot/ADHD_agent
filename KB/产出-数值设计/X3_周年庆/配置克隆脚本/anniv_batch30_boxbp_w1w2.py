# -*- coding: utf-8 -*-
"""周年庆 块A 批次30：补配「福箱通行证 W1-W2 凌霜」（用户 2026-08-26 点出漏配）

## 为什么会漏
任务书 A2#7「节日通行证 BP ×2」被当成了巡游BP（102257/102258，挂巡航子 hub 147），
A2#8「特殊BP 对位马戏福箱BP 102250」在 §D15 被判「写错了」换成星光集结（ActvType 82）。
两条一合，**马戏的两条 ActvType=22 节日 BP 里，福箱那条（102250）整条掉了**。
马戏实况：`102250 福箱通行证`(hub 144·顶部资源 1209|1210) + `102251 巡游通行证`(hub 143)，
积分源两者相同（501-506/601/602 通用玩法任务）——马戏就是双BP并存吃同一批任务上线的，本批照抄该形态。

## 用户 2026-08-26 拍板
- 范围 = **只补 W1-W2 一期**（对位福箱池1 凌霜 101031）；W3-W4 那期本期不做。
- 满级分 = **20 级 × 1500 = 30000**（马戏 20×3000=60000 是 28 天窗口；周年单池 14 天，同口径砍半，与巡游BP 一致）。

## 落地 ID（dev + dev_festival 双分支扫过空闲，x3_id_crossbranch_check.py 7/7 OK）
| 件 | ID |
|---|---|
| AO | **102259**（⚠️ §D15 里作废的"预留 102259"就是这个号段，现在正好用回 ActvType 22 本位）|
| BattlePassScore ContentID | **2259** |
| BattlePassScoreReward 组 | **165**（行 16501-16520）|
| 三轨专属 Reward 组 | 免费 **63001-63020** / 高级 **63021-63040** / 至尊 **63041-63060**（行 id 16104730+）|
| 付费包 | **130061** 高级 $9.99 / **130062** 至尊 $19.99 |

## 奖励轨 = 马戏 152 组逐条照搬，只换节日件
dump 过 60 个源组共 66 行：节日专属件**只有 1209 马戏门票**（免费 7 / 高级 35 / 至尊 100），
其余全是钻石/冒险阅历/硬木板/加速/技能书/万能传奇信物/人鱼香料/永生玫瑰/材料票/2h保护 通用件。
⇒ 1209 → **1226 周年庆典钥匙**（同位货币，块B 实占），数量不动。
按 §D8-b 用户口径（"建议做专属，后面可能塞头像框/表情"）**不复用马戏共享组**，克隆成周年专属组。

## 美术（都用已注册件，不留空白；专属图是 nice-to-have）
- icon = `DK_img_Activity_anniv_voyage_bp_icon`（周年自己的通行证徽章，已注册；它挂 hub 147，
  本活动在 hub 148 ⇒ 列表里不会和它自己撞脸；**不用**福箱池图标就是为了不和 101031 在同一 hub 里撞脸）
- bg  = `DK_img_Activity_anniv_fund_bg`（540×500 已注册，画面就是周年金钥匙+星空框，正对"开箱钥匙"主题）
  ⚠️ 不能用 `anniv_crafting_bg_frost`：那张是 **540×960**，BP 背景槽是 **540×500**，塞进去会被硬拉伸。
  （`anniversary_bg_2` 更不行——1080×112 是条状 HUD 件，batch5 当年想拿它当 BP 背景是错的。）
"""
import io, os, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniv-boxbp-20260826")
T = lambda n: os.path.join(REPO, "tsv", n)

AO_NEW      = "102259"
CID_NEW     = "2259"
BPS_GROUP   = "165"
PACK_ADV    = "130061"
PACK_SUP    = "130062"
FREE_BASE   = 63001
ADV_BASE    = 63021
SUP_BASE    = 63041
REWARD_RID  = 16104730
BP_LEVELS   = 20
BP_LEVEL_SCORE = 1500          # 用户拍板：马戏 3000（28天）→ 周年单池 14 天砍半
KEY_OLD, KEY_NEW = "1209", "1226"
KEY_NEW_NAME = "周年庆典钥匙"
LABEL = "W1-W2 凌霜"

SRC_AO, SRC_CID, SRC_BPS_GROUP = "102250", "2250", "152"
SRC_PACK_ADV, SRC_PACK_SUP = "130057", "130058"   # 周年巡游BP 的两个包（已是周年命名）


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)          # 原子写，避免半截文件


def find(lines, rid):
    for i, ln in enumerate(lines):
        if ln.startswith(rid + "\t"):
            return i
    return -1


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


report = []

# ============================================================
# ① Reward 三轨专属组（克隆马戏 4038101-20 / 4038201-20 / 4038301-20）
# ============================================================
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = defaultdict(list)
for ln in lines:
    f = ln.split("\t")
    if len(f) > 5:
        src[f[1]].append(f)

MAP = {}   # 新组 -> (源组, 备注)
for track, old_base, new_base in (("免费", 4038100, FREE_BASE),
                                  ("高级", 4038200, ADV_BASE),
                                  ("至尊", 4038300, SUP_BASE)):
    for lv in range(1, BP_LEVELS + 1):
        MAP[str(new_base + lv - 1)] = (str(old_base + lv), "福箱BP-%s轨-Lv%d" % (track, lv))

# 源组里 1209 不是每级都有（免费轨 7 张 / 高级 35 / 至尊 100，分布在部分等级上）
# ⇒ 期望换号行数与钥匙总量都按源表现算，不写死，任一不符就停
exp_rows = sum(1 for oldg, _ in MAP.values() for r in src[oldg] if r[3] == KEY_OLD)
exp_qty = {}
for track, base in (("免费", FREE_BASE), ("高级", ADV_BASE), ("至尊", SUP_BASE)):
    exp_qty[track] = sum(int(r[5] or 0) for lv in range(1, BP_LEVELS + 1)
                         for r in src[MAP[str(base + lv - 1)][0]] if r[3] == KEY_OLD)

rid = REWARD_RID
new, swapped = [], 0
got_qty = defaultdict(int)
for newg in sorted(MAP, key=int):
    oldg, memo = MAP[newg]
    assert newg not in src, "Reward 组已存在 " + newg
    rows = src.get(oldg)
    assert rows, "源 Reward 组缺失 " + oldg
    track = "免费" if int(newg) < ADV_BASE else ("高级" if int(newg) < SUP_BASE else "至尊")
    for r0 in rows:
        r = list(r0)
        r[0] = str(rid)
        r[1] = newg
        if r[3] == KEY_OLD:                 # 节日件换号：马戏门票 → 周年庆典钥匙
            r[3] = KEY_NEW
            if len(r) > 4:
                r[4] = KEY_NEW_NAME
            swapped += 1
            got_qty[track] += int(r[5] or 0)
        if len(r) > 14:
            r[14] = str(rid)                # DisplayOrder 组内唯一
        new.append("\t".join(r))
        rid += 1
assert swapped == exp_rows, "1209→1226 换号行数 %d≠源表 %d" % (swapped, exp_rows)
assert dict(got_qty) == exp_qty, "钥匙总量没守恒 %r ≠ %r" % (dict(got_qty), exp_qty)
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 专属组 %d 个 / %d 行（行id %d-%d），1209→1226 换号 %d 行，钥匙总量 免费%d/高级%d/至尊%d（与马戏一致）"
              % (len(MAP), len(new), REWARD_RID, rid - 1, swapped,
                 got_qty["免费"], got_qty["高级"], got_qty["至尊"]))

# ============================================================
# ② BattlePassScoreReward 组 165（20 级 × 1500）
# ============================================================
p = T("ActvBattlePassScore__BattlePassScoreReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
srcrows = {}
for ln in lines:
    f = ln.split("\t")
    if len(f) > 7 and f[1] == SRC_BPS_GROUP:
        srcrows[int(f[2])] = f
assert len(srcrows) == BP_LEVELS, "源组 %s 级数异常 %d" % (SRC_BPS_GROUP, len(srcrows))
assert BPS_GROUP not in set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1), \
    "BPSReward 组已存在 " + BPS_GROUP
newrows = []
for lv in range(1, BP_LEVELS + 1):
    r = list(srcrows[lv])
    r[0] = BPS_GROUP + "%02d" % lv
    r[1] = BPS_GROUP
    r[3] = str(BP_LEVEL_SCORE)
    r[4] = str(FREE_BASE + lv - 1)
    r[5] = str(ADV_BASE + lv - 1)
    r[6] = str(SUP_BASE + lv - 1)
    newrows.append("\t".join(r))
lines.extend(newrows)
write(p, lines + tail)
report.append("BattlePassScoreReward OK: 组 %s = %d 级 × %d 分 = 满级 %d，三轨指 %d/%d/%d"
              % (BPS_GROUP, BP_LEVELS, BP_LEVEL_SCORE, BP_LEVELS * BP_LEVEL_SCORE,
                 FREE_BASE, ADV_BASE, SUP_BASE))

# ============================================================
# ③ 付费包 130061/130062（克隆周年巡游BP 的两个包）
# ============================================================
p = T("Pack__Pack.tsv")
lines = read(p)
lines, tail = tail_split(lines)
ia, isup = find(lines, SRC_PACK_ADV), find(lines, SRC_PACK_SUP)
assert ia > 0 and isup > 0, "克隆源 Pack %s/%s 缺失" % (SRC_PACK_ADV, SRC_PACK_SUP)
ins = []
for newid, srci, tier in ((PACK_ADV, ia, "高级"), (PACK_SUP, isup, "至尊")):
    assert find(lines, newid) == -1, "Pack 已存在 " + newid
    r = lines[srci].split("\t")
    r[0] = newid
    r[2] = "周年福箱-%s通行证-%s" % (tier, LABEL)
    if len(r) > 35:
        r[35] = "周年福箱%s通行证-%s" % (tier, LABEL)     # c35 = dim.iap 主数据中文名
    ins.append("\t".join(r))
anchor = max(ia, isup)
lines[anchor + 1:anchor + 1] = ins
write(p, lines + tail)
report.append("Pack OK: %s 高级$9.99 / %s 至尊$19.99（克隆 %s/%s）"
              % (PACK_ADV, PACK_SUP, SRC_PACK_ADV, SRC_PACK_SUP))

# ============================================================
# ④ BattlePassScore 2259
# ============================================================
p = T("ActvBattlePassScore__BattlePassScore.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i = find(lines, SRC_CID)
assert i > 0, "克隆源 BattlePassScore %s 缺失" % SRC_CID
assert find(lines, CID_NEW) == -1, "BattlePassScore 已存在 " + CID_NEW
r = lines[i].split("\t")
r[0] = CID_NEW
r[1] = "26周年庆-福箱通行证-%s" % LABEL
r[4] = "%s|%s" % (PACK_ADV, PACK_SUP)
r[5] = BPS_GROUP
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines + tail)
report.append("BattlePassScore OK: %s（积分源沿用 %s，付费包/奖励组已指新号）" % (CID_NEW, r[3]))

# ============================================================
# ⑤ AO 102259
# ============================================================
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
i = find(lines, SRC_AO)
assert i > 0, "克隆源 AO %s 缺失" % SRC_AO
assert find(lines, AO_NEW) == -1, "AO 已存在 " + AO_NEW
r = lines[i].split("\t")
r[0] = AO_NEW
r[1] = "26周年庆-福箱通行证-%s" % LABEL
r[2] = "福箱通行证"
r[3] = "开启周年福箱，解锁通行证豪华奖励！"
r[4] = CID_NEW
r[7] = "0"                                              # TC=0：ActvType 22 在导表豁免表内
r[21] = "DK_img_Activity_anniv_voyage_bp_icon"
r[22] = "DK_img_Activity_anniv_fund_bg"
r[33] = "1226|1227"                                     # 顶部资源：庆典钥匙 + 纪念勋章
r[38] = "148"                                           # 周年主 hub（福箱 101031 就在 148）
assert r[17] == "101109", "MailID 非预期 %r（ActvOnline.MailID 必填）" % r[17]
lines[i + 1:i + 1] = ["\t".join(r)]
write(p, lines)
report.append("AO OK: %s 福箱通行证（hub 148 / TC 0 / 顶部资源 1226|1227 / MailID 101109）" % AO_NEW)

# ============================================================
# ⑥ i18n：AO 名/描述新建行；两个包名挂进已有的「高级/至尊通行证」行
# ============================================================
NEW_TEXT = {
    "TXT_ActvOnline_ActvName_" + AO_NEW: [
        "福箱通行证", "Fortune Chest Pass", "Pase del Cofre de la Fortuna",
        "Pass du Coffre de Fortune", "Tiket Peti Keberuntungan", "Glückstruhen-Pass",
        "행운 상자 패스", "福箱通行證", "Пропуск сундука удачи", "Перепустка скрині удачі",
        "福袋箱パス", "Pass della Cassa della Fortuna", "Przepustka Skrzyni Fortuny",
        "Passe do Baú da Fortuna", "Şans Sandığı Bileti", "บัตรผ่านหีบโชคลาภ"],
    "TXT_ActvOnline_ActvDesc_" + AO_NEW: [
        "开启周年福箱，解锁通行证豪华奖励！",
        "Open Anniversary Fortune Chests to unlock luxurious pass rewards!",
        "¡Abre Cofres de la Fortuna de Aniversario y desbloquea lujosas recompensas del pase!",
        "Ouvrez des Coffres de Fortune d'Anniversaire et débloquez de somptueuses récompenses du pass !",
        "Buka Peti Keberuntungan Anniversary dan buka hadiah mewah dari tiket!",
        "Öffne Jubiläums-Glückstruhen und schalte luxuriöse Pass-Belohnungen frei!",
        "주년 행운 상자를 열고 패스의 호화로운 보상을 획득하세요!",
        "開啟週年福箱，解鎖通行證豪華獎勵！",
        "Открывайте юбилейные сундуки удачи и получайте роскошные награды пропуска!",
        "Відкривайте ювілейні скрині удачі та отримуйте розкішні нагороди перепустки!",
        "アニバーサリー福袋箱を開けて、パスの豪華報酬を解放しよう！",
        "Apri le Casse della Fortuna dell'Anniversario e sblocca lussuose ricompense del pass!",
        "Otwieraj Rocznicowe Skrzynie Fortuny i odblokuj luksusowe nagrody z przepustki!",
        "Abra Baús da Fortuna de Aniversário e desbloqueie recompensas luxuosas do passe!",
        "Yıl Dönümü Şans Sandıklarını aç ve bilet ödüllerinin kilidini aç!",
        "เปิดหีบโชคลาภครบรอบเพื่อปลดล็อกรางวัลสุดหรูจากบัตรผ่าน!"],
}
for k, v in NEW_TEXT.items():
    assert len(v) == 16, "%s 语言数 %d≠16" % (k, len(v))

# 挂进已有行：新包名与巡游BP 的包名同中文（"高级通行证"/"至尊通行证"），照 Text 表惯例合到同一行
ATTACH = {"TXT_Pack_Name_" + SRC_PACK_ADV: "TXT_Pack_Name_" + PACK_ADV,
          "TXT_Pack_Name_" + SRC_PACK_SUP: "TXT_Pack_Name_" + PACK_SUP}

p = T(os.path.join("i18n", "Text__Text.tsv"))
lines = read(p)
lines, tail = tail_split(lines)
# 表头行只有 19 列（3 元数据 + 16 语），数据行是 27 列（尾部 8 空列）⇒ 按数据行取列数
NCOL = max(len(ln.split("\t")) for ln in lines[:200])
assert NCOL == 27, "Text 列数 %d≠27" % NCOL

existing = set()
for ln in lines:
    existing.update(ln.split("\t")[0].split("|"))
for k in list(NEW_TEXT) + list(ATTACH.values()):
    assert k not in existing, "i18n key 已存在 " + k

attached = 0
for i, ln in enumerate(lines):
    f = ln.split("\t")
    keys = f[0].split("|")
    for anchor, newkey in ATTACH.items():
        if anchor in keys and newkey not in keys:
            f[0] = "|".join(keys + [newkey])
            lines[i] = "\t".join(f)
            keys = f[0].split("|")
            attached += 1
assert attached == len(ATTACH), "包名挂行数 %d≠%d" % (attached, len(ATTACH))

for k, v in NEW_TEXT.items():
    row = [k, "AI", ""] + v + [""] * (NCOL - 3 - 16)
    assert len(row) == NCOL
    lines.append("\t".join(row))
write(p, lines + tail)
report.append("i18n OK: 新建 %d 行（AO 名/描述 ×16 语）+ 包名 %d 个挂进已有行（同中文）"
              % (len(NEW_TEXT), attached))

print("== 周年庆 批次30（福箱通行证 W1-W2）完成 ==")
for line in report:
    print("  -", line)
print("""
下一步（脚本不做）：
  1. 本地 ExportTable.py 验证 exit 0，再 commit / push，然后 jolt_verify.py
  2. iGame 提单：**1 单**（AO 102259，TC=0 靠 iGame 排期，W1-W2 = 08-28 00:00 ~ 09-11 00:00 UTC）
  3. 🔴 累充白名单：100601/100602 的 RechargePointPackWhitelist 当前**整列是空的**（马戏 100599/100600 有 66 个包，
     含福箱BP 的 130051/130052）。本批的 130061/130062 也要进去——但这是块B 那条"圈全节日付费包"的活，
     必须一次全量圈，别只补这两个。
""")
