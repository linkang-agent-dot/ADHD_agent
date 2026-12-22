# -*- coding: utf-8 -*-
"""x3_row_sync_branch.py — 把一支上的 tsv 改动按「行 id key」逐字节搬到另一支的工作区。

## 为什么需要它
X3 的 `qa` 与 `dev_festival` 是**双向分叉**：
  - 直接 cherry-pick / 整支合 → 撞幻影行冲突（tsv3way 是 cell 级，行号错位就串列）
  - 两边**各自重跑落表脚本** → 因模板行/空号段差异产出不同行 id 或不同行内容，
    这就是下一次互合串列的种子

正解：**一支先落好、跑通导表**，另一支用本工具按行 id key 把那些行**逐字节搬过去**，
并强制逐字节校验（必须 0 处不一致）。这样同一业务行在两支上内容完全相同，以后互合零串列。

## 前置（工具会帮你验第 2 条，第 1 条要你自己看）
1. 目标支与源支在**相关行是同基线**（改前差异应恰好等于本次改动本身）——
   先手动 diff 几个模板行确认，不同基线就别用本工具
2. 源支上被删/被改的每个 key 在目标支上都存在（不存在会 assert 报出缺哪个 key）

## 用法
    python x3_row_sync_branch.py \
        --src-repo C:/x3-project --base 54b15561 --head acf31ee5 \
        --dst-repo <x3-project 目标分支 worktree> \
        --files Reward__Reward.tsv Pack__Pack.tsv i18n/Text__Text.tsv
    （--files 写表名 / tsv/X.tsv / gdconfig/tsv/X.tsv 均可，统一成 gdconfig/tsv/；
     （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2））

    # 只看会改什么、不落盘
    ... --dry-run

`--base/--head` 是**源仓上的两个 revision**（一般 base = 你落表前的基点，head = 你的落表提交）。
`--files` 只列你这次动过的表（`git diff --numstat base head` 看得到）。

## key 规则
默认 key = 第一列（Reward/Pack/ActvOnline/FlashSalePack 都是行 id；
i18n `Text__Text.tsv` 的第一列是 key 串，打包行形如 `TXT_A|TXT_B`，整串当 key 正好对得上）。
需要别的 key 用 `--key-col N`（0 起）。

## 它做三件事
  ① 删：源支上消失的 key，在目标支删掉（数量必须对得上，否则 assert）
  ② 改：源支上内容变了且目标支已有该 key → 就地替换（保持目标支原行位置）
  ③ 增：源支新增的 key → 追加到目标支文件末尾
最后**逐字节校验**：目标支这些 key 的行必须与源支 head 完全相同，且该删的都删了。
校验有任何一处不一致 → 退出码 1（别提交）。

## 落表后仍要自己跑
  - `Tools/table_exporter/ExportTable.py` 必须 exit0 + `loc/md5` 签名齐 + 零 Exception
  - 业务层校验（断链、组内行 id 连续、限量、白名单）——本工具只保证「行内容一致」，不懂业务

实证：2026-09-09 周年庆限时抢购货架重构 df→qa，5 张表、
删 20 行/改 34 行/新增 36 行，逐字节校验 0 处不一致，两支提交行数完全一致（76+/54-）。
相关：`memory/reference_x3_flashsale_config.md` 坑7 · `memory/feedback_x3_branch_strategy.md`
"""
import argparse, io, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

# Windows 控制台默认 GBK，非 GBK 字符会 UnicodeEncodeError（memory: gws stdout GBK 坑）
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass


