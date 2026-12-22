# -*- coding: utf-8 -*-
"""x3_i18n_keyset_diff.py -- i18n key 集合跨 ref 比对：查「这次合并/这段历史有没有净丢 key」

背景（2026-09-10 弹弹乐界面显示 key 原文事故）：
功能分支合主干时把 Text 表整表取了自己那侧，净删 43 个 LC_* 自定义 key。
代码里 `LocalizationMgr.Get("LC_xxx")` 查不到就把 **key 原文显示在界面上**
（330 实机：庆典弹弹乐界面中部直接显示 LC_EVENT_2025anni_marble_gacha_tip1）。

☠☠ **本工具存在的唯一理由 = 口径**。当时那份人工报告按 Text 表「首列整串」做集合差，
报出「净丢 115 个 key」——**虚高 2.7 倍**。Text 表首列是 `TXT_A|TXT_B|TXT_C` 打包形式，
扫描器会按 cn 值把同值 key 合并/重组到不同行，**一次正常重组就被算成大批丢失**：
    整串口径: 丢 112 串 / 增 102 串
    拆 | 口径: 真丢 43 个，另 2042 个只是搬了行（TXT_UnitConfigMonster 990 / TXT_Pack 571 ...）
按虚高数字去"恢复"，会把两千多个 key 的合法重组覆盖掉 —— **比原事故更严重**。
所以：数 key 丢失**必须拆 `|`**，本工具就是把这个口径钉死。

用法:
  # 比两个 ref（最常用：合并前 vs 合并后）
  python x3_i18n_keyset_diff.py --before 587b54a2 --after origin/qa

  # 审一个 merge commit：自动取它的两个父，看结果是否 < union(两父)
  python x3_i18n_keyset_diff.py --merge 3dd77e17

  # 顺 first-parent 链逐笔定位「key 是在哪一笔消失的」（探针 key）
  python x3_i18n_keyset_diff.py --trace LC_EVENT_2025anni_marble_gacha_tip1 --range 587b54a2..bcb73271

  # 多分支存活体检（给一批 key 找干净的恢复源）
  python x3_i18n_keyset_diff.py --survive KEY1,KEY2 --refs origin/qa,origin/dev,origin/master

  --repo 指 x3-project 仓根或 worktree（默认 C:/x3-project）；--list 列出全部丢失 key
退出码: 0=无净丢 / 1=有净丢（可当 CI/hook 卡口）

☠ 其它两个必须知道的口径坑
  1. **逻辑行重组要认 4 种前缀 `TXT_ / Text_ / LC_ / lc_`**。Text 表有裸换行多行 cell，
     按物理行解析会截断；只认 TXT_/Text_ 会把 LC_ 行并进上一行（本工具已处理）。
  2. **cell 级损失（行还在、译文被回退）本工具不管**，那要用真 3-way 判据
     （O==A!=B 且 M==A），仓库里已有 `scripts/server_merge_audit.py`，
     但它**默认 `--exclude i18n/`**，排查这类事故必须手加 `--include-i18n`，否则是假绿灯。
     别用「现值==对方旧值」当判据——分不清"错误取了对方值"和"正确取了对方新值"，会虚高 60 倍
     （同一次合并：错判据 797 cell，真 3-way 判据 13 cell）。

☠ 2026-09-23 切到 x3-project：老仓 C:/x3/gdconfig 及 gdcfg-* worktree 2026-09-22 起全禁用（连查询都不许）。
  --repo 默认 C:/x3-project，表路径前缀 gdconfig/tsv/；C:/x3-project/gdconfig 本身是老仓嵌套 checkout，
  传它会被 x3_repo_root.resolve 自动回退到仓根（否则 git 读到的是老仓）。
"""
import argparse
import os
import re
import subprocess
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

DEFAULT_REPO = RR.DEFAULT_REPO
REL = RR.I18N_TEXT        # 'gdconfig/tsv/i18n/Text__Text.tsv'（仓根相对）
PREFIXES = ("TXT_", "Text_", "LC_", "lc_")


