# -*- coding: utf-8 -*-
"""X3 `tsv/i18n/Text__Text.tsv` 「整文件重写」损伤体检（对比 base ref）。

为什么要它：功能分支常把整份 Text 表从别处（旧快照 / 导出工具 / 翻译平台回填）
**整文件重写**带过来，而不是「基于 dev 版只追加自己的 key」。结果是功能配置
全绿、导表 exit 0、xref 0 错、i18n_check 也基本不报，但存量译文被静默打坏——
2026-09-08 MR603（女神奇观印章）实测一次踩满 5 类：22 行 16 语被清空（cn 还在，
肉眼完全看不出）、1 行垃圾行、50 行首尾引号被剥、29 行译文回退到旧文案、
复活 20 个已被 dev/master revert 掉的皮肤礼包 key。

**这 5 类没有任何一条会被现有闸门拦下**，只能靠和 base ref 逐格对比。

实测基线（回归用）：`--base origin/dev --head 3cd66e9c`（tmp/mr603）应得
cleared 22 key/7 行、garbage 1 行、revived 24 key/15 行、dropped 0；
unquoted 260 格/20 行、changed 2326 格/98 行——后两类是**原始候选**，
人工三分类后落到「50 处剥引号 / 29 行真回退」，别把工具数字直接当结论。

口径：cleared/unquoted/changed 按 (key, 语言) **格**计数，首列 `|` 打包多 key
会把 1 个物理行放大成上百格，所以命中数远大于肉眼看到的行数——两个数都打印。

坑位（写这个工具时踩过的，别再踩）：
  1. `Text__Text.tsv` 表头只有 **4 行**（data 从 idx4），不是别的配置表的 6 行；
     按 6 行读会把两行真数据当表头吃掉，进而假报「丢 key」。
  2. 首列是 `|` 打包多 key，判存在/比对必须先 split('|')。
  3. 格内有真换行 => 必须 csv-aware 读（`csv.reader(delimiter='\t')`），
     `split('\t')` 会把一行拆成好几行，正是「整文件重写」把这些格截断的同一个原因。
  4. 表头四行列数不齐（19/19/27/13），语言名要从第 3 行（idx2，中文名）取，
     不够的列用序号兜底。
  5. 别用 shell heredoc 落地/改这个脚本：Git Bash on Windows 的 CRLF 会让结束
     标记匹配不上，报 "unexpected EOF"。用 Write 工具直接写文件。

用法（gdconfig 仓 / worktree 根目录）：
    python x3_text_rewrite_audit.py --base origin/dev
    python x3_text_rewrite_audit.py --base origin/dev --head HEAD   # 比已提交版本
    python x3_text_rewrite_audit.py --base origin/qa --only cleared,revived
    python x3_text_rewrite_audit.py --base origin/dev --max 200     # 放开每类明细条数

退出码：0=无损伤；1=有损伤（可挂 CI / pre-push）。
"""
import argparse, collections, csv, io, os, re, subprocess, sys, glob

sys.stdout.reconfigure(encoding="utf-8")

TEXT_PATH = "tsv/i18n/Text__Text.tsv"
HEADER_ROWS = 4          # Text 表就是 4 行，别抄别的表的 6
LANG_NAME_ROW = 2        # idx2 = 中文名行（语言名最全）
KEY_COL = 0
FIRST_LANG_COL = 3
KEY_RE = re.compile(r"^(TXT_|Text_|LC_|lc_)")
CHECKS = ["cleared", "garbage", "unquoted", "changed", "revived", "dropped"]


def git_show(repo, ref, path):
    r = subprocess.run(["git", "-C", repo, "show", "{}:{}".format(ref, path)],
                       capture_output=True)
    if r.returncode:
        sys.exit("[FATAL] git show {}:{} 失败: {}".format(
            ref, path, r.stderr.decode("utf8", "replace")[:300]))
    return r.stdout.decode("utf-8", "replace")


