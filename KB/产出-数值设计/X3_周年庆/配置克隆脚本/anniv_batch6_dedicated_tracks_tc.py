# -*- coding: utf-8 -*-
"""周年庆 块A 批次6：拼图专属 TimeCycle + BP/拼图奖励轨改「周年专属组」

用户 2026-08-24 追加拍板：
  「可以砍半」→ BP 满级分 20级×1500=30000 **已过审**（batch5 已写）
  「1 OK 的」→ 集市绑期、拼图/BP 独立 的口径确认
  「3 建议做专属，我们后面可能会有什么头像框、表情会塞进来」
    ⇒ BP 三轨与拼图奖励**不再复用马戏的共享组**，改建周年专属组。
      理由=共享块塞不进节日专属件（must-check「严禁改共享块」），
      现在就分家，以后加头像框/表情直接往自己的组里加。

## 本批做两件

### ① 拼图专属 TimeCycle（batch5 的 TC=0 导表报错的正解）
导表校验 `PostProcessData.py:1828`：TC=0 只在下列任一成立时合法——
  a) ActvType ∈ `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`
  b) 活动 ID ∈ `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`（马戏 101831 就是这么豁免的）
  c) 活动 ID 有 `ActvGroupSchedule` 绑定行
  d) KVK 赛季活动
**集市(13) 和 BP(22) 都在 a) 的豁免名单里**，所以 TC=0 没问题；
**拼图(18) 不在**，且我们决定不绑 ⇒ 必须给真 TimeCycle。
照马戏 BINGO 拼图 101830 的先例（TC 1831，绝对起点 + 28d23h59m59s 宽窗），
其备注写明「**TC即开关·勿提iGame单**」⇒ 拼图靠 TC 窗口开关，**不提 iGame 单**。
  - TC **1833** = 2026-08-28 00:00:00 + 13d23h59m59s（W1-W2）
  - TC **1834** = 2026-09-11 00:00:00 + 13d23h59m59s（W3-W4）

### ② 专属奖励组
| 用途 | 原（马戏共享） | 新（周年专属） |
|---|---|---|
| BP1 免费轨 20 级 | 4037101-20 | **62501-62520** |
| BP1 高级轨 20 级 | 4037201-20 | **62521-62540** |
| BP1 至尊轨 20 级 | 4037301-20 | **62541-62560** |
| BP2 免费/高级/至尊 | 同上 | **62601-62620 / 62621-62640 / 62641-62660** |
| 拼图1 行列奖 / 最终奖 / 任务奖 | 603702 / 603703 / 603704 | **62701 / 62702 / 62703** |
| 拼图2 行列奖 / 最终奖 / 任务奖 | 同上 | **62711 / 62712 / 62713** |
奖励**内容逐条照搬**（都是航海罗盘/万能传奇信物/钻石这类通用件），只换组号；
后续要塞头像框/表情，往对应组追加行即可，不会波及马戏。
"""
import io, os, sys
from collections import defaultdict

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
# ① 拼图专属 TimeCycle 1833 / 1834
# ============================================================
p = T("TimeCycle__TimeCycle.tsv")
lines = read(p)
lines, tail = tail_split(lines)
i1831 = find(lines, "1831")
assert i1831 > 0, "克隆源 TimeCycle 1831 缺失"
TCS = [("1833", "2026-08-28 00:00:00", "活动-26周年庆-巡游拼图W1-W2(TC即开关·勿提iGame单)"),
       ("1834", "2026-09-11 00:00:00", "活动-26周年庆-巡游拼图W3-W4(TC即开关·勿提iGame单)")]
ins = []
for tid, start, memo in TCS:
    assert find(lines, tid) == -1, "TimeCycle 已存在 " + tid
    r = lines[i1831].split("\t")
    r[0] = tid
    r[1] = memo
    r[5] = start
    r[7] = "13d23h59m59s"        # 14 天
    ins.append("\t".join(r))
lines[i1831 + 1:i1831 + 1] = ins
write(p, lines + tail)
report.append("TimeCycle OK: 1833(08-28起14天) / 1834(09-11起14天)，宽窗即开关")

# 把拼图 AO 的 TC 从 0 改成新 TC
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
for ao, tid in (("101833", "1833"), ("101834", "1834")):
    i = find(lines, ao)
    assert i > 0, "缺 AO " + ao
    f = lines[i].split("\t")
    assert f[7] in ("0", ""), "AO %s 的 TC 非预期值 %r" % (ao, f[7])
    f[7] = tid
    lines[i] = "\t".join(f)
    report.append("AO %s TimeController 0→%s" % (ao, tid))
write(p, lines)