def gitshow(repo, rev, path):
    out = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (rev, path)],
                         capture_output=True)
    if out.returncode != 0:
        sys.exit("[X] git show %s:%s 失败: %s" % (rev, path, out.stderr.decode("utf-8", "replace")[:300]))
    return out.stdout.decode("utf-8").split("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-repo", required=True, help="源仓（已落好表的那一支的工作树）")
    ap.add_argument("--base", required=True, help="源仓上落表前的基点 revision")
    ap.add_argument("--head", required=True, help="源仓上的落表提交 revision")
    ap.add_argument("--dst-repo", required=True, help="目标仓工作区（会被改写）")
    ap.add_argument("--files", nargs="+", required=True, help="本次动过的 tsv：表名 / tsv/X.tsv / gdconfig/tsv/X.tsv")
    ap.add_argument("--key-col", type=int, default=0, help="key 所在列（0 起，默认 0）")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    a.src_repo = RR.resolve(a.src_repo)   # 拒老仓；git show 在仓根跑
    a.dst_repo = RR.resolve(a.dst_repo).replace(os.sep, "/")
    a.files = [RR.to_rel(f if f.endswith(".tsv") else f + ".tsv") for f in a.files]
    kc = a.key_col
    keyof = lambda ln: ln.split("\t")[kc] if len(ln.split("\t")) > kc else None

    plan, tot = [], [0, 0, 0]
    for path in a.files:
        old = {keyof(l): l for l in gitshow(a.src_repo, a.base, path) if l}
        new = {keyof(l): l for l in gitshow(a.src_repo, a.head, path) if l}
        dels = set(k for k in old if k not in new)
        upds = {k: v for k, v in new.items() if old.get(k) != v}

        p = a.dst_repo.rstrip("/") + "/" + path
        lines = io.open(p, "r", encoding="utf-8", newline="").read().split("\n")
        have = set(keyof(l) for l in lines if l)
        cur = {keyof(l): l for l in lines if l}
        cur = {keyof(l): l for l in lines if l}
        missing = sorted(dels - have)
        if missing:
            # 区分「已经同步过」和「真的基线不同」：
            # 已同步 = 该删的全没了 且 该改/该增的行内容已经等于源支 head
            applied = (not (dels & have)) and all(cur.get(k) == v for k, v in upds.items())
            if applied:
                print("  %-46s [OK] 已同步（该删的已删、该改的已一致），跳过" % path.split("/")[-1])
                continue
            sys.exit("[X] %s: 源支删掉的 key 在目标支不存在，且改动行也没对上 —— 基线不同，别用本工具。"
                     "\n   缺失 key: %s"
                     "\n   先手动 diff 几个模板行确认两支是不是同基线。" % (path, missing[:8]))

        kept = [l for l in lines if not (l and keyof(l) in dels)]
        d = len(lines) - len(kept)
        lines = kept
        idx = {keyof(l): i for i, l in enumerate(lines) if l}
        ch, add, same = 0, [], 0
        for k in sorted(upds):
            if k in idx:
                if lines[idx[k]] == upds[k]:
                    same += 1          # 已经一致（幂等重跑），不算改动
                    continue
                lines[idx[k]] = upds[k]; ch += 1
            else:
                add.append(upds[k])
        while lines and lines[-1] == "":
            lines.pop()
        lines += add + [""]
        if d == 0 and ch == 0 and not add:
            print("  %-46s [OK] 已同步（%d 行内容已一致），跳过" % (path.split("/")[-1], same))
        else:
            print("  %-46s 删%-3d 改%-3d 新增%-3d%s" % (
                path.split("/")[-1], d, ch, len(add),
                ("  (另有 %d 行已一致)" % same) if same else ""))
        tot[0] += d; tot[1] += ch; tot[2] += len(add)
        plan.append((p, lines, path, new, old))

    print("  ---- 合计 删%d 改%d 新增%d ----" % tuple(tot))
    if a.dry_run:
        print("  (dry-run，未落盘)"); return 0
    for p, lines, _, _, _ in plan:
        io.open(p, "w", encoding="utf-8", newline="").write("\n".join(lines))

    print("\n=== 逐字节校验：目标支这些行必须与源支 head 完全相同 ===")
    bad = 0
    for p, _, path, new, old in plan:
        q = {keyof(l): l for l in io.open(p, "r", encoding="utf-8", newline="").read().split("\n") if l}
        for k in sorted(k for k, v in new.items() if old.get(k) != v):
            if q.get(k) != new[k]:
                print("  [X] %s key=%s 内容不一致" % (path, k)); bad += 1
        for k in sorted(k for k in old if k not in new):
            if k in q:
                print("  [X] %s key=%s 应删未删" % (path, k)); bad += 1
    print("  不一致 %d 处%s" % (bad, "" if bad else "  [OK]"))
    if bad:
        print("\n[!] 有不一致，别提交。")
    else:
        print("\n下一步（本工具管不了，必须自己跑）：")
        print("  1. Tools/table_exporter/ExportTable.py -> exit0 + loc/md5 签名齐 + 零 Exception")
        print("  2. 业务校验：断链 / 组内行 id 连续 / 限量 / 白名单")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
