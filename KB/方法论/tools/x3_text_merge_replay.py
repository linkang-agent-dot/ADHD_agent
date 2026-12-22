# -*- coding: utf-8 -*-
"""X3 Text__Text.tsv 合并预演 / LC 盲区审计：用真驱动回放三方合并，看 LC_/lc_ 行会不会被静默丢。

为什么要它：`scripts/tsv_merge_pro.py` 的 Text 表 key 级合并只认 `TXT_`/`Text_` 前缀，
col0 以 LC_/lc_ 开头的行（2026-09-10 计 533 行）对它不可见，只从 LOCAL 原样拷贝——
remote 独有的 LC 行**静默丢**、remote 改的 LC cell **静默回退**，日志仍报「全部 N 项自动完成」，
不写 pending。2026-09-09 qa 丢 43 个 LC key + 13 个韩/乌/日 cell（3dd77e17）就是它干的：
用 O/A/B 回放驱动，输出 blob 与事故 commit 逐字节相同。同一盲区会让修复在
qa→dev_festival（local 缺行）再次丢掉、qa→master 的 LC cell 不被覆盖。

子命令（都在 gdconfig 仓库根目录跑，或 --repo 指定）：
  replay   --target <ref> [--source HEAD]      预演「source 合入 target」：O=merge-base，
           跑真驱动，报 remote 独有 key 丢失数 / remote 改动 cell 被吃数 / LC 行专项
  replay   --base O --local A --remote B        直接按三方 ref 回放（复现历史事故）
  threeway --base O --local A --remote B [--result R]  逐 cell 判 O==A!=B / O==B!=A / 双改，
           核对 result（缺省=工作区）是否等于「该采纳的一侧」
  restore-check --against origin/qa --sources origin/dev,origin/master
           新增 key 是否与来源 ref 逐格一致、无重复、列数一致
  timeline --branch origin/qa --keys k1,k2 [-n 60]   key 沿 first-parent 的存在时间线，定位丢/回时刻

口径：key 按 col0 split('|') 展开；csv-aware 读（格内有真换行）；表头 4 行（data 从
首个 col0 非空且非表头行起，用驱动同一探测）；比对列 = col1..末（含校对列）。
退出码：replay/threeway/restore-check 有损伤 → 1；否则 0。

用例（2026-09-10 实测）：
  python x3_text_merge_replay.py replay --base e5ab984d --local ae0a212a --remote 6e9d40a4
      → remote 独有 key 丢 43，remote 改 cell 被吃 9，输出 blob == 3dd77e17
  python x3_text_merge_replay.py replay --target origin/dev_festival --source HEAD
      → 43 个 LC key 再次丢失（修复必须 cherry-pick，不能等回流）
"""
import argparse
import csv
import hashlib
import io
import os
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8")
PATH = "tsv/i18n/Text__Text.tsv"
DRIVER = os.path.join("scripts", "tsv_merge_pro.py")
LC = ("LC_", "lc_")


def git(repo, *args, binary=False):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout if binary else r.stdout.decode("utf-8", "replace").strip()


def blob_text(repo, ref):
    if ref in ("WT", "worktree"):
        return open(os.path.join(repo, PATH), encoding="utf-8", newline="").read()
    return git(repo, "show", f"{ref}:{PATH}", binary=True).decode("utf-8", "replace")


def parse(txt):
    rows = list(csv.reader(io.StringIO(txt), delimiter="\t", quotechar='"'))
    hdr = rows[0] if rows else []
    # data_start: 跳过 4 行表头（与驱动一致：首个以 TXT_/Text_ 开头的行；兜底 4）
    ds = 4
    for i, r in enumerate(rows):
        if r and r[0].strip().startswith(("TXT_", "Text_")):
            ds = i
            break
    keys = {}
    for r in rows[ds:]:
        if not r or not r[0].strip():
            continue
        vec = tuple(c for c in r[1:])
        for k in r[0].split("|"):
            k = k.strip()
            if k:
                keys[k] = vec
    return hdr, keys, rows


def lang_name(hdr_rows, ci):
    """ci 是 vec 内索引（0 = 文件 col1）；语言名取表头第 3 行（中文名），不够用 col 序号。"""
    file_col = ci + 1
    try:
        n = hdr_rows[2][file_col].strip()
    except IndexError:
        n = ""
    return n or f"col{file_col}"


def is_lc(k):
    return k.startswith(LC)


def cell_eq(a, b, i):
    return (a[i] if i < len(a) else "") == (b[i] if i < len(b) else "")


