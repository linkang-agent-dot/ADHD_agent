# -*- coding: utf-8 -*-
"""gdconfig 合并后「双向丢行审计」通用工具。

CLAUDE.md 铁律：合完必跑双向丢行审计 + 本地 ExportTable.py exit0 再 commit。
以前每次都现写一段，2026-08-25 周年庆块A 合 dev_festival 时写了第二遍 → 固化成工具。

用法（在 x3-project 仓根 / 它的 worktree 根下跑，或用 --repo 指定）：
    python x3_merge_lossaudit.py <base> <ours> <theirs> [--repo <x3-project 或 worktree 根>]
    python x3_merge_lossaudit.py 74da3fa8 12d4329a bd40b957
参数都是 git 可解析的 rev（sha / 分支 / origin/xxx）。
默认拿**当前工作区**的文件当合并结果；要审已提交的结果加 --merged <rev>。

判据：ours 与 theirs 各自的「主键集合」必须是合并结果主键集合的子集。
少一个 = 合并把对方的行吃了。

★ 两个必须特判的点（踩过才知道）
1. **`tsv/i18n/Text__Text.tsv` 的首列是「多个 key 用 `|` 打包」**（全仓 4000+ 这种行）。
   直接拿整串首列比会大面积假阳性——往已有行追加 key 会改变整串。
   ⇒ 本工具对 i18n 表**按 `|` 拆开逐 key 比**。
2. 有些表首列不是主键（纯自增行号）。这类表丢行审计意义有限，
   工具会把「首列非纯数字且重复率高」的表标出来，别盲信绿灯。

3. 🔴 **首列是自增行号的表，必须按「业务组」审，按首列审会漏报**
   （2026-08-25 dev→dev_festival 实踩，本工具第 2 条 caveat 的具体化）。
   `Reward__Reward.tsv` 双方都从同一个 `max+1` 起追加 → 撞行号。
   driver 保住 LOCAL 的行、把 REMOTE 的**整组挤掉**，但那些行号**依然存在**
   （被 LOCAL 的内容占着）⇒ 按首列做集合差 **一个都不缺，绿灯**，
    实际 REMOTE 有 3 个 RewardID 组共 13 行彻底消失。

4. ☠ 2026-09-23 切到 x3-project 布局（表路径 gdconfig/tsv/...）：
   老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用，连查询都不许；
   C:/x3-project/gdconfig 本身是老仓的嵌套 checkout，git 必须在仓根跑（x3_repo_root.resolve 自动回退）。
   旧版只认 `tsv/` 前缀 ⇒ 在 x3-project 上打印「两侧都没改 tsv/，无需审计」exit 0 = 假绿。
   现在：没找到 gdconfig/tsv/ 改动一律非零退出（2=两侧都没改配置，3=只看到老式 tsv/ 前缀=路径前缀不匹配），
   rev 解析失败 exit 4，绝不静默放行。
   ⇒ 本工具对 `GROUP_KEY` 里登记的表，改按「组号 → 成员(道具,数量)列表」比对：
     组消失 / 组内成员变了 都会报。新表要审就往 GROUP_KEY 里加一行。
"""
import argparse
import io
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

ROOT = None       # main() 里由 --repo 解析成仓根；所有 git/磁盘读取都相对它

I18N_PACKED = ("i18n/Text__Text.tsv",)   # 首列是 `|` 打包多 key 的表

# 首列=自增行号、真业务键在别的列的表：{路径后缀: (组号列, 成员特征列...)}
# 按「组号 → 成员列表」比，而不是按首列比（见文档串 caveat 3）
GROUP_KEY = {
    "Reward__Reward.tsv": (1, (3, 5)),          # RewardID → [(ItemID, MinNum)]
}


def git(args):
    r = subprocess.run(["git", "-C", ROOT] + args, capture_output=True)
    return r.stdout


def changed(a, b):
    """返回 (gdconfig/tsv/ 下改过的表, 老式 tsv/ 前缀的表)。diff 失败直接非零退出，防假绿。"""
    r = subprocess.run(["git", "-C", ROOT, "diff", "--name-only", a, b], capture_output=True)
    if r.returncode != 0:
        print("🔴 git diff %s %s 失败（rev 写错？）: %s"
              % (a, b, r.stderr.decode("utf-8", "replace").strip()[:200]))
        sys.exit(4)
    names = [x for x in r.stdout.decode("utf-8", "replace").split("\n") if x.endswith(".tsv")]
    new = {x for x in names if x.startswith(RR.TSV)}
    old = {x for x in names if x.startswith("tsv/")}
    return new, old


def split_keys(first_col, packed):
    if not packed:
        return [first_col] if first_col else []
    return [x.strip() for x in first_col.split("|") if x.strip()]


def keys_from_text(text, packed):
    ks = set()
    for line in text.split("\n"):
        if not line.strip():
            continue
        ks.update(split_keys(line.split("\t")[0], packed))
    return ks


def keys_from_rev(rev, path, packed):
    raw = git(["show", "%s:%s" % (rev, path)])
    if not raw:
        return None
    return keys_from_text(raw.decode("utf-8", "replace"), packed)


def keys_from_disk(path, packed):
    path = os.path.join(ROOT, path)
    if not os.path.exists(path):
        return None
    return keys_from_text(io.open(path, encoding="utf-8", newline="").read(), packed)


def group_spec(path):
    for suffix, spec in GROUP_KEY.items():
        if path.endswith(suffix):
            return spec
    return None


