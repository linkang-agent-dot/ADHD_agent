# -*- coding: utf-8 -*-
r"""估算把本地仓库工作区更新到某个远端版本要多少磁盘空间（含 LFS 大文件），不动工作区。

用法（先 GIT_LFS_SKIP_SMUDGE=1 git fetch 拿到远端）:
  python -X utf8 git_update_space_estimate.py <仓库目录> [目标=origin/bugfix] [当前=HEAD]
输出：LFS 新增/被替换、普通文件新增/被替换（GB），以及建议预留量（LFS 本地缓存会再存一份，所以 LFS 算两遍）。
坑：git diff --raw 不加 --abbrev=40 只给短哈希，cat-file 对不上，结果全是 0（2026-11-18 踩过）。子模块条目（160000）跳过。
"""
import re, subprocess, sys

repo = sys.argv[1]
tgt = sys.argv[2] if len(sys.argv) > 2 else "origin/bugfix"
cur = sys.argv[3] if len(sys.argv) > 3 else "HEAD"
git = lambda *a, **k: subprocess.run(["git", "-C", repo, *a], capture_output=True, **k).stdout

raw = git("diff", "--raw", "--abbrev=40", "--no-renames", "-z", cur, tgt).split(b"\0")
items, i = [], 0
while i < len(raw) - 1:
    meta = raw[i].decode(errors="ignore"); i += 2
    if not meta.startswith(":"):
        continue
    om, nm, ob, nb, _ = meta[1:].split(" ")
    if "160000" in (om, nm):
        continue
    items.append((ob, nb))
blobs = sorted({b for t in items for b in t if set(b) != {"0"}})
out = git("cat-file", "--batch-check=%(objectname) %(objectsize)", input=("\n".join(blobs) + "\n").encode()).decode().split("\n")
size = {p[0]: int(p[1]) for p in (l.split() for l in out) if len(p) == 2 and p[1].isdigit()}
o = git("cat-file", "--batch", input=("\n".join(b for b in size if size[b] < 300) + "\n").encode())
ptr = {m.group(1).decode(): int(m.group(2)) for m in
       re.finditer(rb"([0-9a-f]{40}) blob \d+\nversion https://git-lfs[^\n]*\noid [^\n]*\nsize (\d+)", o)}
G = 1024 ** 3
nl = sum(ptr[n] for _, n in items if n in ptr); ol = sum(ptr[x] for x, _ in items if x in ptr)
nt = sum(size.get(n, 0) for _, n in items if n not in ptr); ot = sum(size.get(x, 0) for x, _ in items if x not in ptr)
print(f"变更文件 {len(items)}，LFS 指针 {len(ptr)}")
print(f"LFS 新 {nl / G:.2f}G / 被替换 {ol / G:.2f}G；普通 新 {nt / G:.2f}G / 被替换 {ot / G:.2f}G")
print(f"建议预留 ≈ {(2 * nl - ol + nt - ot) / G:.1f}G（LFS 缓存再存一份；Unity 重导入另算）")