def cmd_replay(a):
    repo = a.repo
    if a.target:
        O = git(repo, "merge-base", a.source, a.target)
        A, B = a.target, a.source
        print(f"预演: {a.source} 合入 {a.target}   O={O[:8]} A={A} B={B}")
    else:
        O, A, B = a.base, a.local, a.remote
        print(f"回放: O={O} A={A} B={B}")
    tmp = tempfile.mkdtemp(prefix="text_replay_")
    p = {}
    for name, ref in (("O", O), ("A", A), ("B", B)):
        p[name] = os.path.join(tmp, f"{name}.tsv")
        with open(p[name], "w", encoding="utf-8", newline="") as f:
            f.write(blob_text(repo, ref))
    out = os.path.join(tmp, "out.tsv")
    with open(p["A"], encoding="utf-8", newline="") as f, open(out, "w", encoding="utf-8", newline="") as g:
        g.write(f.read())
    r = subprocess.run([sys.executable, DRIVER, p["O"], out, p["B"], out, PATH],
                       cwd=repo, capture_output=True)
    log = (r.stdout + r.stderr).decode("utf-8", "replace").strip().splitlines()
    print(f"driver exit={r.returncode}  日志末行: {log[-1][:120] if log else ''}")
    hdr, KO, _ = parse(open(p["O"], encoding="utf-8", newline="").read())
    _, KA, _ = parse(open(p["A"], encoding="utf-8", newline="").read())
    _, KB, _ = parse(open(p["B"], encoding="utf-8", newline="").read())
    _, KR, rows_r = parse(open(out, encoding="utf-8", newline="").read())
    blob = hashlib.sha1(b"blob %d\0" % os.path.getsize(out) + open(out, "rb").read()).hexdigest()
    print(f"输出 blob={blob[:12]}  key: O={len(KO)} A={len(KA)} B={len(KB)} 结果={len(KR)}")

    bad = 0
    # 1) remote 独有（O 无 A 无 B 有）→ 结果应有
    r_only = [k for k in KB if k not in KA and k not in KO]
    lost = [k for k in r_only if k not in KR]
    print(f"\n[remote 独有 key] {len(r_only)}，结果丢失 {len(lost)}（LC 行 {sum(map(is_lc, lost))}）")
    for k in lost[:a.max]:
        print("   丢:", k)
    bad += len(lost)
    # 2) local 独有（O 无 B 无 A 有）→ 结果应有
    l_only = [k for k in KA if k not in KB and k not in KO]
    lost_l = [k for k in l_only if k not in KR]
    print(f"[local 独有 key] {len(l_only)}，结果丢失 {len(lost_l)}")
    bad += len(lost_l)
    # 3) remote 干净改动 cell（O==A!=B）→ 结果应 == B
    eaten = []
    for k in KB:
        if k in KO and k in KA and k in KR:
            w = max(len(KO[k]), len(KA[k]), len(KB[k]), len(KR[k]))
            for i in range(w):
                if cell_eq(KO[k], KA[k], i) and not cell_eq(KA[k], KB[k], i) and not cell_eq(KR[k], KB[k], i):
                    eaten.append((k, i))
    print(f"[remote 干净改动 cell 被吃] {len(eaten)}（LC 行 {sum(is_lc(k) for k, _ in eaten)}）")
    for k, i in eaten[:a.max]:
        print(f"   {k} [{lang_name(rows_r, i)}] B={KB[k][i][:40]!r} 结果={KR[k][i][:40]!r}")
    bad += len(eaten)
    # 4) local 干净改动 cell（O==B!=A）→ 结果应 == A
    eaten_l = []
    for k in KA:
        if k in KO and k in KB and k in KR:
            w = max(len(KO[k]), len(KA[k]), len(KB[k]), len(KR[k]))
            for i in range(w):
                if cell_eq(KO[k], KB[k], i) and not cell_eq(KA[k], KB[k], i) and not cell_eq(KR[k], KA[k], i):
                    eaten_l.append((k, i))
    print(f"[local 干净改动 cell 被吃] {len(eaten_l)}")
    bad += len(eaten_l)
    # 5) remote 干净删除（O 有 A 有 B 无）→ 信息项（驱动有批量删阈值防线）
    r_del = [k for k in KO if k in KA and k not in KB]
    kept = [k for k in r_del if k in KR]
    print(f"[remote 干净删除 key] {len(r_del)}，结果仍保留 {len(kept)}（阈值防线/LC 盲区，信息项）")
    print(f"\n结论: {'有 %d 处静默损伤，别信驱动的「全部自动完成」' % bad if bad else '未发现静默损伤'}")
    print(f"临时文件: {tmp}")
    return 1 if bad else 0


