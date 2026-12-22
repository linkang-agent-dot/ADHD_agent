# -*- coding: utf-8 -*-
"""gdconfig 合并后「已提交 merge 态」三项补充校验（x3_skill_merge 五节的 1.5 / 3 项 + i18n 校对标）。

为什么要这个工具：
  - `pre_push_check.py` 只查**列结构**，查不出「列头在、值被清空」（2026-07-15 ActvOnline 事故）。
  - `merge_strict_cell_audit.py` 查 cell 级三方违规，不做「按列的非空数守恒」。
  - `merge_i18n_proofread_union.py` **要求 MERGE_HEAD 存在**（未提交 merge 态）；driver 干净合并
    会自动 commit → 那个工具直接用不上，只能手写 parent 逐行比。
  ⇒ 2026-08-26 dev_festival→dev 第三次现写同样的脚本，固化成工具。

用法：
    python x3_merge_postcheck.py [merge_rev] [--repo C:/x3-project]      # merge_rev 默认 HEAD（--repo 的 HEAD）
判据（任一不过 = 别 push）：
  1. 列非空守恒：merged 每列非空 cell 数 ≥ max(parent1, parent2) 同名列
  2. 结构失配（csv-aware，按 quote 解析，不会被 cell 内换行骗）：数据行字段数 ≠ 表头列数的行数
     **不得超过**两个 parent 的同表数量（存量失配是历史遗留，只有「增加」才算本次损坏）
  3. i18n 校对标：`tsv/i18n/Text__Text.tsv` 里 row3 含「校对情况」的列是**各语种独立**的人工标，
     driver cell 合并会各取一边清掉另一边 ⇒ 必须是双向并集，任一 parent 有标而 merged 无标 = 丢标

☠ 2026-09-23 切到 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
  --repo 默认 C:/x3-project，表路径前缀 gdconfig/tsv/；C:/x3-project/gdconfig 本身是老仓嵌套 checkout，
  传它会被 x3_repo_root.resolve 自动回退到仓根（否则 git 读到的是老仓）。
"""
import argparse, csv, io, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

ROOT = RR.DEFAULT_REPO     # main() 里由 --repo 解析成仓根
I18N = RR.I18N_TEXT        # 'gdconfig/tsv/i18n/Text__Text.tsv'（仓根相对）
PROOF_KEY = "校对情况"
HEADER_ROW = 5      # 0-based，row6 = 英文字段名行
DATA_ROW = 6        # 0-based，row7 起是数据行
MEANING_ROW = 2     # 0-based，row3 = 列含义行（校对情况列在这行认名）


def show(rev, path):
    r = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (rev, path)], capture_output=True)
    if r.returncode:
        return None
    return r.stdout.decode("utf-8", "replace")


def lines(rev, path):
    t = show(rev, path)
    return None if t is None else t.replace("\r\n", "\n").rstrip("\n").split("\n")


def col_nonempty(rows):
    """字段名 -> 非空 cell 数（同名列取较大值，容忍重复列名）"""
    if not rows or len(rows) <= HEADER_ROW:
        return {}
    hdr = rows[HEADER_ROW].split("\t")
    out = {}
    for ci, name in enumerate(hdr):
        n = 0
        for ln in rows[DATA_ROW:]:
            f = ln.split("\t")
            if ci < len(f) and f[ci].strip():
                n += 1
        out[name] = max(out.get(name, 0), n)
    return out


def struct_bad(rev, path):
    """csv-aware：数据行字段数 != 表头列数 的行数"""
    t = show(rev, path)
    if t is None:
        return None
    rows = list(csv.reader(io.StringIO(t), delimiter="\t"))
    if not rows:
        return 0
    hc = len(rows[0])
    return sum(1 for i, r in enumerate(rows)
               if i >= DATA_ROW and r and r[0][:1].isdigit() and len(r) != hc)