def sh(repo, *a):
    return subprocess.run(["git", "-C", repo] + list(a), capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def keyset(repo, ref, rel=REL):
    """返回 (key集合, 逻辑行数)。逻辑行重组 + 按 | 拆包 —— 这两步是本工具的全部价值"""
    txt = sh(repo, "show", "%s:%s" % (ref, rel))
    if not txt:
        sys.exit("取不到 %s:%s（ref 不存在？）" % (ref, rel))
    ks, nrow = set(), 0
    for ln in txt.split("\n"):
        if ln.startswith(PREFIXES):        # 只有这 4 种前缀开头才算新逻辑行
            nrow += 1
            ks.update(k for k in ln.split("\t")[0].split("|") if k)
    return ks, nrow


def pfx(k):
    m = re.match(r"((?:TXT|Text|LC|lc)_[A-Za-z]+)", k)
    return m.group(1) if m else k[:18]


def report(lost, added, show_all):
    if lost:
        print("\n丢失按前缀:")
        for p, n in Counter(pfx(k) for k in lost).most_common():
            print("     %-28s %d" % (p, n))
        arr = sorted(lost) if show_all else sorted(lost)[:20]
        print("\n丢失明细%s:" % ("" if show_all else "（前 20 个，--list 看全部）"))
        for k in arr:
            print("   " + k)
    if added:
        print("\n新增按前缀:")
        for p, n in Counter(pfx(k) for k in added).most_common(8):
            print("     %-28s %d" % (p, n))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=DEFAULT_REPO, help="x3-project 仓根或 worktree（默认 C:/x3-project；老仓一律拒绝）")
    ap.add_argument("--before")
    ap.add_argument("--after")
    ap.add_argument("--merge", help="审一个 merge commit（自动取两父，判结果是否 < union）")
    ap.add_argument("--trace", help="探针 key：顺 first-parent 链找它在哪一笔消失")
    ap.add_argument("--range", help="配合 --trace，如 587b54a2..bcb73271")
    ap.add_argument("--survive", help="逗号分隔的 key，查它们在各 ref 的存活情况")
    ap.add_argument("--refs", default="origin/qa,origin/dev_festival,origin/dev,origin/master")
    ap.add_argument("--list", action="store_true", help="列出全部丢失 key")
    a = ap.parse_args()
    R = RR.resolve(a.repo)

    if a.survive:
        keys = [k.strip() for k in a.survive.split(",") if k.strip()]
        print("=== key 存活体检（找干净的恢复源）===")
        for ref in [x.strip() for x in a.refs.split(",") if x.strip()]:
            ks, _ = keyset(R, ref)
            miss = [k for k in keys if k not in ks]
            print("  %-22s key总数=%-7d 缺 %d/%d %s"
                  % (ref, len(ks), len(miss), len(keys),
                     "✅ 全有(可作恢复源)" if not miss else ""))
            if miss and len(miss) < len(keys):
                print("      缺: %s" % ",".join(miss[:10]))
        return 0

    if a.trace:
        assert a.range, "--trace 需要配 --range A..B"
        chain = [c for c in sh(R, "log", "--first-parent",
                               "--format=%h|%ci|%an|%s", a.range).strip().split("\n") if c]
        print("first-parent 链 %s 共 %d 笔，探针 %s\n" % (a.range, len(chain), a.trace))
        prev = None
        for c in reversed(chain):
            h, t, an, s = c.split("|", 3)
            now = a.trace in keyset(R, h)[0]
            flag = "   ⬅⬅⬅ 就是这笔删掉的" if (prev is True and not now) else ""
            print("  %s %s %-12s %s %s%s"
                  % (h, t[:16], an[:12], "有" if now else "❌无", s[:50], flag))
            prev = now
        return 0

    if a.merge:
        ps = sh(R, "log", "-1", "--format=%p", a.merge).split()
        assert len(ps) >= 2, "%s 不是 merge commit" % a.merge
        (k1, r1), (k2, r2) = keyset(R, ps[0]), keyset(R, ps[1])
        km, rm = keyset(R, a.merge)
        union = k1 | k2
        lost = union - km
        print("=== 审 merge %s ===" % a.merge)
        print("  父1 %s: key %d / 行 %d" % (ps[0][:9], len(k1), r1))
        print("  父2 %s: key %d / 行 %d" % (ps[1][:9], len(k2), r2))
        print("  结果      : key %d / 行 %d" % (len(km), rm))
        print("  union(两父): key %d" % len(union))
        print("\n  %s 相对 union 丢 %d 个 key"
              % ("🔴" if lost else "✅", len(lost)))
        # 判「是否整表批量选边」——合并结果 blob == 某一侧父的 blob
        mb = sh(R, "rev-parse", "%s:%s" % (a.merge, REL)).strip()
        for i, p in enumerate(ps[:2], 1):
            if sh(R, "rev-parse", "%s:%s" % (p, REL)).strip() == mb:
                print("  ⚠️ 结果 blob == 父%d 的 blob ⇒ 整表取了那一侧（批量选边，非真 3-way）" % i)
        report(lost, km - union, a.list)
        return 1 if lost else 0

    assert a.before and a.after, "要么 --before/--after，要么 --merge / --trace / --survive"
    (kb, rb), (ka, ra) = keyset(R, a.before), keyset(R, a.after)
    lost, added = kb - ka, ka - kb
    print("=== %s → %s ===" % (a.before, a.after))
    print("  before: key %d / 逻辑行 %d" % (len(kb), rb))
    print("  after : key %d / 逻辑行 %d" % (len(ka), ra))
    print("  丢 %d / 增 %d / 净 %+d" % (len(lost), len(added), len(ka) - len(kb)))
    report(lost, added, a.list)
    print("\n%s" % ("🔴 有净丢 key —— 玩家端表现：LC_*/lc_* 缺 key 会**显示 key 原文**，"
                    "TXT_* 缺 key 显示空白" if lost else "✅ 无 key 丢失"))
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
