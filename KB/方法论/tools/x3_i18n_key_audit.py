# -*- coding: utf-8 -*-
"""X3 配置表「填了中文母版但没建 i18n key」全表体检。

为什么要它：配置表里填中文字面量，运行时按 `TXT_{Sheet}_{Field}_{ID}` 去 Text 表取译文；
key 不存在 ⇒ **取到空串、零报错** ⇒ 界面空白。2026-08-26 实战：10 个道具
（海妖地牢 3 头像框+3 头衔、周年庆 4 互动信物）名字/描述/获取提示全空白就是这个。

判据（避免误报的关键）：**不猜哪些字段要本地化，从库里学**——
某表某字段只要已有 `TXT_{Sheet}_{Field}_*` key，就说明它是本地化字段；
再按「该字段有中文母版的 id 里已建 key 的占比」当覆盖率，只对覆盖率 >= --min-cov 的字段报缺失
（覆盖率低=这个字段本来就只有少数 id 需要文本，逐个报会刷屏）。

用法（gdconfig 仓 / worktree 根目录）：
    python x3_i18n_key_audit.py                        # 扫默认重点表
    python x3_i18n_key_audit.py --tables Item Pack     # 只扫指定表（文件名 __ 后半段）
    python x3_i18n_key_audit.py --all                  # 全仓扫（慢）
    python x3_i18n_key_audit.py --ids 80200 82008      # 只看这些 id
☠ Text 表首列是 `|` 打包多 key，判存在必须拆开比。
☠ 配置表前 6 行可能含跨行 cell（Item/ActvOnline/Pack），必须 csv-aware 读，
   直接 split('\t') 会把表头行认错（实战踩过：表头读成 '3=原材料'）。
"""
import argparse, csv, io, os, sys, glob

sys.stdout.reconfigure(encoding="utf-8")
TEXT = os.path.join("tsv", "i18n", "Text__Text.tsv")
DEFAULT = ["Item", "PlayerTitle", "PersonalizeAvatarFrameCfg", "MemorialCard", "Pack", "ActvOnline"]
HEADER_ROW, DATA_ROW = 5, 6


def load_keys():
    keys = set()
    with io.open(TEXT, encoding="utf-8") as f:
        for ln in f:
            for k in ln.split("\t", 1)[0].split("|"):
                k = k.strip()
                if k:
                    keys.add(k)
    return keys


def sheet_of(path):
    base = os.path.basename(path)[:-4]
    return base.split("__", 1)[1] if "__" in base else base


def audit(path, keys, ids=None, min_cov=0.5):
    sheet = sheet_of(path)
    prefix = "TXT_%s_" % sheet
    fields = set()
    for k in keys:
        if k.startswith(prefix):
            rest = k[len(prefix):]
            if "_" in rest:
                fld, tail = rest.rsplit("_", 1)
                if tail.isdigit():
                    fields.add(fld)
    if not fields:
        return []
    try:
        rows = list(csv.reader(io.open(path, encoding="utf-8"), delimiter="\t"))
    except Exception as e:
        print("  [skip] %s 读取失败 %s" % (path, e))
        return []
    if len(rows) <= DATA_ROW:
        return []
    hdr = rows[HEADER_ROW]
    colof = {h: i for i, h in enumerate(hdr) if h}
    out = []
    for fld in sorted(fields):
        c = colof.get(fld)
        if c is None:
            continue
        have = miss = 0
        pend = []
        for r in rows[DATA_ROW:]:
            if not r or not r[0][:1].isdigit():
                continue
            if c >= len(r) or not r[c].strip():
                continue
            if keys and ("TXT_%s_%s_%s" % (sheet, fld, r[0])) in keys:
                have += 1
            else:
                miss += 1
                pend.append((r[0], r[c].strip()))
        tot = have + miss
        if not tot:
            continue
        cov = have / float(tot)
        if cov < min_cov:
            continue
        for rid, src in pend:
            if ids and rid not in ids:
                continue
            out.append((sheet, fld, rid, src, cov, tot))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--min-cov", type=float, default=0.5)
    a = ap.parse_args()
    if not os.path.exists(TEXT):
        print("要在 gdconfig 仓/worktree 根目录下跑（找不到 %s）" % TEXT)
        return 2
    keys = load_keys()
    print("i18n key 总数 %d（已按 | 拆包）" % len(keys))
    files = sorted(glob.glob(os.path.join("tsv", "**", "*.tsv"), recursive=True))
    files = [f for f in files if os.path.basename(f) != "Text__Text.tsv"]
    want = a.tables if a.tables else (None if a.all else DEFAULT)
    if want is not None:
        files = [f for f in files if sheet_of(f) in want]
    ids = set(a.ids) if a.ids else None
    bad = []
    for f in files:
        bad += audit(f, keys, ids, a.min_cov)
    if not bad:
        print("\n✅ 未发现「有中文母版但缺 i18n key」的行")
        return 0
    print("\n🔴 缺 key %d 处（覆盖率 >= %.0f%% 的字段才报）:" % (len(bad), a.min_cov * 100))
    print("  %-26s %-14s %-10s %s" % ("Sheet.Field(覆盖率)", "ID", "", "中文母版"))
    for sheet, fld, rid, src, cov, tot in bad:
        print("  %-26s %-10s %s" % ("%s.%s(%.0f%%/%d)" % (sheet, fld, cov * 100, tot), rid, src[:52]))
    print("\n补法：往 tsv/i18n/Text__Text.tsv **append** 行（col0=key / col1=AI / col2=空 / col3-18=16语言）。")
    print("☠ 共享分支上禁跑全局 CompositeI18n（会卷进别人待译文本）；译文克隆库内同主题兄弟行，别自造术语。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
