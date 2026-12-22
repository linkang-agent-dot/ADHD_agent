# -*- coding: utf-8 -*-
r"""X3 批量审「近 N 个合并有没有把我方已有的行丢掉」，并用内容指纹区分「改号 vs 真丢失」。

2026-09-08 沉淀。起因=周年史诗皮肤礼包奖励组被 qa->dev_festival 合并从 6 行砍到 1 行，
官方 `x3_merge_lossaudit.py` **没报出来**（它判据是「组在不在」，组还在就算过）。
用户问「还有没有类似的问题」→ 现写了两段脚本扫 18 个合并，本脚本把那两段固化。

★ 与 `x3_merge_lossaudit.py` 的分工
  官方那个：审**单次**合并、双向、按业务键、内建「对侧有意删除」豁免 —— 适合合完立刻自查。
  本脚本  ：审**近 N 个**合并、单向（只看我方丢没丢）、按行 id + **内容指纹判改号** ——
            适合回头排查「历史上有没有被冲过」。两个互补，别拿一个替另一个。

★ 三层判据（缺任何一层都会得出错结论）
  1) A 类 = 我方(first-parent)有、**对侧也还留着**、合并结果没了 => **确定被冲**，优先级最高
  2) B 类 = 我方有、对侧也没有 => 待定性（对侧有意删 / 双方都丢 / 改号）
  3) 对 B 类做**内容指纹**反查：拿「不含行 id 的关键列」(如 Reward 的 组+道具+数量) 在合并结果里找，
     能对上 => **只是改号，不是丢失**。本次靠这一层把 16 处 B 类消化到只剩少数几处。

☠ 三个假阳性来源（都实测踩过，脚本已处理前两个）
  1) **表头说明行**：按 col1 裸取 id 会把 `0/填空=不导出该行数据` / `10=模板：大转盘` 当成键
     => 只认**纯数字** id。
  2) **i18n 表**：col1 是文本/多 key 打包，整表不适用行 id 口径 => 默认跳过 `gdconfig/tsv/i18n/`。
  3) **Reward 的「道具名」列 9.8% 本来就是空的**（34601 行里 3386 行空）——那是给策划看的
     可选注释列，客户端按道具 id 查 Item 表取名。**别把它当坏数据报**（本次差点误报
     深海罗盘抽奖券 13023/13024）。

★ 性能：对每个合并只比**它实际改过的表**（`git diff --name-only P1 M`），
  否则 510 张表 × N 个合并会跑到天荒地老。

用法:
  python x3_merge_row_audit.py --repo C:/x3p-wt-<短名> --branch origin/dev_festival -n 18
  python x3_merge_row_audit.py --repo ... --branch origin/qa -n 10 --show-b   # 连 B 类明细一起看

⚠️ 在**自己的 worktree** 里跑，别指主仓 —— 主仓有 PreToolUse 隔离闸门
（见 memory workflow_x3_multiagent_worktree），且节日期多会话并行时主仓「干净」是假象。
  （本工具只读 git 对象，不写工作区；--repo 给 x3-project 主仓根也能读到同样的提交。）

☠ 2026-09-23 切到 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
  --repo 默认 C:/x3-project，表路径前缀 gdconfig/tsv/；C:/x3-project/gdconfig 本身是老仓嵌套 checkout，
  传它会被 x3_repo_root.resolve 自动回退到仓根（否则 git 读到的是老仓）。
"""
from __future__ import annotations
import argparse, collections, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

# 各表的「业务指纹」列（0 基，不含行 id）；没列出的表退化为「只按 id 判」，不做改号判别
# key 是仓根相对路径（x3-project 布局 gdconfig/tsv/...）
FINGERPRINT = {RR.TSV + k: v for k, v in {
    "Reward__Reward.tsv": (1, 3, 5),                        # 组, 道具id, 数量
    "Pack__Pack.tsv": (2, 6),                               # 名, 价格
    "ActvBattlePassScore__BattlePassScoreReward.tsv": (1, 2, 3),
    "ActvExchange__ActvExchange.tsv": (1, 2, 3),
    "ActvTask__ActvTask.tsv": (1, 2, 3),
    "ActvVoyage__ActvVoyageOtherReward.tsv": (1, 2, 3),
    "Shop__ShopItemCfg.tsv": (1, 2, 3),
    "ActvOnline__ActvOnline.tsv": (1, 5),                   # 备注, ActvType
}.items()}


def git(repo, *a):
    return subprocess.run(["git", *a], cwd=repo, capture_output=True).stdout.decode("utf-8", "replace")