def cmd_threeway(a):
    repo = a.repo
    _, KO, _ = parse(blob_text(repo, a.base))
    _, KA, _ = parse(blob_text(repo, a.local))
    _, KB, _ = parse(blob_text(repo, a.remote))
    _, KR, rows = parse(blob_text(repo, a.result))
    stats = {"O==A!=B→应取B": [0, 0], "O==B!=A→应取A": [0, 0], "双改": [0, 0]}
    wrong = []
    for k in set(KO) & set(KA) & set(KB) & set(KR):
        w = max(len(KO[k]), len(KA[k]), len(KB[k]), len(KR[k]))
        for i in range(w):
            oa, ob, ab = cell_eq(KO[k], KA[k], i), cell_eq(KO[k], KB[k], i), cell_eq(KA[k], KB[k], i)
            if ab:
                continue
            if oa:
                cat, want = "O==A!=B→应取B", KB[k]
            elif ob:
                cat, want = "O==B!=A→应取A", KA[k]
            else:
                cat, want = "双改", None
            stats[cat][0] += 1
            ok = want is not None and cell_eq(KR[k], want, i)
            if want is not None and not ok:
                stats[cat][1] += 1
                wrong.append((cat, k, i))
    for cat, (n, bad) in stats.items():
        print(f"{cat}: {n} 格，result 判错 {bad}")
    for cat, k, i in wrong[:a.max]:
        print(f"   {cat} {k} [{lang_name(rows, i)}] result={KR[k][i][:40]!r}")
    return 1 if wrong else 0


def cmd_restore_check(a):
    repo = a.repo
    hdr, KH, rows_h = parse(blob_text(repo, a.result))
    _, KQ, _ = parse(blob_text(repo, a.against))
    added = [k for k in KH if k not in KQ]
    dropped = [k for k in KQ if k not in KH]
    print(f"result={a.result} vs {a.against}: 新增 key {len(added)}，丢失 key {len(dropped)}（LC {sum(map(is_lc, added))}/{sum(map(is_lc, dropped))}）")
    for k in dropped[:a.max]:
        print("   丢:", k)
    # 重复 key（col0 组内 / 跨行）
    seen, dup = set(), []
    for r in rows_h[4:]:
        if not r or not r[0].strip():
            continue
        for k in r[0].split("|"):
            k = k.strip()
            if k and k in seen:
                dup.append(k)
            seen.add(k)
    dup_new = [k for k in dup if k in added]
    print(f"重复 key：全表 {len(dup)}，其中本批新增 {len(dup_new)}")
    bad = len(dropped) + len(dup_new)
    for src in [s for s in a.sources.split(",") if s]:
        _, KS, _ = parse(blob_text(repo, src))
        miss = [k for k in added if k not in KS]
        diff = [k for k in added if k in KS and KS[k] != KH[k]]
        print(f"来源 {src:22s} 缺 {len(miss)}  内容不一致 {len(diff)}  {miss[:3]} {diff[:3]}")
        bad += len(diff)
    return 1 if bad else 0


def cmd_timeline(a):
    repo = a.repo
    probe = [k for k in a.keys.split(",") if k]
    out = git(repo, "rev-list", "--first-parent", f"-{a.n}", "--format=%h %ad %s", "--date=short", a.branch)
    lines = [l for l in out.splitlines() if l and not l.startswith("commit ")]
    prev = None
    for l in lines:
        h = l.split()[0]
        _, K, _ = parse(blob_text(repo, h))
        flags = "".join("Y" if k in K else "." for k in probe)
        mark = " <== 变化" if prev is not None and flags != prev else ""
        if a.all or mark or prev is None or l is lines[-1]:
            print(flags, l[:110] + mark)
        prev = flags
    print("列顺序:", " ".join(probe))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".")
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("replay")
    r.add_argument("--target"); r.add_argument("--source", default="HEAD")
    r.add_argument("--base"); r.add_argument("--local"); r.add_argument("--remote")
    r.add_argument("--max", type=int, default=15)
    t = sp.add_parser("threeway")
    t.add_argument("--base", required=True); t.add_argument("--local", required=True)
    t.add_argument("--remote", required=True); t.add_argument("--result", default="WT")
    t.add_argument("--max", type=int, default=20)
    c = sp.add_parser("restore-check")
    c.add_argument("--result", default="HEAD"); c.add_argument("--against", required=True)
    c.add_argument("--sources", default="origin/dev,origin/master"); c.add_argument("--max", type=int, default=10)
    tl = sp.add_parser("timeline")
    tl.add_argument("--branch", required=True); tl.add_argument("--keys", required=True)
    tl.add_argument("-n", type=int, default=60); tl.add_argument("--all", action="store_true")
    a = ap.parse_args()
    if a.cmd == "replay" and not a.target and not (a.base and a.local and a.remote):
        ap.error("replay 需要 --target 或 --base/--local/--remote")
    return {"replay": cmd_replay, "threeway": cmd_threeway,
            "restore-check": cmd_restore_check, "timeline": cmd_timeline}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
