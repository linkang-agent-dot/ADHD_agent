# -*- coding: utf-8 -*-
"""合并「吞内容」体检：零内容合并 + 二进制/资源被静默删除。

为什么要有它（2026-08-27 斯库拉立绘打包事故）
---------------------------------------------
gdconfig 那套 `x3_merge_lossaudit.py` 只审 **tsv/i18n 的文本行**，
对「一个二进制文件整个消失」是**完全盲的**；而 client 代码仓（C:/x3-project）
连 tsv3way driver 都没有（只有 `*.png merge=lfs` 之类），出事时没有任何东西会喊。

两个 driver 够不着的盲区（这也是「装了 driver 也拦不住」的原因）：
  A. 零内容合并（`git merge -s ours` / 先 merge 再全量还原）
     —— 策略层就定了结果树，**根本不进三方合并**，任何 merge driver 一次都不会被调用。
  B. 「一侧删除、另一侧没碰」
     —— 在 **tree 层**就判定为「删除意图明确」，同样不下发到 content merge，
        不报冲突、不调 driver、零提示。而同一批改动里的**文本**登记表两边都改过 → 必冲突 → 人来解 →
        人自然保住自己那侧的登记行 ⇒ 登记还在、实体没了 ⇒ 打包报资源缺失。

用法
----
    python x3_merge_asset_loss_check.py                 # 体检 HEAD（若 HEAD 是 merge）
    python x3_merge_asset_loss_check.py <merge_rev>
    python x3_merge_asset_loss_check.py --range origin/dev~50..origin/dev   # 扫一段历史里所有 merge
    python x3_merge_asset_loss_check.py <merge_rev> --list                  # 打全部被吞文件名

退出码：0 = 干净；1 = 发现吞内容（可直接挂 pre-push / CI）。

判据
----
1) 结果树 == 任一父的树  ⇒ 等价 -s ours / -s theirs，另一父内容**全丢**。（致命）
2) 相对某个父 P 是 D（删除）、且该文件在 merge-base **不存在**
   ⇒ 这是 P 侧新增的内容，正确 3-way 必须保留，被吞了。（致命）
3) 相对某个父 P 是 D、且在 base 存在、但在另一父里**没被改过**
   ⇒ 「一侧删、一侧没碰」的静默删除。git 行为上合法，但资源类文件极可能是误伤，
      需要人确认是不是真要删。（警告；资源类扩展名会升级为致命）
"""
import argparse
import functools
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 实体资源扩展名：这些一旦被吞，基本等于线上/打包事故，不给「警告」待遇
ASSET_EXT = (
    ".png", ".jpg", ".jpeg", ".tga", ".psd", ".gif", ".bmp",
    ".mp3", ".ogg", ".wav",
    ".mp4", ".avi",
    ".fbx", ".obj", ".anim", ".controller", ".prefab", ".unity", ".mat", ".shader",
    ".spine", ".skel", ".atlas",
    ".ttf", ".otf", ".bundle", ".bytes",
)


