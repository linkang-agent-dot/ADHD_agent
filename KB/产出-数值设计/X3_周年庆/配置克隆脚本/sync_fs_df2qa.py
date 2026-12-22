# -*- coding: utf-8 -*-
"""把 df 上的限时抢购货架重构（commit BASE..HEAD）按行 key 同步到 qa 工作区。

为什么不 cherry-pick / 不重跑落表脚本：
  - qa 与 dev_festival 是双向分叉，基于 df 的分支往 qa 提会撞幻影行冲突（memory 有记）
  - 重跑脚本会因两边号段/模板差异产出不同行内容，未来互合必串列
  ⇒ 这里按 **行 id key** 从 df 逐字节搬行，保证两边同一业务行内容完全相同。

前置已验：qa 与 df 在相关行是同基线（差异恰好等于本次改动本身）。
"""
import io, subprocess, sys, os

DF, QA = "C:/X3/gdcfg-fs-df", "C:/X3/gdcfg-fs-qa"
BASE, HEAD = "54b15561", "acf31ee5"
FILES = ["tsv/Reward__Reward.tsv", "tsv/Pack__Pack.tsv",
         "tsv/ActvFlashSale__ActvFlashSalePack.tsv",
         "tsv/ActvOnline__ActvOnline.tsv", "tsv/i18n/Text__Text.tsv"]

def gitshow(rev, path):
    out = subprocess.run(["git", "-C", DF, "show", "%s:%s" % (rev, path)],
                         capture_output=True)
    assert out.returncode == 0, out.stderr[:300]
    return out.stdout.decode("utf-8").split("\n")

def keyof(ln):
    return ln.split("\t")[0]

total = {}
for path in FILES:
    old = {keyof(l): l for l in gitshow(BASE, path) if l}
    new = {keyof(l): l for l in gitshow(HEAD, path) if l}
    # df 上被删掉的 key / 新增或改过的 key
    dels = [k for k in old if k not in new]
    upds = {k: v for k, v in new.items() if old.get(k) != v}
    # 读 qa
    p = QA + "/" + path
    lines = io.open(p, "r", encoding="utf-8", newline="").read().split("\n")
    # ① 删
    d = 0
    kept = []
    for l in lines:
        if l and keyof(l) in dels:
            d += 1; continue
        kept.append(l)
    lines = kept
    assert d == len(dels), "%s 该删 %d 行实删 %d（qa 上 key 不全？缺 %s）" % (
        path, len(dels), d, [k for k in dels if not any(l and keyof(l) == k for l in lines)])
    # ② 改（key 已存在）
    idx = {keyof(l): i for i, l in enumerate(lines) if l}
    ch, add = 0, []
    for k in sorted(upds):
        if k in idx:
            lines[idx[k]] = upds[k]; ch += 1
        else:
            add.append(upds[k])
    # ③ 新增追加末尾
    while lines and lines[-1] == "":
        lines.pop()
    lines += add + [""]
    io.open(p, "w", encoding="utf-8", newline="").write("\n".join(lines))
    total[path] = (d, ch, len(add))
    print("  %-46s 删%-3d 改%-3d 新增%-3d" % (path.split("/")[-1], d, ch, len(add)))

print("\n=== 逐字节校验：qa 的这些行必须与 df 完全相同 ===")
bad = 0
for path in FILES:
    new = {keyof(l): l for l in gitshow(HEAD, path) if l}
    old = {keyof(l): l for l in gitshow(BASE, path) if l}
    care = set(k for k, v in new.items() if old.get(k) != v)
    q = {keyof(l): l for l in io.open(QA + "/" + path, "r", encoding="utf-8",
                                     newline="").read().split("\n") if l}
    for k in sorted(care):
        if q.get(k) != new[k]:
            print("  ✗ %s key=%s 不一致" % (path, k)); bad += 1
    gone = set(k for k in old if k not in new)
    for k in sorted(gone):
        if k in q:
            print("  ✗ %s key=%s 应删未删" % (path, k)); bad += 1
print("  不一致 %d 处" % bad)
sys.exit(1 if bad else 0)