# ============================================================
# ② 专属奖励组：逐条照搬内容，只换组号
# ============================================================
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = defaultdict(list)
for ln in lines:
    f = ln.split("\t")
    if len(f) > 5:
        src[f[1]].append(f)
exist = set(src.keys())

MAP = {}
# BP 三轨（20 级 × 3 轨 × 2 BP）
for bp, base in (("BP1", 62501), ("BP2", 62601)):
    for track, old_base, off in (("免费", 4037100, 0), ("高级", 4037200, 20), ("至尊", 4037300, 40)):
        for lv in range(1, 21):
            MAP[str(base + off + lv - 1)] = (str(old_base + lv), "%s-%s轨-Lv%d" % (bp, track, lv))
# 拼图三组
for pz, base in (("拼图1", 62701), ("拼图2", 62711)):
    MAP[str(base + 0)] = ("603702", "%s-行列奖" % pz)
    MAP[str(base + 1)] = ("603703", "%s-最终奖" % pz)
    MAP[str(base + 2)] = ("603704", "%s-任务奖" % pz)

rid = 16103000
new = []
for newg in sorted(MAP, key=int):
    oldg, memo = MAP[newg]
    assert newg not in exist, "Reward 组已存在 " + newg
    rows = src.get(oldg)
    assert rows, "源 Reward 组缺失 " + oldg
    for r0 in rows:
        r = list(r0)
        r[0] = str(rid)
        r[1] = newg
        if len(r) > 14:
            r[14] = str(rid)      # DisplayOrder 必须组内唯一
        new.append("\t".join(r))
        rid += 1
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 专属组 %d 个 / %d 行（BP 三轨 120 组 + 拼图 6 组），行id 16103000+" % (len(MAP), len(new)))

# ============================================================
# ③ BattlePassScoreReward 163/164 重指专属轨
# ============================================================
p = T("ActvBattlePassScore__BattlePassScoreReward.tsv")
lines = read(p)
for grp, base in (("163", 62501), ("164", 62601)):
    n = 0
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if len(f) > 7 and f[1] == grp:
            lv = int(f[2])
            f[4] = str(base + lv - 1)        # 免费轨
            f[5] = str(base + 20 + lv - 1)   # 高级轨
            f[6] = str(base + 40 + lv - 1)   # 至尊轨
            lines[i] = "\t".join(f)
            n += 1
    assert n == 20, "BPSReward 组 %s 级数异常 %d" % (grp, n)
    report.append("BattlePassScoreReward OK: 组 %s 20 级三轨已重指 %d-%d" % (grp, base, base + 59))
write(p, lines)

# ============================================================
# ④ ActvPuzzleReward 1104/1105 + ActvPuzzleTask 112/113 重指专属组
# ============================================================
p = T("ActvPuzzle__ActvPuzzleReward.tsv")
lines = read(p)
for grp, base in (("1104", 62701), ("1105", 62711)):
    n = 0
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if len(f) > 4 and f[3] == grp:
            f[4] = str(base + 1) if f[1] == "3" else str(base + 0)   # 类型3=最终奖
            lines[i] = "\t".join(f)
            n += 1
    assert n == 11, "PuzzleReward 组 %s 行数异常 %d" % (grp, n)
    report.append("ActvPuzzleReward OK: 组 %s 行列奖→%d / 最终奖→%d" % (grp, base, base + 1))
write(p, lines)

p = T("ActvPuzzle__ActvPuzzleTask.tsv")
lines = read(p)
for grp, base in (("112", 62701), ("113", 62711)):
    n = 0
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if len(f) > 8 and f[2] == grp:
            f[8] = str(base + 2)      # 任务奖
            lines[i] = "\t".join(f)
            n += 1
    assert n == 25, "PuzzleTask 组 %s 行数异常 %d" % (grp, n)
    report.append("ActvPuzzleTask OK: 组 %s 25 行任务奖→%d" % (grp, base + 2))
write(p, lines)

print("== 周年庆 批次6（专属轨 + 拼图 TC）完成 ==")
for x in report:
    print("  +", x)
print("""
提单口径更正（马戏 TC1831 备注实证）：
  集市 ×4  → 有绑定行 → **不提单**
  拼图 ×2  → **TC 即开关（1833/1834），也不提单**（之前我说要提 2 单，错了）
  巡游BP ×2 → ActvType 22 豁免 TC 校验、无绑定行 ⇒ **需要 iGame 部署（2 单）**
  大富翁 ×4 → 各自 1 单（共 4 单）

后续要塞头像框/表情：直接往 62501-62660（BP 三轨）或 62701/62711 族（拼图）追加行，不会波及马戏。
""")