def git(*args):
    r = subprocess.run(["git"] + list(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "").rstrip("\n")


def rev(x):
    rc, out = git("rev-parse", "--verify", "--quiet", x)
    return out.strip() if rc == 0 else None


def parents(m):
    _, out = git("log", "-1", "--format=%P", m)
    return out.split()


@functools.lru_cache(maxsize=None)
def tree_paths(r):
    # One frozen tree read instead of one cat-file process per deleted path.
    rc, out = git("ls-tree", "-r", "--name-only", "-z", r)
    if rc:
        raise RuntimeError("Cannot read tree paths: " + r)
    return frozenset(p for p in out.split("\0") if p)


def exists(r, path):
    return path in tree_paths(r)


def is_asset(path):
    return path.lower().endswith(ASSET_EXT)


def check_merge(m, show_list=False):
    """返回 (fatal_count, warn_count)"""
    ps = parents(m)
    _, subject = git("log", "-1", "--format=%h %an %ad %s", "--date=short", m)
    if len(ps) < 2:
        print("跳过（不是 merge）：%s" % subject)
        return 0, 0

    print("=" * 78)
    print("体检 merge: %s" % subject)
    for i, p in enumerate(ps, 1):
        _, s = git("log", "-1", "--format=%h %an %ad %s", "--date=short", p)
        print("  父%d: %s" % (i, s))

    fatal = warn = 0
    mtree = rev(m + "^{tree}")

    # 判据 1：结果树 == 某个父的树
    for i, p in enumerate(ps, 1):
        if rev(p + "^{tree}") == mtree:
            other = [x for j, x in enumerate(ps, 1) if j != i]
            print("\n  ❌ 致命：结果树 == 父%d 的树 ⇒ 零内容合并（等价 -s ours）" % i)
            print("     父%s 的内容一个字节都没合进来，但已被记成祖先、永久污染 merge-base。" % ",".join(str(j) for j in range(1, len(ps) + 1) if j != i))
            for o in other:
                d = [x for x in git("diff", "--name-only", "-z", "--diff-filter=D", o, m)[1].split("\0") if x]
                print("     相对该父丢失 %d 个文件。" % len(d))
            print("     处置：回退这次合并，改走真 3-way merge（有冲突就解冲突）。")
            fatal += 1

    # 判据 2/3：逐父看被删掉的文件
    for i, p in enumerate(ps, 1):
        others = [x for j, x in enumerate(ps, 1) if j != i]
        deleted = git("diff", "--name-only", "-z", "--diff-filter=D", p, m)[1].split("\0")
        deleted = [d for d in deleted if d]
        if not deleted:
            continue

        eaten, silent = [], []
        base = None
        for o in others:
            _, b = git("merge-base", p, o)
            base = b.strip()
            break
        for f in deleted:
            in_base = exists(base, f) if base else True
            if not in_base:
                eaten.append(f)                      # 判据 2：p 侧新增却被扔掉
            else:
                # 判据 3：base 有、p 有、结果没有 → 另一侧删的。看另一侧是不是真「改过」
                touched = False
                for o in others:
                    if not exists(o, f):
                        touched = True               # 另一侧确实删了
                if touched:
                    silent.append(f)

        def report(title, files, level):
            nonlocal fatal, warn
            if not files:
                return
            assets = [f for f in files if is_asset(f)]
            print("\n  %s 相对父%d：%s —— 共 %d 个（其中实体资源 %d 个）"
                  % ("❌" if (level == "fatal" or assets) else "⚠️", i, title, len(files), len(assets)))
            byext = {}
            for f in files:
                byext.setdefault(f.rsplit(".", 1)[-1].lower() if "." in f else "(无扩展名)", 0)
                byext[f.rsplit(".", 1)[-1].lower() if "." in f else "(无扩展名)"] += 1
            print("     按扩展名：%s" % ", ".join("%s×%d" % (k, v) for k, v in sorted(byext.items(), key=lambda kv: -kv[1])))
            sample = files if show_list else files[:8]
            for f in sample:
                print("       - %s" % f)
            if not show_list and len(files) > 8:
                print("       ... 另 %d 个（加 --list 看全部）" % (len(files) - 8))
            if level == "fatal" or assets:
                fatal += 1
            else:
                warn += 1

        report("父侧新增的内容被扔掉（正确 3-way 必须保留）", eaten, "fatal")
        report("「一侧删、一侧没碰」的静默删除（git 合法，但资源类基本是误伤）", silent, "warn")

    if fatal == 0 and warn == 0:
        print("\n  ✅ 没有被吞的内容。")
    return fatal, warn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("merge", nargs="?", default="HEAD")
    ap.add_argument("--range", dest="rng", help="扫一段历史里所有 merge，如 origin/dev~50..origin/dev")
    ap.add_argument("--list", action="store_true", help="打全部文件名，不截断")
    a = ap.parse_args()

    if git("rev-parse", "--git-dir")[0] != 0:
        print("不在 git 仓里。"); return 2

    if a.rng:
        _, out = git("rev-list", "--merges", a.rng)
        merges = [x for x in out.splitlines() if x]
        if not merges:
            print("该区间没有 merge。"); return 0
        print("区间 %s 共 %d 个 merge\n" % (a.rng, len(merges)))
    else:
        r = rev(a.merge)
        if not r:
            print("解析不了 rev: %s" % a.merge); return 2
        merges = [r]

    tf = tw = 0
    for m in merges:
        f, w = check_merge(m, a.list)
        tf += f; tw += w

    print("\n" + "=" * 78)
    print("合计：致命 %d 项 / 警告 %d 项" % (tf, tw))
    if tf:
        print("处置顺序：①先判是不是零内容合并（是就回退重做）②再按清单 git checkout <完整版本> -- <路径> 捞回")
        print("③动过 Display_*/Path_*.asset 的，补跑 x3_dk_registry_check.py 做「登记↔实体」成对复核")
    return 1 if tf else 0


if __name__ == "__main__":
    sys.exit(main())
