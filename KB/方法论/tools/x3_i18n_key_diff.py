# -*- coding: utf-8 -*-
r"""比两个 rev(分支/提交) 的 i18n key 集合差异 —— 抓「key 被静默冲掉」的回归。

2026-09-08 固化（同一段逻辑当天手写三遍＝该成工具了）。

## 为什么需要它
`tsv/i18n/Text__Text.tsv` 的 col0 是「同中文多 key 用 `|` 打包」的**整行字符串**。
任何**基于旧基线快照**的分支合并 / i18n 重建都是**整行重写**
⇒ 后加的 key 从串里消失，而 **行还在、值还对、零冲突、零报错**，
`x3_merge_lossaudit.py` 也查不出来（那一行的其它 key 都在）。

**实证（2026-09-08）**：MR !618 往 qa 补的 `TXT_Pack_Tag_130070/130071` 合进 qa 后确认存在，
两小时后又没了 —— `68d51746 Merge branch 'qa' into feature/hero-interact-affix-qa-20260907`
（旧基线快照，同批提交自述「直推会丢 277 个 key」）把它俩冲掉了。已由 !629 修回。

⇒ **铁律：改过 i18n 的 MR 合掉之后必须回查自己的 key 还在不在。**
只看「我提交了、MR 合了」＝可能已被回滚而不自知。

## 用法
    python x3_i18n_key_diff.py <revA> <revB> [--repo DIR] [--prefix TXT_Pack_Tag_] [--expect k1,k2]
      revA/revB : 任意 git rev（origin/qa、origin/dev_festival、提交号…）
      --prefix  : 只看某前缀的 key（如只关心礼包角标）
      --expect  : 断言这些 key 在**两侧都必须存在**，缺了 exit 1（挂 CI / 收工自检用）

示例：
    python x3_i18n_key_diff.py origin/qa origin/dev_festival --repo C:\x3-project
    python x3_i18n_key_diff.py origin/qa origin/dev_festival \
        --expect TXT_Pack_Tag_130070,TXT_Pack_Tag_130071

## ☠ 差集要分三类判读，别一股脑当丢失
1. **对侧新功能** ⇒ 正常分叉。判法：去配置表看主行在不在
   （实证：qa 缺 `TXT_ActvOnline_ActvName_100621-623`，是因为 qa 连 ActvOnline 100621-623 这三行都没有）。
2. **主干正常内容** ⇒ qa 独有几百个属这类，不是 df 丢了。
3. **曾经有过又没了 ＝ 真回归** ⇒ 必须修。坐实方法：
       for r in $(git rev-list --first-parent -15 origin/qa); do
         echo "$r $(git -C C:/x3-project show $r:gdconfig/tsv/i18n/Text__Text.tsv | grep -c '<KEY>')"
       done
   找 1→0 的那个提交就是元凶。
   修法＝在缺的那侧重新挂回，**形态与对侧逐字节相同**（省得下次合并又冲突）。

☠ 2026-09-23 切到 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
  --repo 默认 C:/x3-project，表路径前缀 gdconfig/tsv/；C:/x3-project/gdconfig 本身是老仓嵌套 checkout，
  传它会被 x3_repo_root.resolve 自动回退到仓根（否则 git 读到的是老仓）。
"""
import argparse
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

TABLE = RR.I18N_TEXT      # 'gdconfig/tsv/i18n/Text__Text.tsv'（仓根相对）


def load(repo, rev):
    raw = subprocess.run(["git", "-C", repo, "show", "%s:%s" % (rev, TABLE)],
                         capture_output=True).stdout.decode("utf-8", "replace")
    if not raw.strip():
        print("🔴 读不到 %s:%s —— rev 或仓库路径错了" % (rev, TABLE))
        sys.exit(2)
    keys, rows = set(), 0
    for ln in raw.split("\n"):
        if not ln:
            continue
        rows += 1
        for k in ln.split("\t")[0].split("|"):      # ☠ 必须按 | 拆，行首精确匹配会漏掉所有多键行
            k = k.strip()
            if k.startswith(("TXT_", "Text_")):
                keys.add(k)
    return keys, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rev_a")
    ap.add_argument("rev_b")
    ap.add_argument("--repo", default=RR.DEFAULT_REPO,
                    help="x3-project 仓根或 worktree 根（默认 C:/x3-project；老仓一律拒绝）")
    ap.add_argument("--prefix", default="")
    ap.add_argument("--expect", default="", help="逗号分隔；这些 key 两侧都必须有，缺了 exit 1")
    ap.add_argument("--limit", type=int, default=40)
    a = ap.parse_args()

    repo = RR.resolve(a.repo)
    A, ra = load(repo, a.rev_a)
    B, rb = load(repo, a.rev_b)
    if a.prefix:
        A = {k for k in A if k.startswith(a.prefix)}
        B = {k for k in B if k.startswith(a.prefix)}

    print("仓库 : %s" % repo)
    if a.prefix:
        print("前缀 : %s" % a.prefix)
    print("%-28s %d 行 / %d key" % (a.rev_a, ra, len(A)))
    print("%-28s %d 行 / %d key" % (a.rev_b, rb, len(B)))

    only_b, only_a = sorted(B - A), sorted(A - B)
    print("\n=== %s 有而 %s 缺: %d 个 ===" % (a.rev_b, a.rev_a, len(only_b)))
    for k in only_b[:a.limit]:
        print("   %s" % k)
    if len(only_b) > a.limit:
        print("   ... 还有 %d 个" % (len(only_b) - a.limit))
    print("\n=== %s 有而 %s 缺: %d 个 ===" % (a.rev_a, a.rev_b, len(only_a)))
    for k in only_a[:a.limit]:
        print("   %s" % k)
    if len(only_a) > a.limit:
        print("   ... 还有 %d 个" % (len(only_a) - a.limit))

    print("\n☠ 差集分三类判读：①对侧新功能(去配置表看主行在不在)=正常分叉  "
          "②主干正常内容  ③曾有过又没了=真回归(用 --first-parent 链找 1→0 断点)")

    rc = 0
    if a.expect:
        want = [k.strip() for k in a.expect.split(",") if k.strip()]
        print("\n=== 断言 %d 个 key 两侧都在 ===" % len(want))
        for k in want:
            ina, inb = k in A, k in B
            ok = ina and inb
            rc |= 0 if ok else 1
            print("  %s %-38s %s=%s  %s=%s"
                  % ("[OK]" if ok else "[NG]", k, a.rev_a, "有" if ina else "缺",
                     a.rev_b, "有" if inb else "缺"))
        if rc:
            print("\n🔴 有 key 缺失。若该 key 曾经合入过 ⇒ 是被旧基线分支合并静默冲掉的回归，"
                  "按 docstring 里的 --first-parent 链找元凶后重新挂回。")
    return rc


if __name__ == "__main__":
    sys.exit(main())