def rows_of(repo, rev, path):
    """{行id: 列数组}；只认纯数字 id（滤掉表头说明行）。"""
    d = {}
    for ln in git(repo, "show", f"{rev}:{path}").splitlines():
        c = ln.split("\t")
        if c and c[0].strip().isdigit():
            d[c[0].strip()] = c
    return d


def fp(cols, cells):
    return tuple((cells[i].strip() if len(cells) > i else "") for i in cols)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根或 worktree 根（默认 C:/x3-project；老仓一律拒绝）")
    ap.add_argument("--branch", default="origin/dev_festival")
    ap.add_argument("-n", type=int, default=18, help="扫近 N 个 first-parent 合并")
    ap.add_argument("--show-b", action="store_true", help="连 B 类明细一起打印")
    a = ap.parse_args()
    a.repo = RR.resolve(a.repo)
    chk = subprocess.run(["git", "-C", a.repo, "rev-parse", "--verify", a.branch], capture_output=True)
    if chk.returncode != 0:
        print(f"🔴 分支/rev 解析失败: {a.branch}")
        return 4

    merges = git(a.repo, "rev-list", "--first-parent", "--merges", f"-{a.n}", a.branch).split()
    print(f"仓库 {a.repo}\n分支 {a.branch}\n扫 {len(merges)} 个合并提交\n")

    A, B, RENUM = [], [], []
    for m in merges:
        ps = git(a.repo, "log", "-1", "--format=%P", m).split()
        if len(ps) < 2:
            continue
        p1, p2 = ps[0], ps[1]
        subj = git(a.repo, "log", "-1", "--format=%s", m).strip()[:56]
        changed = [x for x in git(a.repo, "diff", "--name-only", p1, m).splitlines()
                   if x.endswith(".tsv") and x.startswith(RR.TSV)
                   and not x.startswith(RR.TSV + "i18n/")]
        for f in changed:
            ours, mrg = rows_of(a.repo, p1, f), rows_of(a.repo, m, f)
            if not ours:
                continue
            lost = set(ours) - set(mrg)
            if not lost:
                continue
            theirs = rows_of(a.repo, p2, f)
            hard = {k for k in lost if k in theirs}      # 对侧也留着 => 确定被冲
            soft = lost - hard
            if hard:
                A.append((m[:8], subj, f, sorted(hard)))
            if not soft:
                continue
            cols = FINGERPRINT.get(f)
            if cols:
                have = collections.Counter(fp(cols, c) for c in mrg.values())
                renum = {k for k in soft if have[fp(cols, ours[k])] > 0}
                gone = soft - renum
                if renum:
                    RENUM.append((m[:8], subj, f, sorted(renum)))
                if gone:
                    B.append((m[:8], subj, f, sorted(gone), ours, cols))
            else:
                B.append((m[:8], subj, f, sorted(soft), ours, None))

    bar = "=" * 76
    print(bar)
    print("🔴 A 类 · 确定被冲（我方有、对侧也还留着、合并结果没了）—— 优先修这些")
    print(bar)
    if not A:
        print("  无")
    for h, s, f, ks in A:
        print(f"  {h} {s}\n     {f}  {len(ks)} 个: {ks[:12]}")

    print("\n" + bar)
    print("🟢 已判定为「只是改号」（内容指纹在合并结果里找得到）—— 不用管")
    print(bar)
    if not RENUM:
        print("  无")
    for h, s, f, ks in RENUM:
        print(f"  {h} {s}\n     {f}  {len(ks)} 个: {ks[:10]}")

    print("\n" + bar)
    print("🟡 B 类 · 指纹也找不回 —— 人工定性：追删除提交看 message 写没写「下架/移除/拆期」")
    print(bar)
    if not B:
        print("  无")
    for h, s, f, ks, ours, cols in B:
        print(f"  {h} {s}\n     {f}  {len(ks)} 个")
        if a.show_b and cols:
            for k in ks[:8]:
                print("        id=%-10s %s" % (k, " | ".join(str(x)[:22] for x in fp(cols, ours[k]))))

    print("\n" + bar)
    print("定性口诀：base 有无是决定性判据（base 无 + 我方有 = 我方新增被冲）；")
    print("          再 `git log -S'<id>' <对侧分支> -- <表>` 看删除那笔的 commit message。")
    print("          写着「下架/移除/拆期」= 有意；是 Merge/Revert = 事故。")
    print(bar)


if __name__ == "__main__":
    sys.exit(main())