def check_proofread(merged, p1, p2):
    h, a, b = lines(merged, I18N), lines(p1, I18N), lines(p2, I18N)
    if not h:
        return 0, []
    hdr = h[MEANING_ROW].split("\t")
    cols = [i for i, c in enumerate(hdr) if PROOF_KEY in c]
    if not cols:
        return 0, []

    def idx(L):
        d = {}
        for ln in L or []:
            f = ln.split("\t")
            if f and f[0]:
                d[f[0]] = f
        return d

    H = idx(h)
    lost = []
    for side, P in (("parent1", idx(a)), ("parent2", idx(b))):
        for k, f in P.items():
            if k not in H:
                continue
            for c in cols:
                pv = f[c].strip() if c < len(f) else ""
                hv = H[k][c].strip() if c < len(H[k]) else ""
                if pv and not hv:
                    lost.append((side, k[:60], hdr[c], pv))
    return len(cols), lost


def main():
    global ROOT
    ap = argparse.ArgumentParser(description="合并后三项补充校验（x3-project 布局，表路径 gdconfig/tsv/）")
    ap.add_argument("merged", nargs="?", default="HEAD", help="合并提交（默认 HEAD）")
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根或 worktree 根（默认 C:/x3-project；老仓一律拒绝）")
    a = ap.parse_args()
    ROOT = RR.resolve(a.repo)
    merged = a.merged
    print("仓根: %s   表路径前缀: %s" % (ROOT, RR.TSV))
    par = subprocess.run(["git", "-C", ROOT, "rev-list", "--parents", "-n1", merged],
                         capture_output=True).stdout.decode().split()
    if len(par) < 3:
        print("[FATAL] %s 不是 merge commit（parent 数 %d），本工具只审合并结果"
              % (merged, len(par) - 1))
        return 2
    p1, p2 = par[1], par[2]
    print("merged=%s  parent1=%s  parent2=%s" % (par[0][:10], p1[:10], p2[:10]))

    files = [f for f in subprocess.run(
        ["git", "-C", ROOT, "diff", "--name-only", p1, merged],
        capture_output=True).stdout.decode("utf-8", "replace").split()
        if f.endswith(".tsv") and f.startswith(RR.TSV)]
    print("本次相对 parent1 变更的 tsv：%d 张" % len(files))

    viol = []
    for f in files:
        H, A, B = lines(merged, f), lines(p1, f), lines(p2, f)
        if H is None:
            continue
        # 1) 列非空守恒
        ch, c1, c2 = col_nonempty(H), col_nonempty(A), col_nonempty(B)
        for name in set(c1) | set(c2):
            mx = max(c1.get(name, 0), c2.get(name, 0))
            if mx and name not in ch:
                viol.append((f, "列[%s] 在合并结果中消失（parent 非空 %d）" % (name, mx)))
            elif ch.get(name, 0) < mx:
                viol.append((f, "列[%s] 非空数 %d < max(parent)=%d" % (name, ch.get(name, 0), mx)))
        # 2) 结构失配（只报「增加」）
        nb, n1, n2 = struct_bad(merged, f), struct_bad(p1, f), struct_bad(p2, f)
        base = max(n1 or 0, n2 or 0)
        if (nb or 0) > base:
            viol.append((f, "结构失配行数 %d > parent 存量 %d（本次引入损坏）" % (nb, base)))

    ncols, lost = check_proofread(merged, p1, p2)

    print("\n=== 结果 ===")
    print("① 列非空守恒 + ② 结构失配：违规 %d 项" % len(viol))
    for v in viol:
        print("   ", v)
    print("③ i18n 校对标（%d 个语种列）：丢标 %d 处" % (ncols, len(lost)))
    for x in lost[:20]:
        print("   ", x)
    if len(lost) > 20:
        print("    ... 另 %d 处" % (len(lost) - 20))

    ok = not viol and not lost
    print("\n%s" % ("PASS：三项全过，可以进 ExportTable / push" if ok
                    else "FAIL：见上方，修完再 push（禁止 --no-verify 绕过）"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
