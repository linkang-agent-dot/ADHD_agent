# -*- coding: utf-8 -*-
"""X3 合并后核对：目标分支上「我方没改过的行」，合并结果必须和目标分支逐字节一致。

为什么要它（2026-10-09 万圣福箱回合 df 实证）：lossaudit/valueaudit 全绿，但 git diff 目标分支 vs 合并结果
仍显示一堆 -/+ 行。绝大多数只是行序挪动（内容一样），真变的只有 RuleTips 两行被 tsv driver 补了尾部空列。
本工具按 col0 把「目标侧行」和「合并结果行」对齐，只报：
  DF-ROW-CHANGED  = 我方相对 base 没动过这行，合并结果却和目标分支不同（= 被冲 / 被补列，要查）
  PAD-ONLY        = 只差尾部空列（driver 补列；内容没变，可用 --fix-pad 还原为目标侧原字节）
用法（cwd 任意）:
  python x3_merge_untouched_rows_check.py --repo <worktree> --base <merge-base> --ours <我方合并前提交> --target origin/dev_festival [--rev HEAD|WORKTREE] [--fix-pad]
  ☠ Reward 的 col0 是流水号，按 col0 对齐即可（业务键在 col1，这里只判字节相等）。i18n 表跳过（用 x3_i18n_key_diff.py）。
"""
import argparse, io, os, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")


def g(repo, *a):
    return subprocess.run(["git", *a], capture_output=True, cwd=repo).stdout.decode("utf-8", "replace")


def rows(text):
    d = {}
    for l in text.split("\n"):
        c = l.split("\t")
        if c and c[0] and c[0][0].isdigit():
            d.setdefault(c[0], []).append(l)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--ours", required=True)
    ap.add_argument("--target", default="origin/dev_festival")
    ap.add_argument("--rev", default="HEAD", help="HEAD=已提交的合并结果；WORKTREE=读工作区文件")
    ap.add_argument("--fix-pad", action="store_true", help="把 PAD-ONLY 行还原为目标侧原字节（只改工作区）")
    a = ap.parse_args()
    ref = "HEAD" if a.rev == "WORKTREE" else a.rev
    files = [f for f in g(a.repo, "diff", "--name-only", a.target, ref, "--", "gdconfig/tsv").split("\n")
             if f and "/i18n/" not in f]
    bad = pad = 0
    for f in files:
        tgt_text = g(a.repo, "show", f"{a.target}:{f}")
        if a.rev == "WORKTREE":
            res_text = io.open(os.path.join(a.repo, f), encoding="utf-8", newline="").read()
        else:
            res_text = g(a.repo, "show", f"{a.rev}:{f}")
        tgt, res = rows(tgt_text), rows(res_text)
        bs, ou = rows(g(a.repo, "show", f"{a.base}:{f}")), rows(g(a.repo, "show", f"{a.ours}:{f}"))
        fixmap = {}
        for k, v in tgt.items():
            if res.get(k) == v or ou.get(k) != bs.get(k):
                continue
            r = res.get(k) or []
            if len(r) == len(v) and all(x.rstrip("\t") == y.rstrip("\t") for x, y in zip(r, v)):
                pad += 1
                print("PAD-ONLY       ", f, k)
                fixmap.update(dict(zip(r, v)))
            else:
                bad += 1
                print("DF-ROW-CHANGED ", f, k)
        if a.fix_pad and fixmap:
            p = os.path.join(a.repo, f)
            L = io.open(p, encoding="utf-8", newline="").read().split("\n")
            L = [fixmap.get(l, l) for l in L]
            io.open(p, "w", encoding="utf-8", newline="").write("\n".join(L))
            print("  fixed", len(fixmap), "rows in", f)
    print(f"=== 目标侧未被我方改动的行：真变 {bad} / 仅补列 {pad} ===")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
