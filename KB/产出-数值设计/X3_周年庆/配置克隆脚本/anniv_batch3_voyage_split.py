# -*- coding: utf-8 -*-
"""周年庆 块A 批次3：大富翁三期奖池拆分（用户 2026-08-24 拍板「三期肯定得拆开，分成三个活动」）

## 拆之前的问题
102805/102806/102807 三期共享 `IslandGroup=5` + `OtherReward=101`：
  1. 三周奖励一模一样，跟需求「每周一套皮肤+纪念卡」对不上
  2. **组 101 是马戏那组** → 1000/1500/2000/2500/3000 圈发的是**马戏「幻紫魅影」纪念卡 180083**
     （Reward 4200022-4200026）。这是 must-check 头号坑「源节日残留」的活标本，
     而且能一路带上线：导表全绿、FK 有效，只有肉眼看奖励内容才发现。
  3. 三期共用一套表 = 改一期影响三期，后续没法按周单独调

## 拆法（每期一套独立的岛屿组 / 事件组 / 阶段奖组）
| 期 | AO | IslandGroup | EventGroup | OtherReward | 纪念卡 |
|---|---|---|---|---|---|
| W1 凌霜 | 102806 | **5**（沿用，已有美术+i18n） | 223-230（沿用） | **105** | 180084 月下定心 |
| W2 赛米拉 | 102805 | **7** | **239-246** | **106** | **180085**（本批新建） |
| W3 柳柳 | 102807 | **8** | **247-254** | **107** | 180087 周年私誓 |
| W4 海盗 | 102809 待建 | 9 | 255-262 | 108 | 待建 |

阶段奖 10 档沿用马戏基线圈数（20/100/250/500/700/1000/1500/2000/2500/3000）：
前 5 档发通用件（罗盘/信物，直接共享现有 Reward 4200001/03/05/07/08，无节日味道）；
后 5 档发本期纪念卡，数量 4/5/6/8/9（马戏基线），每期一套独立 Reward 组。

⚠️ 岛屿组 7/8 的中文与组 5/组 1 **逐格相同**（通用名：起始岛/幸运岛/宝藏岛/钻石岛/神秘岛），
所以 i18n 按 Text 表惯例**追加进同中文的多键行**，不新建行、不重复翻译。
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


report = []

# ============================================================
# 1. Item 180085 星海私宴（赛米拉卡）—— MemorialCard 85 早就存在但没有道具行，全仓零引用
#    → W2 那期的纪念卡目前根本发不出去
# ============================================================
p = T("Item__Item.tsv")
lines = read(p)
assert find(lines, "180085") == -1, "Item 180085 已存在"
i87 = find(lines, "180087")
assert i87 > 0, "克隆源 Item 180087 缺失"
r = lines[i87].split("\t")
r[0] = "180085"
r[1] = "星海私宴（纪念卡）"
r[3] = "庆功宴散场后，她把只属于你的航海故事留在星海与灯火之间。"
r[8] = "85"                         # UseEffect=15 时 UseParameter = 纪念卡ID，**只填ID不带 |-1**
                                    # （|-1 是 UseEffect=22 皮肤的格式；带了会被当 MemorialCard 外键查 -1 → 导表 depend_checks 报错）
r[20] = "DK_icon_card_image_85"     # 已派生出图，待注册 Path_Item
lines[i87:i87] = ["\t".join(r)]     # 插在 180087 前，保持 ID 升序观感
write(p, lines)
report.append("Item OK: 180085 星海私宴（纪念卡）→ MemorialCard 85（DK_icon_card_image_85 待注册 Path_Item）")

# ============================================================
# 2. Reward：每期后 5 档的纪念卡组
# ============================================================
CARD_TIERS = [4, 5, 6, 8, 9]        # 马戏基线（4200022-4200026）
PERIODS = [
    # 期名, AO, IslandGroup, EventGroup 起点(None=沿用), OtherReward, 卡Item, 卡名, Reward组起点
    ("W1 凌霜",   "2806", "5", None, "105", "180084", "月下定心（纪念卡）", 62401),
    ("W2 赛米拉", "2805", "7", 239,  "106", "180085", "星海私宴（纪念卡）", 62411),
    ("W3 柳柳",   "2807", "8", 247,  "107", "180087", "周年私誓（纪念卡）", 62421),
]
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
rid = 16102400        # 块A 段 16102000-16102999（batch1 用 ..2021 / batch1b 用 ..2329）
new = []
for label, ao, isl, evb, orw, card, cardname, rbase in PERIODS:
    for k, num in enumerate(CARD_TIERS):
        g = str(rbase + k)
        assert g not in exist, "Reward 组已存在 " + g
        new.append("\t".join([str(rid), g, "1", card, cardname, str(num), "", "1", "10000",
                              "", "", "", "", "", str(rid)]))
        rid += 1
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 62401-62405(W1) 62411-62415(W2) 62421-62425(W3)，共 %d 行，行id 16102400+" % len(new))

# ============================================================
# 3. ActvVoyageOtherReward 105/106/107（各 10 档）
#    前 5 档共享通用件，后 5 档指本期卡组
# ============================================================
LAPS = [20, 100, 250, 500, 700, 1000, 1500, 2000, 2500, 3000]
SHARED = ["4200001", "4200003", "4200005", "4200007", "4200008"]   # 罗盘/信物，无节日味道
p = T("ActvVoyage__ActvVoyageOtherReward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
exist = set(ln.split("\t")[2] for ln in lines if len(ln.split("\t")) > 2)
for _, _, _, _, orw, _, _, _ in PERIODS:
    assert orw not in exist, "OtherReward 组已存在 " + orw
row = 1240
new = []
for label, ao, isl, evb, orw, card, cardname, rbase in PERIODS:
    rewards = SHARED + [str(rbase + k) for k in range(5)]
    for lap, rw in zip(LAPS, rewards):
        new.append("\t".join([str(row), "26周年庆-%s-阶段奖励" % label, orw, rw, str(lap)]))
        row += 1
lines.extend(new)
write(p, lines + tail)
report.append("ActvVoyageOtherReward OK: 105/106/107 各 10 档（圈数 20~3000 = 马戏基线；后 5 档换本期卡）")

# ============================================================
# 4. ActvVoyageIsland 组 7 / 8（克隆组 5 的 24 行）
# ============================================================
p = T("ActvVoyage__ActvVoyageIsland.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 1 and ln.split("\t")[1] == "5"]
assert len(src) == 24, "组5 岛屿行数异常 %d" % len(src)
have = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
EVMAP = {}    # (新岛屿组) -> {旧事件组: 新事件组}
new = []
for label, ao, isl, evb, orw, card, cardname, rbase in PERIODS:
    if isl == "5":
        continue
    assert isl not in have, "IslandGroup 已存在 " + isl
    m = {str(223 + i): str(evb + i) for i in range(8)}
    EVMAP[isl] = m
    for r0 in src:
        r = list(r0)
        r[0] = isl + r0[0][1:]          # 501 -> 701 / 801（行 id 惯例 = <组><两位序号>）
        r[1] = isl
        r[7] = m[r0[7]]                 # 事件组重指到本期新组
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvVoyageIsland OK: 组 7/8 各 24 格（克隆组5，事件组已重指）")

# ============================================================
# 5. ActvVoyageEvent 组 239-246 / 247-254（克隆 223-230）
# ============================================================
p = T("ActvVoyage__ActvVoyageEvent.tsv")
lines = read(p)
lines, tail = tail_split(lines)
OLD = [str(223 + i) for i in range(8)]
src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 1 and ln.split("\t")[1] in OLD]
assert len(src) == 48, "周年事件组 223-230 行数异常 %d" % len(src)
have = set(ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1)
new = []
for isl, m in EVMAP.items():
    for g in m.values():
        assert g not in have, "EventGroup 已存在 " + g
    for r0 in src:
        r = list(r0)
        og = r0[1]
        ng = m[og]
        r[0] = ng + r0[0][len(og):]     # 224101 -> 240101（前缀换组号，后缀保留）
        r[1] = ng
        new.append("\t".join(r))
lines.extend(new)
write(p, lines + tail)
report.append("ActvVoyageEvent OK: 组 239-246 / 247-254 各 48 行（克隆 223-230，奖励内容不变）")

# ============================================================
# 6. ActvVoyage 主表：三期重指 IslandGroup + OtherReward
# ============================================================
p = T("ActvVoyage__ActvVoyage.tsv")
lines = read(p)
for label, ao, isl, evb, orw, card, cardname, rbase in PERIODS:
    i = find(lines, ao)
    assert i > 0, "ActvVoyage 缺 " + ao
    f = lines[i].split("\t")
    old = (f[2], f[6])
    f[2], f[6] = isl, orw
    lines[i] = "\t".join(f)
    report.append("ActvVoyage %s(%s): IslandGroup %s→%s / OtherReward %s→%s" %
                  (ao, label, old[0], isl, old[1], orw))
write(p, lines)

# ============================================================
# 7. i18n：组 7/8 岛屿名/介绍 —— 追加进组1 同中文的多键行
# ============================================================
isl_rows = {}
for ln in read(T("ActvVoyage__ActvVoyageIsland.tsv")):
    f = ln.split("\t")
    if f and f[0].strip().isdigit():
        isl_rows[f[0]] = f
p = T("i18n/Text__Text.tsv")
lines = read(p)
loc = {}
for i, ln in enumerate(lines):
    for k in ln.split("\t")[0].split("|"):
        if k.startswith("TXT_ActvVoyageIsland_"):
            loc[k] = i
added = 0
for isl in EVMAP:                     # 只处理新建的组 7/8
    for n in range(1, 25):
        src_id, dst_id = str(100 + n), isl + ("%02d" % n)
        a, b = isl_rows.get(src_id), isl_rows.get(dst_id)
        assert a and b, "岛屿行缺失 %s/%s" % (src_id, dst_id)
        assert a[5] == b[5] and a[6] == b[6], \
            "组1 与组%s 第%d格文案不同，不能共用 i18n 行" % (isl, n)
        for kind in ("IslandName", "IslandStory"):
            s_key = "TXT_ActvVoyageIsland_%s_%s" % (kind, src_id)
            d_key = "TXT_ActvVoyageIsland_%s_%s" % (kind, dst_id)
            if d_key in loc:
                continue
            assert s_key in loc, "组1 源 key 缺失 " + s_key
            li = loc[s_key]
            f = lines[li].split("\t")
            f[0] = f[0] + "|" + d_key
            lines[li] = "\t".join(f)
            loc[d_key] = li
            added += 1
write(p, lines)
report.append("i18n OK: 组 7/8 岛屿 key 追加 %d 个（挂进组1 同中文多键行，未新建行）" % added)

print("== 周年庆 批次3（大富翁三期拆池）完成 ==")
for x in report:
    print("  +", x)
print("""
本批顺带修掉的残留 BUG：
  三期原先共用马戏阶段奖组 101 → 1000/1500/2000/2500/3000 圈发的是**马戏「幻紫魅影」纪念卡 180083**
  （Reward 4200022-26）。拆池后各期改发本期卡（180084 / 180085 / 180087）。

仍待办：
  - W4 海盗期整套（AO 102809 / ActvVoyage 2809 / IslandGroup 9 / EventGroup 255-262 / OtherReward 108 / 海盗卡）
    ⚠️ 建时**必须**把 ItemRecycle `1057,4200100|1058,4200101` 加回去（全节日只末期回收）
  - 巡游集市（1202 代币出口）—— 形态待拍板
  - ActvGroupSchedule 绑定行、拼图、巡游BP
  - 每周「皮肤」那一半：二周年主城皮 / 海盗主题皮均未建 ID
  - DK_icon_card_image_85 待注册 Path_Item
""")
