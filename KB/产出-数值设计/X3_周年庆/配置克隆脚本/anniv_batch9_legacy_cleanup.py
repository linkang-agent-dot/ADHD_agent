# -*- coding: utf-8 -*-
"""周年庆 块A 批次9：收口扫描抓出的三类残留修复（`anniv_scan_blockA.py` 48 个问题）

## ① 中文名 / 描述的源节日残留（15 个 AO）
克隆时只改了 ID / 引用列，**c2 ActvName 与 c3 ActvDesc 的中文一个没改**：
福箱还叫「马戏福箱」、珍宝集市「消耗马戏勋章」、拼图叫「美人鱼的梦境」（那还是深海的名字、马戏也没改）、
外圈内圈描述里写着「赢梦幻旋转木马、前5名获欢庆之星头衔」。
i18n 是按 AO id 自动生成 key 的，所以**这两列就是翻译的源文本**，不改=翻译出来全是马戏。

## ② MailID 空（9 个 AO）
克隆源 101343 珍宝集市 / 101344 巡游集市 / 101829 拼图 / 103102 门票阶梯 **本身 MailID 就是空的**
（块B 早就提醒过这个坑）。服务端 4 处 `MailID<=0` 直接 continue → **未领奖静默吞**。全部补 101109。

## ③ 🔴 外圈内圈榜奖 8 组是马戏专属件（batch8 我误判成「通用件」直接复用了）
`Reward 81901-81908` 实际内容：
  - `82006 欢庆之星（头衔）` —— **马戏头衔**（Top1-4 都发）
  - `81152 / 81156 / 81154 梦幻旋转木马（永久 / 30天 / 7天）` —— **马戏岛屿皮**
照原样上线 = 周年寻宝 Top100 发马戏的头衔和岛屿皮（must-check 头号坑）。
⇒ 克隆成周年专属组 **62801-62808**：
  - 头衔 `82006` → **`82012 星辉之冠`**（块A 已建）
  - 岛屿皮 `81152/81154/81156` → **整行丢掉**（周年海妖主城皮未建，按 D8-c 不顶位；
    81111 已被内圈大奖和 W1 集市各占一次，不能再第三次复用）
  - 加速件原样保留
  - `RankRewardSlotCfg` 榜 2014 的 8 档重指到新组
⚠️ 后果：榜奖目前只有「头衔 + 加速」，**头部名次的岛屿皮缺着**，是故意留响的缺口。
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


def tail_split(lines):
    if lines and lines[-1] == "":
        return lines[:-1], [""]
    return lines, []


report = []

# ============================================================
# ① + ② AO 中文名/描述去残留 + 补 MailID
# ============================================================
# AO -> (新 c2 名, 新 c3 描述)
TEXT = {
    "101031": ("周年福箱", "开启周年福箱，有机会赢取周年庆典珍稀外显！"),
    "101032": ("周年福箱", "开启周年福箱，有机会赢取周年庆典珍稀外显！"),
    "101346": ("周年珍宝集市", "消耗周年纪念勋章，兑换珍稀道具与外显！"),
    "101347": ("周年珍宝集市", "消耗周年纪念勋章，兑换珍稀道具与外显！"),
    "101348": ("巡航珍宝集市", "消耗航海代币，兑换珍稀道具与外显！"),
    "101349": ("巡航珍宝集市", "消耗航海代币，兑换珍稀道具与外显！"),
    "101350": ("巡航珍宝集市", "消耗航海代币，兑换珍稀道具与外显！"),
    "101351": ("巡航珍宝集市", "消耗航海代币，兑换珍稀道具与外显！"),
    "101833": ("星海拼图", "点亮星海拼图，集齐星图赢取珍稀奖励！"),
    "101834": ("星海拼图", "点亮星海拼图，集齐星图赢取珍稀奖励！"),
    "102257": ("巡航通行证", "参与周年巡航，解锁通行证豪华奖励！"),
    "102258": ("巡航通行证", "参与周年巡航，解锁通行证豪华奖励！"),
    "103103": ("周年寻宝", "转动外圈赢钻石，抽中彩虹星开启内圈，直抽终极大奖！"),
    "103104": ("寻宝门票特惠", "限时阶梯礼包，逐档解锁周年寻宝券，超值入手！"),
}
MAILID = "101109"
p = T("ActvOnline__ActvOnline.tsv")
lines = read(p)
n_text = n_mail = 0
LEGACY = ("马戏", "美人鱼", "深海", "circus")
for i, ln in enumerate(lines):
    f = ln.split("\t")
    if not f or f[0] not in TEXT and f[0] != "102809":
        continue
    changed = False
    if f[0] in TEXT:
        name, desc = TEXT[f[0]]
        if f[2] != name or f[3] != desc:
            f[2], f[3] = name, desc
            n_text += 1
            changed = True
    at = f[5].strip()
    if at != "8" and not f[17].strip():
        f[17] = MAILID
        n_mail += 1
        changed = True
    if changed:
        lines[i] = "\t".join(f)
write(p, lines)
report.append("AO 中文名/描述去残留 %d 行；MailID 补 101109 %d 行" % (n_text, n_mail))

# 复验：新 AO 行里不该再有源节日词
lines = read(p)
left = []
for ln in lines:
    f = ln.split("\t")
    if f and (f[0] in TEXT or f[0] == "102809"):
        j = "\t".join(f[:5])          # 只看备注/名/描述这几列
        for w in LEGACY:
            if w in j:
                left.append("%s 含 %r" % (f[0], w))
report.append("残留复验：%s" % ("✅ 0 条" if not left else "🔴 仍有 " + ", ".join(left)))

# ============================================================
# ③ 榜奖 8 组克隆成周年专属 62801-62808
# ============================================================
DROP_SKIN = {"81152", "81154", "81156"}       # 马戏岛屿皮，未建周年对应件 → 不顶位
TITLE_SWAP = {"82006": ("82012", "星辉之冠（头衔）")}
p = T("Reward__Reward.tsv")
lines = read(p)
lines, tail = tail_split(lines)
src = defaultdict(list)
for ln in lines:
    f = ln.split("\t")
    if len(f) > 5 and f[1] in {str(x) for x in range(81901, 81909)}:
        src[f[1]].append(f)
assert len(src) == 8, "源榜奖组数异常 %d" % len(src)
exist = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
NEWG = {str(81901 + k): str(62801 + k) for k in range(8)}
for g in NEWG.values():
    assert g not in exist, "Reward 组已存在 " + g
rid = 16103200
new, dropped = [], []
for oldg in sorted(src, key=int):
    newg = NEWG[oldg]
    for r0 in src[oldg]:
        if r0[3] in DROP_SKIN:
            dropped.append("%s 丢弃 %s(%s)" % (newg, r0[3], r0[4]))
            continue
        r = list(r0)
        r[0] = str(rid)
        r[1] = newg
        if r[3] in TITLE_SWAP:
            r[3], r[4] = TITLE_SWAP[r[3]]
        if len(r) > 14:
            r[14] = str(rid)
        new.append("\t".join(r))
        rid += 1
lines.extend(new)
write(p, lines + tail)
report.append("Reward OK: 榜奖专属组 62801-62808 共 %d 行（头衔 82006→82012；马戏岛屿皮 %d 行已丢）"
              % (len(new), len(dropped)))

# RankRewardSlotCfg 榜 2014 重指
p = T("Rank__RankRewardSlotCfg.tsv")
lines = read(p)
n = 0
for i, ln in enumerate(lines):
    f = ln.split("\t")
    if len(f) > 4 and f[1] == "2014":
        assert f[4] in NEWG, "榜 2014 档位指向非预期组 %s" % f[4]
        f[4] = NEWG[f[4]]
        lines[i] = "\t".join(f)
        n += 1
assert n == 8, "榜 2014 档位数异常 %d" % n
write(p, lines)
report.append("RankRewardSlotCfg OK: 榜 2014 的 8 档已重指 62801-62808")

print("== 周年庆 批次9（残留清理）完成 ==")
for x in report:
    print("  +", x)
for d in dropped:
    print("    -", d)
print("""
🔴 故意留响的缺口（D8-c：未建的外显不顶位）：
   周年寻宝榜奖现在只有「星辉之冠头衔 + 加速件」，**头部名次的岛屿皮缺着**
   —— 应为新周年海妖主城皮，未建 ID。建好后往 62801-62806（永久档）/ 62807（30天）/ 62808（7天）补行。

⚠️ 教训：batch8 我把 81901-81908 判成「通用件」直接复用，**没实查内容**。
   实际全是 82006 马戏头衔 + 81152/81154/81156 马戏岛屿皮。
   ⇒ 「复用共享 Reward 组」之前必须 dump 内容逐行看，别靠组号或用途猜。
""")
