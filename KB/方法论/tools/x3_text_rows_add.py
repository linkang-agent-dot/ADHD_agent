# -*- coding: utf-8 -*-
"""往 X3 Text__Text.tsv 安全插入文案行（新活动 / 新礼包的自动 key 用）。
- 只做物理插行，不经 csv.writer（防止把别的行里的裸引号重新转义）。
- 新行按「锚点行」的实际列数补空（表里同时存在 19 / 27 / 28 列的行，别写死）。
- 写前断言：锚点 key 恰好 1 行、新 key 全部不存在。
用法：
  python x3_text_rows_add.py --repo <worktree>/gdconfig --after TXT_ActvOnline_ActvDesc_101410 --rows rows.tsv [--dry-run]
rows.tsv：每行 = key<TAB>AI<TAB><空><TAB>cn<TAB>en<TAB>…（与 Text 表同序：cn en sp fr id de kr zh ru ua jp it pl po tr th），UTF-8。
  也可以用「=COPY:<已有key>」整行抄某个已有 key 的译文，例如：TXT_ActvLogin_Name_497<TAB>=COPY:TXT_Item_Name_1214
"""
import argparse, io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True, help="gdconfig 目录（worktree 下的 gdconfig）")
ap.add_argument("--after", required=True, help="锚点 key，新行插在它后面")
ap.add_argument("--rows", required=True, help="待插入行的 tsv 文件")
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
P = os.path.join(a.repo, "tsv", "i18n", "Text__Text.tsv")
lines = io.open(P, encoding="utf-8", newline="").read().split("\n")
def find(key):
    hit = [i for i, l in enumerate(lines) if l.startswith(key + "\t")]
    assert len(hit) == 1, "key %s 命中 %d 行" % (key, len(hit))
    return hit[0]
anchor = find(a.after)
width = len(lines[anchor].split("\t"))
new = []
for raw in io.open(a.rows, encoding="utf-8").read().splitlines():
    if not raw.strip():
        continue
    cells = raw.split("\t")
    key = cells[0]
    assert not any(l.startswith(key + "\t") for l in lines), key + " 已存在"
    if len(cells) == 2 and cells[1].startswith("=COPY:"):
        src = lines[find(cells[1][6:])].split("\t")
        cells = [key, "AI", ""] + src[3:]
    assert len(cells) <= width, "%s 有 %d 列，超过锚点行 %d 列" % (key, len(cells), width)
    new.append("\t".join(cells + [""] * (width - len(cells))))
print("锚点 %s（第 %d 行，%d 列）后插入 %d 行：" % (a.after, anchor + 1, width, len(new)))
for n in new:
    print("  " + n[:100])
if a.dry_run:
    print("[dry-run] 未写盘"); sys.exit(0)
lines[anchor + 1:anchor + 1] = new
io.open(P, "w", encoding="utf-8", newline="").write("\n".join(lines))
print("[OK] 已写入 %s" % P)
