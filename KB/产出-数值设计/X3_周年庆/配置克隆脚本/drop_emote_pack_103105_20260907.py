# -*- coding: utf-8 -*-
"""撤掉 26周年庆-表情阶梯礼包（用户 2026-09-07 拍板「表情阶梯礼包干掉」）。

撤：AO 103105 / ChainPack 710 / Pack 81326-81328 / Reward 组 81326-81328(7行)
    / 累充白名单 100601 field[49] 里的 81326|81327|81328 / 相关 i18n(5 行)
保留：Emoticons 260-262 / Item 15477-15479 / 蛋糕挂签到W3第7天的 Reward 行 16103506
      （表情本体要投进通行证，签到位用户选了 A 保持不动）
"""
from __future__ import annotations
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WT = r"C:/x3/gdconfig-emote-pack"


def load(rel):
    p = os.path.join(WT, rel)
    with io.open(p, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    trailing = lines and lines[-1] == ""
    if trailing:
        lines = lines[:-1]
    return p, [l.split("\t") for l in lines], nl, trailing


def save(p, rows, nl, trailing, label):
    out = nl.join("\t".join(r) for r in rows) + (nl if trailing else "")
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    os.replace(tmp, p)
    print("  %-34s %s" % (os.path.basename(p), label))


# ---- ActvOnline: 删 103105 + 白名单去掉 3 个包 ----
p, rows, nl, tr = load("tsv/ActvOnline__ActvOnline.tsv")
before = len(rows)
rows = [r for r in rows if not (len(r) > 0 and r[0] == "103105")]
assert len(rows) == before - 1, "AO 103105 没删掉或删多了"
for r in rows:
    if len(r) > 49 and r[0] == "100601":
        wl = [x for x in r[49].split("|") if x and x not in ("81326", "81327", "81328")]
        n0 = len(r[49].split("|"))
        r[49] = "|".join(wl)
        print("  累充白名单 100601: %d → %d 个包" % (n0, len(wl)))
save(p, rows, nl, tr, "删 AO 103105 + 白名单撤 3 包")

# ---- ChainPack 710 ----
p, rows, nl, tr = load("tsv/Pack__ChainPack.tsv")
before = len(rows)
rows = [r for r in rows if not (len(r) > 0 and r[0] == "710")]
assert len(rows) == before - 1
save(p, rows, nl, tr, "删 ChainPack 710")

# ---- Pack 81326-81328 ----
p, rows, nl, tr = load("tsv/Pack__Pack.tsv")
kill = {"81326", "81327", "81328"}
before = len(rows)
rows = [r for r in rows if not (len(r) > 0 and r[0] in kill)]
assert len(rows) == before - 3, "Pack 删了 %d 行" % (before - len(rows))
save(p, rows, nl, tr, "删 Pack 81326-81328")

# ---- Reward 组 81326-81328（7 行）；保留 16103506（蛋糕→签到）----
p, rows, nl, tr = load("tsv/Reward__Reward.tsv")
kill_g = {"81326", "81327", "81328"}
before = len(rows)
rows = [r for r in rows if not (len(r) > 1 and r[1] in kill_g)]
removed = before - len(rows)
assert removed == 7, "Reward 应删 7 行，实删 %d" % removed
keep = [r for r in rows if len(r) > 0 and r[0] == "16103506"]
assert len(keep) == 1, "蛋糕那行 16103506 被误删了！"
save(p, rows, nl, tr, "删 Reward 组 81326-81328（7 行）· 蛋糕行 16103506 保留 ✓")

# ---- i18n：撤礼包相关 key，保留 Item / Emoticons ----
p, rows, nl, tr = load("tsv/i18n/Text__Text.tsv")
kill_keys = {
    "TXT_ActvOnline_ActvName_103105", "TXT_Pack_Name_81326", "TXT_Pack_Name_81327",
    "TXT_Pack_Name_81328", "TXT_ActvOnline_ActvDesc_103105",
    "TXT_Pack_Desc_81326", "TXT_Pack_Desc_81327", "TXT_Pack_Desc_81328",
}
keep_keys = {"TXT_Item_Name_15477", "TXT_Item_Desc_15477", "TXT_Emoticons_Name_260",
             "TXT_Emoticons_Name_261", "TXT_Emoticons_Name_262"}
before = len(rows)
out = []
for r in rows:
    ks = set(r[0].split("|")) if r and r[0] else set()
    if ks and ks <= kill_keys:
        continue
    assert not (ks & kill_keys), "有一行同时含要撤和要留的 key，需手工处理: %s" % r[0]
    out.append(r)
rows = out
print("  i18n 删 %d 行" % (before - len(rows)))
have = {k for r in rows if r and r[0] for k in r[0].split("|")}
assert keep_keys <= have, "要保留的 i18n key 被误删: %s" % (keep_keys - have)
assert not (kill_keys & have), "还有残留的礼包 key: %s" % (kill_keys & have)
save(p, rows, nl, tr, "撤礼包 i18n（5 行）· Item/Emoticons 的 key 全保留 ✓")

print("\n=== 保留项复核 ===")
_, em, _, _ = load("tsv/Emoticons__Emoticons.tsv")
print("  Emoticons 260/261/262:", [r[0] for r in em[6:] if len(r) > 0 and r[0] in ("260", "261", "262")])
_, it, _, _ = load("tsv/Item__Item.tsv")
print("  Item 15477/78/79:", [r[0] for r in it[6:] if len(r) > 0 and r[0] in ("15477", "15478", "15479")])
print("\nDONE")