def load(repo, ref, path):
    """ref=None 读工作区。返回 (rows, key->(物理行号, row), garbage_rows)。"""
    if ref is None:
        with open(os.path.join(repo, path), encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f, delimiter="\t"))
    else:
        rows = list(csv.reader(io.StringIO(git_show(repo, ref, path)), delimiter="\t"))
    idx, garbage = {}, []
    for n, row in enumerate(rows[HEADER_ROWS:], start=HEADER_ROWS):
        if not row or not row[KEY_COL].strip():
            continue
        toks = [t.strip() for t in row[KEY_COL].split("|") if t.strip()]
        good = [t for t in toks if KEY_RE.match(t)]
        if not good:
            # key 列整格都不像 key => 上一行多行 cell 被换行截断后掉下来的尾巴
            garbage.append((n + 1, row[KEY_COL][:120]))
            continue
        for t in good:
            idx.setdefault(t, (n + 1, row))
    return rows, idx, garbage


def lang_names(rows):
    hdr = rows[LANG_NAME_ROW] if len(rows) > LANG_NAME_ROW else []
    width = max((len(r) for r in rows[HEADER_ROWS:HEADER_ROWS + 50]), default=0)
    return [hdr[i] if i < len(hdr) and hdr[i] else "col{}".format(i) for i in range(width)]


def cell(row, i):
    return row[i].strip() if i < len(row) else ""


def lname(langs, i):
    return langs[i] if i < len(langs) else "col{}".format(i)


# ---- 复活 key 的宿主行反查 -------------------------------------------------
def build_sheet_index(repo):
    m = {}
    for p in glob.glob(os.path.join(repo, "tsv", "**", "*__*.tsv"), recursive=True):
        sheet = os.path.basename(p).rsplit("__", 1)[1][:-4]
        m.setdefault(sheet, p)
    return m


_ID_CACHE = {}


def host_ids(path):
    if path in _ID_CACHE:
        return _ID_CACHE[path]
    ids = set()
    try:
        with open(path, encoding="utf-8", newline="") as f:
            for n, row in enumerate(csv.reader(f, delimiter="\t")):
                if n < 6 or not row:      # 普通配置表 6 行表头
                    continue
                if row[0].strip():
                    ids.add(row[0].strip())
    except OSError:
        pass
    _ID_CACHE[path] = ids
    return ids


