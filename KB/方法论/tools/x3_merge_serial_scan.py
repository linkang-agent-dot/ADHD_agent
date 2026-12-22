# -*- coding: utf-8 -*-
r"""gdconfig 合并「串列（cell 级错位拼出第三值）」专扫工具。

2026-09-08 周年庆签到奖励事故固化。补 `x3_merge_valueaudit.py` 的两个短板：
  1. valueaudit 报的是「待判定」，本案 100 处里 92 处是位移假阳性、8 处真串列，混在一起；
     本工具只报**三方一致但结果不同**的 cell ⇒ 直接给「恰好 N 处，无第 N+1 处」的收敛结论。
  2. ☠☠ **必须全列比**。第一轮我按 (组号, 道具ID, 数量) 三元组审，判「零串列」并提了 MR，
     实际同批行的 DropType/DropPara(col7/col8) 也被串成 2/0（应 1/10000），10 行漏修。
     后果比数量错严重得多：DropType=2 + Para=0 = 权重0的随机掉落 ⇒ 那件奖励**永远发不出去**。

## 什么是「串列」
`tsv3way` 是 cell 级合并：同一 col0 行号上**每列各自独立选边**。
当一侧整段行位移（典型诱因＝对侧组头多/少一行占位行），同号行在两侧根本是不同业务行，
driver 会「道具列取 A 侧、数量列取 B 侧」，拼出 base/ours/theirs **三方都不存在**的值，
且**零冲突零报错**。

## 判据
对每个业务 key（默认 (组号, 道具ID)），取「除行号列与尾列外的所有列」做元组多重集：
    ours_before == theirs  且  merged != ours_before   ⇒ 串列（真问题）
两侧本来就不同 ⇒ 是正常选边，不报。

🔴 **推论：串列「重新合并」修不了，反而会反向扩散。**
错误值一旦提交，merge-base 就前移了 ⇒ 下次 merge 时被判成「这侧单边有意改」，
3-way 会保留错值并把对侧正确值覆盖掉。
⇒ 铁律：**先手工改回、单独提交，再做任何方向的合并。**

## 用法（三个 rev 都要给，别省）
    python x3_merge_serial_scan.py <ours_before> <theirs> <merged> [--now <rev>] [--repo DIR]
      ours_before : 合并前**我方**那一侧的提交（不是 merge-base！要的是「这侧原本长什么样」）
      theirs      : 合并前**对侧**的提交
      merged      : 合并结果提交
      --now       : 另给一个「现态」rev，顺带判每处**修没修**（默认＝merged）
      --table     : 表（表名 / tsv/X.tsv / gdconfig/tsv/X.tsv），默认 gdconfig/tsv/Reward__Reward.tsv
      --key-cols  : 业务 key 列（0-indexed，逗号分隔），默认 1,3 = (RewardID, ItemID)
      --skip-cols : 比较时排除的列，默认 0 与最后一列（行号/尾部冗余行号）

示例（本案）：
    python x3_merge_serial_scan.py 0f50fe66 774aded9 868bacd1 --now origin/qa \
        --repo C:\x3-project
    （2026-09-23 默认仓已切 C:/x3-project；表路径 gdconfig/tsv/；禁用老仓 C:/x3/gdconfig 传进来会被拒 exit2）
    => 恰好 18 处：8 处 MinNum + 10 处 DropType/DropPara
"""
import argparse
import collections
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）


def git(repo, args):
    r = subprocess.run(["git", "-C", repo] + args, capture_output=True)
    return r.stdout


def load(repo, rev, table, key_cols, skip_cols):
    """rev -> {business_key: sorted[tuple(比较列)]}"""
    raw = git(repo, ["show", "%s:%s" % (rev, table)]).decode("utf-8", "replace")
    if not raw.strip():
        print("🔴 读不到 %s:%s —— rev 或表路径错了" % (rev, table))
        sys.exit(2)
    d = collections.defaultdict(list)
    ncol = 0
    for ln in raw.split("\n"):
        if not ln:
            continue
        c = ln.split("\t")
        ncol = max(ncol, len(c))
        if not c[0].isdigit():          # 跳过表头/注释行（前 6 行）
            continue
        if max(key_cols) >= len(c):
            continue
        key = tuple(c[i] for i in key_cols)
        vals = tuple(v for i, v in enumerate(c) if i not in skip_cols)
        d[key].append(vals)
    return {k: sorted(v) for k, v in d.items()}, ncol


