# -*- coding: utf-8 -*-
r"""周年庆 块A 批次24：补 `TXT_ActvGroup_MainEntranceName_148`（HUD 上「周年狂欢」的名字）

## 问题
`ActvOnline__ActvGroup.tsv` 第 148 行（周年狂欢）的 c2 入口名称是有的，
但**运行时读 i18n bytes，不读 tsv 中文列** —— 而 `TXT_ActvGroup_MainEntranceName_148`
**在 i18n 里整条不存在** ⇒ HUD 图标下面的名字是空的。

对照：
- 组 147「周年巡航」✅ 有 key（所以它显示正常）
- 组 144「马戏节」✅ 有
- 组 146「尼罗航行」🔴 **也没有** —— 那是已跑完的旧节日，本批不动，只记录

## 修法：组合两条现成译文的词根，零新翻译
「周年狂欢」= 周年 + 狂欢，两半在库里都有现成的：
- 「周年」构词 ← `TXT_ActvGroup_MainEntranceName_147`（周年巡航 / Anniversary Voyage / …）
- 「狂欢」词根 ← `TXT_ActvGroup_MainEntranceName_105`（愚人节狂欢 / April Fool's Carnival / …）
  ★ 这条是**同表同字段**的先例（`<节日>狂欢` 做 ActvGroup 入口名），结构完全对得上。

俄/乌两语的 105 走的是意译（Апрельская шалость / Квітнева витівка），没有 carnival 词根，
⇒ 用标准词 карнавал / карнавал，并按**阳性**做形容词变格：
   Юбилейный карнавал / Ювілейний карнавал（不是 Юбилейное，那是中性，配 плавание 用的）。
土耳其取 105 的 Şenliği（节庆/欢庆），泰语取 105 的 งานรื่นเริง（欢庆活动）。

⚠️ 全部十六语都是**从库内既有串取词根再按各语语法拼**，不是让模型现翻。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
P = os.path.join(REPO, "tsv", "i18n", "Text__Text.tsv")
L0, LN = 3, 16
KEY = "TXT_ActvGroup_MainEntranceName_148"
SRC_ANNIV = "TXT_ActvGroup_MainEntranceName_147"     # 周年巡航
SRC_CARNI = "TXT_ActvGroup_MainEntranceName_105"     # 愚人节狂欢

# 十六语「周年狂欢」——词根来源标在注释里
VALUES = [
    "周年狂欢",                      # cn
    "Anniversary Carnival",         # en  147:Anniversary + 105:Carnival
    "Carnaval de Aniversario",      # sp  105:Carnaval + 147:de Aniversario
    "Carnaval d'Anniversaire",      # fr  105:Carnaval + 147:d'Anniversaire
    "Pesta Anniversary",            # id  105:Pesta + 147:Anniversary
    "Jubiläumskarneval",            # de  147:Jubiläums- + 105:Karneval（德语复合词，同 Jubiläumsreise 构法）
    "주년 카니발",                    # kr  147:주년 + 105:카니발
    "週年狂歡",                      # zh
    "Юбилейный карнавал",           # ru  карнавал 阳性 ⇒ Юбилейный（147 的 Юбилейное 是中性，配 плавание）
    "Ювілейний карнавал",           # ua  同上，阳性
    "アニバーサリーカーニバル",            # jp  147:アニバーサリー + 105:カーニバル
    "Carnevale dell'Anniversario",  # it  105:Carnevale + 147:dell'Anniversario
    "Rocznicowy Karnawał",          # pl  147:Rocznicowy + 105:Karnawał（karnawał 阳性，形容词同形）
    "Carnaval de Aniversário",      # po  105:Carnaval + 147:de Aniversário
    "Yıl Dönümü Şenliği",           # tr  147:Yıl Dönümü + 105:Şenliği
    "งานรื่นเริงครบรอบ",                  # th  105:งานรื่นเริง + 147:ครบรอบ
]


def read():
    with io.open(P, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


lines = read()
idx = {}
for i, l in enumerate(lines):
    k = l.split("\t")[0]
    if k.startswith("TXT_") and k not in idx:
        idx[k] = i

assert KEY not in idx, "%s 已存在，别重复建" % KEY
for k in (SRC_ANNIV, SRC_CARNI):
    assert k in idx, "缺参照 key " + k

langs = lines[0].split("\t")[L0:L0 + LN]
assert len(VALUES) == LN, "译文 %d 条 != 语言 %d 列" % (len(VALUES), LN)

tmpl = lines[idx[SRC_ANNIV]].split("\t")
row = list(tmpl)                                      # 借 147 的整行做模板（列数/尾部空列一致）
row[0] = KEY
for j in range(LN):
    assert VALUES[j].strip(), "第 %s 语为空" % langs[j]
    row[L0 + j] = VALUES[j]
lines.insert(idx[SRC_ANNIV] + 1, "\t".join(row))

tmp = P + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write("\n".join(lines))
os.replace(tmp, P)                                    # 原子写

# ---------- 反查：读盘 ----------
chk = {}
for l in read():
    k = l.split("\t")[0]
    if k not in chk:
        chk[k] = l.split("\t")
a = chk[KEY]
assert len(a) == len(tmpl), "列数不一致 %d vs %d" % (len(a), len(tmpl))
empty = [langs[j] for j in range(LN) if not a[L0 + j].strip()]
assert not empty, "空语言：%s" % empty
b147 = chk[SRC_ANNIV]
same = [langs[j] for j in range(LN) if a[L0 + j] == b147[L0 + j]]
assert not same, "以下语言与 147 完全相同，八成没改到：%s" % same

print("== 批次24（组148 HUD 名字）完成 ==")
print("  + 新建 %s（十六语，词根取自 147 周年巡航 + 105 愚人节狂欢）" % KEY)
print()
print("  反查(读盘)：")
for j in range(LN):
    print("     %-3s %-30s   （147=%s）" % (langs[j], a[L0 + j], b147[L0 + j]))
print("""
📌 顺带记录，本批未动：`TXT_ActvGroup_MainEntranceName_146`（尼罗航行）**同样缺失**，
   意味着那个组的 HUD 名字也是空的。尼罗是已跑完的旧节日，不在本次范围，交给用户定要不要一起补。""")