def host_missing(key, sheets):
    """key 形如 TXT_{Sheet}_{Field}_{ID}。返回 (是否缺宿主, 说明)。"""
    m = re.match(r"^TXT_([A-Za-z0-9]+)_(.+)_(\d+)$", key)
    if not m:
        return None, "非 TXT_{Sheet}_{Field}_{ID} 形态，人工判"
    sheet, _field, rid = m.groups()
    path = sheets.get(sheet)
    if not path:
        return None, "宿主表 {} 未找到，人工判".format(sheet)
    return (rid not in host_ids(path)), "{}.{}".format(sheet, rid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="基线 ref，通常 origin/dev")
    ap.add_argument("--head", default=None, help="被审 ref；缺省=读工作区")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--path", default=TEXT_PATH)
    ap.add_argument("--only", default="", help="逗号分隔，只跑部分检查：" + ",".join(CHECKS))
    ap.add_argument("--max", type=int, default=40, help="每类明细最多打印几条")
    a = ap.parse_args()
    run = set(x.strip() for x in a.only.split(",") if x.strip()) or set(CHECKS)
    bad_names = run - set(CHECKS)
    if bad_names:
        sys.exit("[FATAL] --only 未知检查项: {}".format(",".join(sorted(bad_names))))

    b_rows, base, b_garbage = load(a.repo, a.base, a.path)
    h_rows, head, h_garbage = load(a.repo, a.head, a.path)
    # 只报「本批新增」的垃圾行：base 自己就带一批存量非法 key 行（2026-09-08 实测
    # origin/dev 有 30 行），不减基线会把存量当成本批损伤（实测 31 → 真实 1）。
    b_pool = collections.Counter(t for _n, t in b_garbage)
    garbage = []
    for n, t in h_garbage:
        if b_pool[t] > 0:
            b_pool[t] -= 1
        else:
            garbage.append((n, t))
    langs = lang_names(h_rows)
    src = a.head or "工作区"
    print("== Text 整文件重写体检 ==  base={}  head={}".format(a.base, src))
    print("   base {} key / {} 物理行   head {} key / {} 物理行\n".format(
        len(base), len(b_rows), len(head), len(h_rows)))

    hits = {}

    def report(name, title, items, fmt):
        hits[name] = len(items)
        flag = "[BAD]" if items else "[ OK]"
        # 口径提示：首列 `|` 打包多 key，一个物理行可展开成上百个 key，
        # 所以「命中数」是格级、会远大于人工肉眼数的行数。两个都给出来。
        nrows = len(set(t[0] for t in items))
        span = "  ({} 命中 / {} 物理行)".format(len(items), nrows) if len(items) != nrows else ""
        print("{} [{}] {}: {}{}".format(flag, name, title, len(items), span))
        for it in items[:a.max]:
            print("     " + fmt(it))
        if len(items) > a.max:
            print("     … 另 {} 条（--max 放开）".format(len(items) - a.max))
        print()

    common = [k for k in head if k in base]

    if "cleared" in run:
        out = []
        for k in common:
            brow, hrow = base[k][1], head[k][1]
            lost = [lname(langs, i)
                    for i in range(FIRST_LANG_COL, max(len(brow), len(hrow)))
                    if cell(brow, i) and not cell(hrow, i)]
            if lost:
                out.append((head[k][0], k, lost))
        report("cleared", "译文被清空（base 有值→head 空，cn 常还在故肉眼不可见）",
               out, lambda t: "L{:<6} {}  丢 {} 语: {}".format(
                   t[0], t[1], len(t[2]), ",".join(t[2][:8])))

    if "garbage" in run:
        report("garbage", "垃圾行（key 列不含合法 key，多为上一行多行 cell 被截断的尾巴）",
               garbage, lambda t: "L{:<6} {!r}".format(t[0], t[1]))

    if "unquoted" in run:
        out = []
        for k in common:
            brow, hrow = base[k][1], head[k][1]
            for i in range(FIRST_LANG_COL, max(len(brow), len(hrow))):
                bv, hv = cell(brow, i), cell(hrow, i)
                if len(bv) >= 2 and bv[0] == '"' and bv[-1] == '"' and hv == bv[1:-1]:
                    out.append((head[k][0], k, lname(langs, i), bv[:40]))
        report("unquoted", "首尾半角引号被剥掉", out,
               lambda t: "L{:<6} {}  [{}]  {}".format(t[0], t[1], t[2], t[3]))

    if "changed" in run:
        out = []
        for k in common:
            brow, hrow = base[k][1], head[k][1]
            for i in range(FIRST_LANG_COL, max(len(brow), len(hrow))):
                bv, hv = cell(brow, i), cell(hrow, i)
                if bv and hv and bv != hv and hv != bv.strip('"'):
                    out.append((head[k][0], k, lname(langs, i), bv[:34], hv[:34]))
        report("changed", "译文内容变更（需人工判是术语迁移还是回退到旧快照）", out,
               lambda t: "L{:<6} {}  [{}]  {!r} → {!r}".format(t[0], t[1], t[2], t[3], t[4]))

    if "revived" in run:
        sheets = build_sheet_index(a.repo)
        out = []
        for k in head:
            if k in base:
                continue
            miss, note = host_missing(k, sheets)
            if miss:
                out.append((head[k][0], k, note))
        report("revived", "复活的孤儿 key（head 新增、base 无，且宿主配置行在 head 不存在）",
               out, lambda t: "L{:<6} {}  宿主 {} 不存在".format(t[0], t[1], t[2]))

    if "dropped" in run:
        out = [(base[k][0], k) for k in base if k not in head]
        report("dropped", "key 整条消失（base 有 head 无）", out,
               lambda t: "baseL{:<6} {}".format(t[0], t[1]))

    bad = sum(hits.values())
    print("=" * 60)
    if bad:
        print("结论：检出 {} 处损伤，建议打回重做（取 base 版 + 只追加本批新 key）".format(bad))
    else:
        print("结论：未检出整文件重写损伤")
    print("     判据：本工具只看「相对 base 的存量损伤」，不校验本批新增 key 的质量（那走 i18n_check）")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