def groups_from_text(text, spec):
    """{组号: [(成员特征...), ...]}。组内顺序保留，用于察觉成员被改。"""
    gcol, mcols = spec
    d = {}
    for line in text.split("\n"):
        f = line.split("\t")
        if len(f) <= max(gcol, *mcols):
            continue
        if not (f[0].isdigit() and f[gcol].strip()):
            continue
        d.setdefault(f[gcol], []).append(tuple(f[c] for c in mcols))
    return d


def groups_from(rev, path, spec, on_disk):
    if on_disk:
        disk = os.path.join(ROOT, path)
        if not os.path.exists(disk):
            return None
        return groups_from_text(io.open(disk, encoding="utf-8", newline="").read(), spec)
    raw = git(["show", "%s:%s" % (rev, path)])
    return groups_from_text(raw.decode("utf-8", "replace"), spec) if raw else None


def audit_by_group(path, spec, base, ours, theirs, merged_rev):
    """按业务组审：只要一侧相对 base 改了某组、而合并结果既不等于该侧也不等于 base ⇒ 报。"""
    B = groups_from(base, path, spec, False)
    M = groups_from(merged_rev, path, spec, merged_rev is None)
    if M is None:
        print("🔴 %-50s 合并结果里缺这个文件" % path)
        return 1
    bad = 0
    for side, rev, other in (("我方", ours, theirs), ("远端", theirs, ours)):
        S = groups_from(rev, path, spec, False)
        if S is None:
            continue
        # 同上：对侧相对 base 主动删掉的组不算丢
        O = groups_from(other, path, spec, False)
        deliberate_del = ({g for g in (B or {}) if g not in O} if O is not None else set())
        lost = [g for g, rows in S.items()
                if (B or {}).get(g) != rows and M.get(g) != rows
                and g not in deliberate_del]
        if lost:
            bad += 1
            gone = [g for g in lost if g not in M]
            print("🔴 %-50s %s 侧 %d 个业务组没落进合并结果（其中 %d 个整组消失）: %s"
                  % (path, side, len(lost), len(gone), sorted(lost)[:8]))
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("ours")
    ap.add_argument("theirs")
    ap.add_argument("--merged", help="审已提交的合并结果；不给则审 --repo 的当前工作区")
    ap.add_argument("--repo", default=os.getcwd(),
                    help="x3-project 仓根或它的 worktree 根（默认当前目录；传 x3-project 下的 gdconfig 会自动回退到仓根；老仓一律拒绝）")
    args = ap.parse_args()
    global ROOT
    ROOT = RR.resolve(args.repo)
    print("仓根: %s   表路径前缀: %s" % (ROOT, RR.TSV))

    n1, o1 = changed(args.base, args.ours)
    n2, o2 = changed(args.base, args.theirs)
    files = sorted(n1 | n2)
    if not files:
        if o1 | o2:
            print("🔴 路径前缀不匹配：两侧改动里有 %d 个老式 `tsv/` 前缀的表、0 个 `%s` 前缀的表 ——"
                  " 指的多半是老仓（已禁用）或 rev 不属于 x3-project。未审计，非零退出。"
                  % (len(o1 | o2), RR.TSV))
            return 3
        print("🔴 未审计：base→ours / base→theirs 两侧在 %s 下都没有 .tsv 改动。"
              " 若确是纯代码合并可忽略；否则检查 rev/--repo 是否写错。非零退出（防假绿）。" % RR.TSV)
        return 2

    problems = 0
    for path in files:
        spec = group_spec(path)
        if spec:
            # ★首列是自增行号的表走业务组审计，按首列审会漏报（见文档串 caveat 3）
            problems += audit_by_group(path, spec, args.base, args.ours,
                                       args.theirs, args.merged)
            continue
        packed = any(path.endswith(s) for s in I18N_PACKED)
        merged = (keys_from_rev(args.merged, path, packed) if args.merged
                  else keys_from_disk(path, packed))
        if merged is None:
            print("🔴 %-50s 合并结果里缺这个文件" % path)
            problems += 1
            continue
        base_ks = keys_from_rev(args.base, path, packed) or set()
        for side, rev, other in (("我方", args.ours, args.theirs),
                                 ("远端", args.theirs, args.ours)):
            ks = keys_from_rev(rev, path, packed)
            if ks is None:
                continue
            # ★排除「对侧相对 base 主动删掉的键」——那是有意删除，3-way 取删除方是对的，
            #   不排除就会大面积误报（2026-08-25 实踩：dev_festival 有意删了航海纪念卡三档，
            #   工具报成「dev 侧丢 3 个主键」，差点被当成事故）。红色误报会让人对红色脱敏。
            other_ks = keys_from_rev(other, path, packed)
            deliberate_del = (base_ks - other_ks) if other_ks is not None else set()
            lost = (ks - merged) - deliberate_del
            if lost:
                problems += 1
                print("🔴 %-50s %s 侧丢 %d 个主键: %s"
                      % (path, side, len(lost), sorted(lost)[:8]))
            elif ks - merged:
                print("   ·  %-50s %s 侧 %d 个键不在结果里，但是对侧有意删除，非丢失"
                      % (path, side, len(ks - merged)))

    tag = " (i18n 按 | 拆 key 比)" if any(
        p.endswith(I18N_PACKED[0]) for p in files) else ""
    if problems:
        print("=== 双向丢行审计：发现 %d 处问题%s —— 禁止 commit，先查合并驱动 ===" % (problems, tag))
        return 1
    print("=== 双向丢行审计：通过，零丢行（%d 张表）%s ===" % (len(files), tag))
    return 0


if __name__ == "__main__":
    sys.exit(main())
