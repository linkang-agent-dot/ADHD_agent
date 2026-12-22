r"""X3 DisplayKey 注册表（Path_*.asset / Display_*.asset）合并冲突的三方并集。
在合并中（index 有 :1/:2/:3 三个 stage）跑：以 theirs(目标分支) 为底，追加 ours 相对 base 新增的 key、带上 ours 单侧改动；
两边都改同一个 key 且不同 → 报冲突；Path 的 objPath 指向合并后不存在的文件（被对侧删/挪）→ 报死链、不写入。
用法（cwd=合并中的 worktree）：python x3_dk_asset_union_merge.py <asset路径>... [--apply]
2026-10-21 11 月整合（!4027）实证：df11 拆了图标图集、挪了纪念卡卡面，直接并集会带进死链。
"""
import subprocess, sys
APPLY = "--apply" in sys.argv; files = [a for a in sys.argv[1:] if not a.startswith("--")]
git = lambda *a: subprocess.run(["git"] + list(a), capture_output=True).stdout.decode("utf-8", "replace")
indexed = set(git("ls-files", "--cached").split("\n"))
import collections, os
by_name = collections.defaultdict(list)
for _p in indexed:
    if _p.startswith("client/Assets/"): by_name[os.path.basename(_p)].append(_p[len("client/"):])
relocated = []

def parse(text):
    L = text.split("\n")
    if any(l.strip() == "keys:" for l in L):            # Path_*
        i = next(n for n, l in enumerate(L) if l.strip() == "keys:"); j = next(n for n, l in enumerate(L) if l.strip() == "values:")
        head = L[:i + 1]; vals = {}; order = []; n = j + 1
        while n < len(L) and L[n].startswith("    - key: "):
            k = L[n][len("    - key: "):]; v = L[n + 1]; vals[k] = v; order.append(k); n += 2
        return "path", head, order, vals, L[n:]
    i = next(n for n, l in enumerate(L) if l.strip() == "values:")   # Display_*
    head = L[:i + 1]; vals = {}; order = []; n = i + 1
    while n < len(L) and L[n].startswith("  - key: "):
        k = L[n][len("  - key: "):]; blk = [L[n]]; n += 1
        while n < len(L) and L[n].startswith("    ") and not L[n].startswith("  - key: "): blk.append(L[n]); n += 1
        vals[k] = "\n".join(blk); order.append(k)
    return "display", head, order, vals, L[n:]

bad_total = 0
for f in files:
    st = {s: git("show", ":%d:%s" % (s, f)) for s in (1, 2, 3)}
    kind, head, tord, T, tail = parse(st[3]); _, _, _, B, _ = parse(st[1]); _, _, oord, O, _ = parse(st[2])
    res = dict(T); order = list(tord); added = []; conflict = []; dead = []
    for k in oord:
        b, o, t = B.get(k), O.get(k), T.get(k)
        if o == b or o == t: continue
        if t == b or t is None and b is None:
            if kind == "path":
                p = o.strip()[len("objPath: "):]
                if "client/" + p not in indexed:
                    hits = by_name.get(os.path.basename(p), [])
                    if len(hits) == 1:   # 对侧挪了目录、git 已把我方新文件带过去 → objPath 跟着改
                        o = o.replace(p, hits[0]); relocated.append((k, p, hits[0]))
                    else: dead.append((k, p, len(hits))); continue
            res[k] = o
            if k not in order: order.append(k); added.append(k)
        else: conflict.append(k)
    for k in B:
        if k not in O and T.get(k) == B[k]: res.pop(k, None); order = [x for x in order if x != k]
    if kind == "path" and tord == sorted(tord): order = sorted(order)
    print("== %s [%s] 底=%d 追加ours=%d 冲突=%d 死链=%d" % (f.split("/")[-1], kind, len(T), len(added), len(conflict), len(dead)))
    for k in conflict: print("   冲突", k)
    for k, p, n in dead: print("   死链", k, "->", p, "(同名文件%d个)" % n)
    bad_total += len(conflict) + len(dead)
    if APPLY and not conflict:
        if kind == "path":
            body = head + ["    - " + k for k in order] + ["    values:"] + [l for k in order for l in ("    - key: " + k, res[k])] + tail
        else:
            body = head + [res[k] for k in order] + tail
        open(f, "w", encoding="utf-8", newline="").write("\n".join(body))
        subprocess.run(["git", "add", "--sparse", f])
print("改路径", len(relocated)); [print("   ", k, a, "=>", b) for k, a, b in relocated[:60]]
print("冲突合计", bad_total, "（有冲突的文件不写盘）" if APPLY else "[dry-run]")
