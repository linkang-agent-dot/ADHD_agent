# -*- coding: utf-8 -*-
"""整理两个版本之间的改动，输出可核对的分栏清单 —— 给填发布表 G 列用。

**为什么要这个脚本**：G 列的规则已经二十几条，但还是频繁漏记/错记。根因不是没规则，是
① 规则只在文档里，执行全靠人记得；② 从 commit 到 G 列的分类、剔除、归并全在脑子里，
**没有中间产物可核** —— 漏了一条只能靠"恰好知道有这个 bug"才发现。
这个脚本把判断过程摊开：每条 commit 归到哪一栏、为什么被剔除，都写出来。
漏没漏，扫一眼【不记】那栏就知道，不用靠运气。

用法：
    python collect-changes.py --from <上波commit> [--to origin/master] [--repo <路径>]
    python collect-changes.py --from 90583d1eeb7 --no-sheet   # 跳过发布表查重（省 2 秒）

⏰ 跑的时机：**出包之后、配 beta 之前**。清单出来后逐条落实到人（谁提的 / 验没验 / 该不该进），
这是最后一个能拦住误提交的位置。

⚠️ 它只做**分类和查重**，不替你写 G 列文案。措辞规则（优化写改后、bug 写改前、
只写玩家看得见的）见 references/prefill-sop.md，那部分脚本判不了。
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ---- 分类规则 -------------------------------------------------------------
# 🔴 判据是「改动的效果玩家看不看得见」，不是路径前缀。
# Editor 目录下的**资源登记**（决定资源进不进包）算玩家可见——2026-09-20 实证：
# 「补齐同游第三期头像打包资源登记」只改 GameMainLogicEditor/.../Tools.cs，
# 按路径被剔成非前端，结果漏了「与她同游第三期头像显示不出来」这条 bug。
COUNT_PATTERNS = [
    (r"^client/Assets/GameMainLogicEditor/Build/", "资源登记（决定资源进不进包）"),
    (r"^client/Assets/Editor/Config/DisplayKey/", "DisplayKey 登记（决定资源找不找得到）"),
    (r"^client/Assets/Res/Config/ProtoGen/", "配置产物（玩法数值/文案）"),
    (r"^client/Assets/Res/", "客户端资源"),
    (r"^client/Assets/Scripts/", "客户端运行时代码"),
    (r"^client/Assets/Plugins/", "客户端插件"),
]
SKIP_PATTERNS = [
    (r"^server/", "纯服务端（随服务器部署，不进 dlc）"),
    (r"^client/Tools/", "开发期工具"),
    (r"^client/Assets/Editor/", "开发期工具（非资源登记）"),
    (r"^gdconfig/", "配置源文件（产物才进包，看 ProtoGen）"),
    (r"^(docs|AIDocs)/", "文档"),
    (r"^\.(githooks|claude|codex)/", "开发流程/工具"),
    (r"^(CLAUDE|README)\.md$", "文档"),
    (r"^server/Tests/", "测试代码"),
]


# 这些是 CI/机器人账号，%an 是它们时**不是真实提交者**（squash 把原作者吞了）
ROBOT_AUTHORS = {"c6robot", "gitlab-robot", "jenkins"}


def classify(files):
    """返回 (要记的理由集合, 剔除理由集合)。两边都有 → 待判。"""
    keep, skip = set(), set()
    for f in files:
        hit = False
        for pat, why in COUNT_PATTERNS:
            if re.search(pat, f):
                keep.add(why); hit = True; break
        if hit:
            continue
        for pat, why in SKIP_PATTERNS:
            if re.search(pat, f):
                skip.add(why); hit = True; break
        if not hit and not f.endswith(".meta"):
            skip.add("未归类：%s" % f.split("/")[0])
    return keep, skip


def recent_g_columns(n=4, skip_last=True):
    """读发布表最近几行的 G 列，用于提示「这条上一波已经记过」。

    默认跳过最后一行：填表时那行往往就是本波自己，不排除会 100% 自己命中自己
    （2026-09-20 实测 6 条全是这种误报）。"""
    try:
        import gsheet_rest as R
        rows = R.read("X3_2026!A1:H200")
        end = len(rows) - 1 if skip_last else len(rows)
        out = []
        for i in range(max(0, end - n), end):
            r = (list(rows[i]) + [""] * 8)[:8]
            if r[6].strip():
                out.append((i + 1, r[6]))
        return out
    except Exception as e:
        print("  [提醒] 发布表查重跳过：%s" % str(e)[:80], file=sys.stderr)
        return []


def dup_hint(msg, gcols):
    """粗匹配：共有 6 字以上中文片段才提示。

    4 字试过，「深渊探宝」「预设编队」这类功能名必然命中，而同一功能的不同改动
    **不是重复** —— 误报多了这一栏就没人看了。"""
    # \u6ed1\u7a97\u53d6 6 \u5b57\u5b50\u4e32\uff1acommit \u548c\u8868\u91cc\u7684\u63aa\u8f9e\u603b\u6709\u51fa\u5165\uff08\u300c\u5f39\u7a97\u7684\u5427\u53f0\u56fe\u300dvs\u300c\u5f39\u7a97\u6362\u7eff\u7248\u56fe\uff1a\u5427\u53f0\u56fe\u300d\uff09\uff0c
    # \u62ff\u6574\u6bb5\u53bb\u6bd4\u5fc5\u7136\u5bf9\u4e0d\u4e0a\u2014\u20142026-09-20 \u5b9e\u6d4b\u771f\u91cd\u590d\u6f0f\u6389\u5c31\u662f\u8fd9\u4e2a\u539f\u56e0\u3002
    words = set()
    for seg in re.findall(r"[\u4e00-\u9fa5]{6,}", msg):
        for i in range(len(seg) - 5):
            words.add(seg[i:i + 6])
    for row, g in gcols:
        for w in words:
            if w in g:
                return "R%s 已记过「%s」" % (row, w)
    return None


def main():
    ap = argparse.ArgumentParser(description="整理版本间改动，输出可核对清单")
    ap.add_argument("--from", dest="frm", required=True, help="上一波的 commit")
    ap.add_argument("--to", default="origin/master", help="本波的 commit，默认 origin/master")
    ap.add_argument("--repo", default=None)
    ap.add_argument("--no-sheet", action="store_true", help="跳过发布表查重")
    args = ap.parse_args()

    repo = args.repo
    if not repo:
        d = os.getcwd()
        for _ in range(6):
            if os.path.isdir(os.path.join(d, "client")) and os.path.isdir(os.path.join(d, ".git")):
                repo = d; break
            nd = os.path.dirname(d)
            if nd == d: break
            d = nd
        repo = repo or "D:/x3-project"

    def git(*a):
        return subprocess.run(["git"] + list(a), cwd=repo, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=300).stdout

    rng = "%s..%s" % (args.frm, args.to)
    # ⚠️ 必须 -- client server：gdconfig 2026-09-20 并入主仓，不加过滤会混进它的全部历史
    #    （当天实测 4710 个 commit，过滤后 23 个）
    raw = git("log", "--no-merges", "--format=%H|%h|%an|%s", rng, "--", "client", "server").strip()
    if not raw:
        print("区间内没有 client/server 改动：%s" % rng); return
    commits = [l.split("|", 3) for l in raw.split("\n") if l.strip()]

    gcols = [] if args.no_sheet else recent_g_columns()
    keep_list, skip_list, judge_list, dup_list = [], [], [], []
    for sha, short, who, msg in commits:
        files = [f for f in git("show", "--name-only", "--format=", sha).split("\n") if f.strip()]
        keep, skip = classify(files)
        # c6robot 的 "Merge branch 'xxx' into 'master'-robot-NNN" 是单亲提交，
        # --no-merges 过滤不掉，而 message 看不出改了什么——从分支名补个提示
        mm = re.match(r"Merge branch '([^']+)'", msg)
        br = mm.group(1) if mm else None
        if mm:
            msg = msg[:30]
        item = (short, who, msg, keep, skip, br)
        if keep and skip:
            judge_list.append(item)
        elif keep:
            keep_list.append(item)
        else:
            skip_list.append(item)
        if keep or (keep and skip):
            d = dup_hint(msg, gcols)
            if d:
                dup_list.append((short, msg, d))

    W = 76
    print("=" * W)
    print("增量清单  %s" % rng)
    print("=" * W)

    def tag(w):
        # 机器人号不是真实提交者，squash 把原作者吞了 —— 标出来让人顺分支名去找人
        return w[:12] + ("(机器人号)" if w in ROBOT_AUTHORS else "")

    print("\n【要记】%d 条 —— 玩家看得见，写进 G 列" % len(keep_list))
    for short, who, msg, keep, _, br in keep_list:
        print("  %s %-18s %s" % (short, tag(who), msg[:54]))
        if br:
            print("       分支名：%s" % br)
        print("       %s" % "、".join(sorted(keep)))

    if judge_list:
        print("\n【待判】%d 条 —— 既动了要记的、也动了不记的，**人看一眼**" % len(judge_list))
        for short, who, msg, keep, skip, br in judge_list:
            print("  %s %-18s %s" % (short, tag(who), msg[:54]))
            if br:
                print("       分支名：%s" % br)
            print("       要记: %s" % "、".join(sorted(keep)))
            print("       另含: %s" % "、".join(sorted(skip)))

    print("\n【不记】%d 条 —— 逐条写明理由，**扫一眼确认没误剔**" % len(skip_list))
    for short, who, msg, _, skip, br in skip_list:
        print("  %s %-18s %s" % (short, tag(who), msg[:54]))
        print("       ✗ %s" % "、".join(sorted(skip)))

    if dup_list:
        print("\n【可能重复】%d 条 —— 上一波 G 列里出现过，别再记一遍" % len(dup_list))
        for short, msg, d in dup_list:
            print("  %s %s\n       ⚠ %s" % (short, msg[:54], d))

    print("\n" + "=" * W)
    print("要记 %d / 待判 %d / 不记 %d%s"
          % (len(keep_list), len(judge_list), len(skip_list),
             "  可能重复 %d" % len(dup_list) if dup_list else ""))
    if keep_list or judge_list:
        who_set = {w for _, w, _, _, _, _ in keep_list + judge_list}
        print("\n本波涉及提交者 %d 人：%s" % (len(who_set), "、".join(sorted(who_set))))
        bots = who_set & ROBOT_AUTHORS
        if bots:
            print("   ⚠ 其中 %s 是机器人号，squash 把原作者吞了 —— "
                  "顺着分支名 / 改动文件找到真人再确认" % "、".join(sorted(bots)))
    print("🔴 **填表在配 beta 之前做**，且每条都要落实到人 —— 逐条确认：")
    print("   ① 谁提交的  ② 他自己验过没有（没把握就去问本人）  ③ 该不该进这一波")
    print("   包已出、entrance 还没配，这是最后一个能拦住误提交的位置。")
    print("⚠️ 脚本只管分类，**措辞规则自己过**：优化写改后表现、bug 写改前表现、")
    print("   只写玩家看得见的（不写服务端后果、分层词、根因、类名字段名）。见 prefill-sop.md")


if __name__ == "__main__":
    main()
