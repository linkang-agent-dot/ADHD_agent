# -*- coding: utf-8 -*-
"""合并提交的 tsv 三方审计：两边都改过的表，逐行（Text 表逐 key）核「丢行」和「单边改动没落到结果里」。

为什么要它（2026-10-10 远航赛×万圣实操）：tsv3way 驱动在「一边把行整体迁号、另一边没动」时会保留旧号丢新号
（Reward 46xx→41006xxx，吞 37 行且报自动合并成功）。git 和驱动都不报错，只能事后三方对账。
Text 表首列是 `TXT_A|TXT_B` 合并格，整格比会大量误报，必须拆成单个 key 比（本工具已处理）。
尾部空列差异（driver 补齐列数 PAD-ONLY）已忽略。

用法：
  python x3_merge_tsv_threeway_audit.py [<合并提交，默认 HEAD>] [--repo C:/x3-project] [--all]
  合并尚未提交时（MERGE_HEAD 存在）：python ... --result WORKTREE --p1 HEAD --p2 MERGE_HEAD
默认只审两边都改过的 gdconfig/tsv 表；--all 审任一边改过的。
退出码：0 干净 / 1 有丢行或值错
"""
import argparse, csv, io, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout.strip()


def show(repo, ref, f):
    if ref == "WORKTREE":
        try:
            return open(f"{repo}/{f}", encoding="utf-8", errors="replace").read()
        except FileNotFoundError:
            return ""
    p = subprocess.run(["git", "-C", repo, "show", f"{ref}:{f}"], capture_output=True)
    return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else ""


def rows(repo, ref, f):
    out = {}
    for r in csv.reader(io.StringIO(show(repo, ref, f)), delimiter="\t"):
        if not r or not r[0]:
            continue
        if "i18n/Text" in f:
            if r[0].startswith(("TXT_", "Text_", "LC_", "lc_")):
                for k in r[0].split("|"):
                    out[k] = tuple(r[3:19])
        else:
            out[r[0]] = tuple(x for x in r)
    return out


def norm(t):
    if t is None:
        return None
    t = list(t)
    while t and t[-1] == "":
        t.pop()
    return tuple(t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("merge", nargs="?", default="HEAD")
    ap.add_argument("--repo", default="C:/x3-project")
    ap.add_argument("--p1"); ap.add_argument("--p2"); ap.add_argument("--result")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    p1 = a.p1 or git(a.repo, "rev-parse", a.merge + "^1")
    p2 = a.p2 or git(a.repo, "rev-parse", a.merge + "^2")
    res = a.result or a.merge
    base = git(a.repo, "merge-base", p1, p2)
    f1 = set(git(a.repo, "diff", "--name-only", base, p1, "--", "gdconfig/tsv").split())
    f2 = set(git(a.repo, "diff", "--name-only", base, p2, "--", "gdconfig/tsv").split())
    files = sorted((f1 | f2) if a.all else (f1 & f2))
    print(f"base {base[:11]} | p1 {p1[:11]} | p2 {p2[:11]} | result {res} | 表 {len(files)}")
    bad = 0
    for f in files:
        b, w, m, r = (rows(a.repo, x, f) for x in (base, p1, p2, res))
        lost = [k for k in set(w) | set(m)
                if not ((k in b and k not in w) or (k in b and k not in m)) and k not in r]
        val = [k for k in r
               if (norm(w.get(k)) != norm(b.get(k)) and norm(m.get(k)) == norm(b.get(k)) and norm(r[k]) != norm(w.get(k)))
               or (norm(m.get(k)) != norm(b.get(k)) and norm(w.get(k)) == norm(b.get(k)) and norm(r[k]) != norm(m.get(k)))]
        mark = "❌" if lost or val else "✅"
        print(f"  {mark} {f.split('/')[-1]}  丢 {len(lost)} {lost[:3]}  值错 {len(val)} {val[:3]}")
        bad += len(lost) + len(val)
    print("BAD", bad)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