def rowid_check(repo, table, rev_a, rev_b):
    """判 rev_a..rev_b 在该表上的 diff 里，多少是纯行号变化、多少是真内容变化。

    合并后 driver 的 col0 漂移还原会造成几百行 diff，看着吓人其实业务内容没动
    （col0 只是行序号，外键是业务 ID）。这个模式一条命令给出定性结论。
    """
    raw = git(repo, ["diff", "%s..%s" % (rev_a, rev_b), "--", table]).decode("utf-8", "replace")
    dele, add = [], []
    for ln in raw.split(chr(10)):
        if not ln or ln[0] not in "+-" or ln[:2] in ("++", "--"):
            continue
        (dele if ln[0] == "-" else add).append(ln[1:].split(chr(9)))
    if not dele and not add:
        print("该表在 %s..%s 之间无改动" % (rev_a, rev_b))
        return 0
    ncol = max(len(c) for c in dele + add)
    sig = lambda c: tuple(c[1:ncol - 1])       # 掐掉 col0 与尾列（两处行号）
    ds, as_ = collections.Counter(map(sig, dele)), collections.Counter(map(sig, add))
    only_d, only_a = ds - as_, as_ - ds
    print("表     : %s" % table)
    print("区间   : %s..%s" % (rev_a, rev_b))
    print("diff   : 删 %d 行 / 增 %d 行" % (len(dele), len(add)))
    print()
    print("除行号外内容签名比对：只在删除侧 %d，只在新增侧 %d"
          % (sum(only_d.values()), sum(only_a.values())))
    if not only_d and not only_a:
        print("=> ✅ 纯行号变化，业务内容零净变化（col0 是行序号，对引用方零影响）")
        pairs = {}
        for c in dele:
            pairs.setdefault(sig(c), [[], []])[0].append(c[0])
        for c in add:
            pairs.setdefault(sig(c), [[], []])[1].append(c[0])
        shown = 0
        print()
        print("行号映射样本：")
        for k, (o, n) in pairs.items():
            if o and n and sorted(o)[0] != sorted(n)[0] and shown < 8:
                print("  %-10s -> %-10s  %s" % (sorted(o)[0], sorted(n)[0], k[:3]))
                shown += 1
        return 0
    print()
    print("🔴 真内容变化：")
    for s_, n in list(only_d.items())[:25]:
        print("  - %s" % (s_[:6],))
    for s_, n in list(only_a.items())[:25]:
        print("  + %s" % (s_[:6],))
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("revs", nargs="*",
                    help="ours_before theirs merged（三个；--rowid-check 模式下不需要）")
    ap.add_argument("--rowid-check", nargs=2, metavar=("REV_A", "REV_B"),
                    help="另一种用法：判两个 rev 之间该表的 diff 有多少只是行号(col0/尾列)变化、"
                         "有多少是真内容变化。合并后看到「某表几百行 diff」先用这个定性。")
    ap.add_argument("--now", help="现态 rev，用来判每处修没修（默认=merged）")
    ap.add_argument("--table", default=RR.TSV + "Reward__Reward.tsv")
    ap.add_argument("--key-cols", default="1,3")
    ap.add_argument("--skip-cols", default="")
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根/worktree（默认 %(default)s；多 agent 时代务必显式给）")
    a = ap.parse_args()

    repo = RR.resolve(a.repo)   # 拒老仓；gdconfig 自动回退仓根
    a.table = RR.to_rel(a.table)
    key_cols = [int(x) for x in a.key_cols.split(",")]

    if a.rowid_check:
        return rowid_check(repo, a.table, a.rowid_check[0], a.rowid_check[1])
    if len(a.revs) != 3:
        ap.error("要 3 个 rev（ours_before theirs merged），或改用 --rowid-check A B")
    a.ours_before, a.theirs, a.merged = a.revs
    # 先探一行拿列数，决定默认 skip
    probe, ncol = load(repo, a.merged, a.table, key_cols, set())
    skip = set(int(x) for x in a.skip_cols.split(",") if x.strip()) or {0, ncol - 1}

    print("仓库   : %s" % repo)
    print("表     : %s   (列数 %d, 比较时排除列 %s)" % (a.table, ncol, sorted(skip)))
    for label, rev in (("ours_before", a.ours_before), ("theirs", a.theirs), ("merged", a.merged)):
        head = git(repo, ["log", "--oneline", "-1", rev]).decode("utf-8", "replace").strip()
        print("%-12s: %s" % (label, head))
    print()

    O, _ = load(repo, a.ours_before, a.table, key_cols, skip)
    T, _ = load(repo, a.theirs, a.table, key_cols, skip)
    M, _ = load(repo, a.merged, a.table, key_cols, skip)
    N = M
    if a.now:
        N, _ = load(repo, a.now, a.table, key_cols, skip)

    serial = [k for k in (set(O) & set(T) & set(M)) if O[k] == T[k] and M[k] != O[k]]
    print("=== 串列（三方一致但合并结果不同）: %d 处 ===" % len(serial))
    if not serial:
        print("✅ 零串列。注意这不代表合并没问题——丢行/撞号要另跑 "
              "x3_merge_lossaudit.py / x3_merge_id_collide.py")
        return 0

    unfixed = [k for k in serial if N.get(k) != O[k]]
    if a.now:
        print("    其中现态(%s)已修 %d 处，仍未修 %d 处\n"
              % (a.now, len(serial) - len(unfixed), len(unfixed)))

    for k in sorted(serial):
        mark = "  " if (a.now and N.get(k) == O[k]) else "🔴"
        print("%s key=%s" % (mark, "/".join(k)))
        print("      应为: %s" % (O[k],))
        print("      现在: %s" % (N.get(k),))
        # 指出具体哪一列被串
        cols = [i for i, _ in enumerate(range(ncol)) if i not in skip]
        for want_row, got_row in zip(O[k], N.get(k) or []):
            diff = [(cols[i], want_row[i], got_row[i])
                    for i in range(min(len(want_row), len(got_row)))
                    if want_row[i] != got_row[i]]
            if diff:
                print("      串了的列: %s"
                      % ", ".join("col%d %r->%r" % d for d in diff))
    print("\n🔴 别用「重新合并」修这些——merge-base 已前移，再合会把错值当"
          "「单边有意改」保留、并覆盖对侧正确值。必须手工改回后单独提交。")
    return 1 if unfixed else 0


if __name__ == "__main__":
    sys.exit(main())
