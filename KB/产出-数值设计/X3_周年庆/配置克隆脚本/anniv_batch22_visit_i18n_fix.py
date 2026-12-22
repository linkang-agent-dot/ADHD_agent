# -*- coding: utf-8 -*-
r"""周年庆 块A 批次22：修「周年庆典之约」(拜访 105607 / ActvVisitPack 5608) 的两处本地化缺陷

## 缺陷从哪来
实机巡检 W1 看到该活动底部写着**「马戏庆典之约」**。逐层反查：
- `ActvOnline` 105607 c2 = 周年庆典之约 ✅
- `ActvVisitPack` 5608 → PackID 211142 ✅（指向没错）
- `Pack` 211142 c35 = 周年庆典之约 ✅
- 🔴 `TXT_Pack_Name_211142` **十六语全是「马戏庆典之约」** —— 克隆 211046 时只改了 tsv 的中文源列，
  i18n 那条整行照搬没动。**运行时读 i18n bytes，不读 tsv 中文列** ⇒ 界面上就是马戏。
- 🔴 `TXT_ActvVisitPack_DailyRewardDesc_5608` **整条不存在**（5607 有）⇒ 每日奖励说明为空。

批次21 的全量本地化审计漏了这两条：它按「周年**新建**的 key」扫，
而 211142 的 key **已存在**（内容错）、5608 的 key **压根没建**（不在新建清单里）⇒ 两类都不在扫描面内。
⇒ 教训：i18n 审计的扫描面必须是「本次涉及的所有 ID」，不是「本次新建的 key」。

## 修法：全部用现成译文拼，零新翻译
1. `TXT_Pack_Name_211142` ← 直接取 `TXT_ActvOnline_ActvName_105607` 的十六语（同一句「周年庆典之约」）
2. `TXT_ActvVisitPack_DailyRewardDesc_5608` ← 取 5607 整行，逐语言把**第一个 `<color=#5C9729>` 标签
   的内容**换成 `TXT_Item_Name_1229`(周年邀请函) 的该语言值。

   ⚠️ 这里踩过一次：一开始想「拿 1213 的道具名**字面替换**」，8 个语言当场断言失败 ——
   句子里用的是**变体说法**而非道具名原形（西 `Invitación al Circo` vs 道具名 `Invitación del Circo`、
   俄 `Приглашение в цирк` vs `Цирковое приглашение`、波 `Zaproszenie do cyrku` vs `Cyrkowe Zaproszenie` …）。
   **字面匹配在屈折语上必然漏**。
   ⇒ 改用**结构定位**：该句固定两个 color 标签，**第一个=邀请函、第二个=樱花**，只换第一个（count=1）。
   语法安全性逐语核过：目标名均为主格，这八句的坑位吃主格/宾格同形，冠词性数也对得上
   （西 una Invitación / 法 une Invitation / 德 eine Jubiläumseinladung / 波 jedno Zaproszenie）。

## ⚠️ 未动的一处（等拍板，见交付报告）
5607/5608 都写「拜访拥有<樱花>门头装扮的酒馆」——因为**周年礼包 211142 卖的确实还是樱花三件套**
（克隆马戏时 Reward 组没换）。文案与配置当前**自洽**，所以本批不动它。
若拍板换套装，必须**同时**改三处：Reward 组 211142 + 本 key + `TXT_RuleTips_Content_16064`。
"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "i18n", "Text__Text.tsv")
L0, LN = 3, 16                                    # 语言列 c3..c18
TAG = re.compile(r"<color=#5C9729>(.*?)</color>", re.S)


def read():
    with io.open(P, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(lines):
    tmp = P + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, P)                            # 原子写，避免半截文件


lines = read()
idx = {}
for i, l in enumerate(lines):
    k = l.split("\t")[0]
    if k.startswith("TXT_") and k not in idx:
        idx[k] = i

for k in ("TXT_Pack_Name_211142", "TXT_ActvOnline_ActvName_105607",
          "TXT_ActvVisitPack_DailyRewardDesc_5607", "TXT_Item_Name_1229"):
    assert k in idx, "缺 key " + k
assert "TXT_ActvVisitPack_DailyRewardDesc_5608" not in idx, "5608 已存在，别重复建"

langs = lines[0].split("\t")[L0:L0 + LN]
report = []

# ---------- 1. TXT_Pack_Name_211142 ← 105607 的十六语 ----------
src = lines[idx["TXT_ActvOnline_ActvName_105607"]].split("\t")
dst = lines[idx["TXT_Pack_Name_211142"]].split("\t")
assert dst[L0] == "马戏庆典之约", "211142 中文不是预期旧值，实为 %r" % dst[L0]
assert src[L0] == "周年庆典之约", "105607 中文不是预期新值，实为 %r" % src[L0]
for j in range(LN):
    assert src[L0 + j].strip(), "105607 第 %s 语为空" % langs[j]
    dst[L0 + j] = src[L0 + j]
lines[idx["TXT_Pack_Name_211142"]] = "\t".join(dst)
report.append("TXT_Pack_Name_211142 十六语「马戏庆典之约」→「周年庆典之约」（取自 105607，零新翻译）")

# ---------- 2. 新建 TXT_ActvVisitPack_DailyRewardDesc_5608 ----------
row = list(lines[idx["TXT_ActvVisitPack_DailyRewardDesc_5607"]].split("\t"))
inv = lines[idx["TXT_Item_Name_1229"]].split("\t")
row[0] = "TXT_ActvVisitPack_DailyRewardDesc_5608"
swaps = []
for j in range(LN):
    name = inv[L0 + j].strip()
    assert name, "第 %s 语的周年邀请函名为空" % langs[j]
    hits = TAG.findall(row[L0 + j])
    assert len(hits) == 2, "第 %s 语 color 标签数为 %d（应为2），句式变了，需人工核" % (langs[j], len(hits))
    swaps.append((langs[j], hits[0], name, hits[1]))
    row[L0 + j] = TAG.sub(lambda m, n=name: "<color=#5C9729>%s</color>" % n,
                          row[L0 + j], count=1)   # count=1 ⇒ 只动第一个，樱花那个不碰
lines.insert(idx["TXT_ActvVisitPack_DailyRewardDesc_5607"] + 1, "\t".join(row))
report.append("TXT_ActvVisitPack_DailyRewardDesc_5608 新建（十六语，只换首个 color 标签内容）")

write(lines)

# ---------- 反查验证：重读磁盘，不信内存 ----------
chk = {l.split("\t")[0]: l.split("\t") for l in read()}
a, b = chk["TXT_Pack_Name_211142"], chk["TXT_ActvVisitPack_DailyRewardDesc_5608"]
assert "马戏" not in "".join(a[L0:L0 + LN]), "211142 仍有马戏残留"
assert a[L0] == "周年庆典之约"
empty = [langs[j] for j in range(LN) if not b[L0 + j].strip()]
assert not empty, "5608 空语言：%s" % empty
bad = [langs[j] for j in range(LN) if len(TAG.findall(b[L0 + j])) != 2]
assert not bad, "5608 标签数被破坏：%s" % bad
assert "周年邀请函" in b[L0] and "马戏" not in b[L0], "5608 中文不对：%r" % b[L0]
assert len(chk) == len(set(chk)), "出现重复 key"

print("== 批次22（拜访本地化修复）完成 ==")
for x in report:
    print("  +", x)
print()
print("  反查(读盘) TXT_Pack_Name_211142：cn=%s ｜ en=%s ｜ jp=%s" % (a[3], a[4], a[13]))
print("  反查(读盘) DailyRewardDesc_5608 逐语替换（首标签 旧→新 ／ 次标签保持）：")
for lg, o, n, keep in swaps:
    print("      %-3s %-28s → %-28s ｜ 次标签=%s" % (lg, o[:28], n[:28], keep[:10]))
print("""
⏸ 未动：文案里的「樱花门头装扮」——周年礼包 211142 卖的确实还是樱花三件套，文案与配置自洽。
   若拍板换套装：Reward 组 211142 + TXT_ActvVisitPack_DailyRewardDesc_5608 + TXT_RuleTips_Content_16064 三处同改。""")
