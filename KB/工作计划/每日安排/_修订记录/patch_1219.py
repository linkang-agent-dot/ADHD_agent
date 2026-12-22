# -*- coding: utf-8 -*-
"""12-19 挂账区子项改写：carryover_roll 只能整条替换，这里按「条号 + 子项圈号」改写单个子项。"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
lines = text.split("\n")
CIRC = "①②③④⑤⑥⑦⑧⑨⑩"


def sub_item(no, mark, new):
    for i, ln in enumerate(lines):
        if ln.startswith(f"{no}. "):
            nxt = CIRC[CIRC.index(mark) + 1] if CIRC.index(mark) + 1 < len(CIRC) else None
            pat = re.escape(mark) + r".*?(?=" + nxt + r"|$)" if nxt else re.escape(mark) + r".*$"
            # 只替换该条里第一次出现的「圈号 + 空格」起始子项
            m = re.search(r"(?<=[：。 ])" + pat, ln)
            if not m:
                print(f"!! {no} {mark} 没匹配上")
                return
            lines[i] = ln[: m.start()] + new + ln[m.end():]
            print(f"ok {no} {mark}")
            return
    print(f"!! 没找到第 {no} 条")


sub_item("199", "②", "② ✅ 小红帽典藏阶梯第 2、3 档换装 master 已补齐（12-18 日报），三档随单 15894 一起开；dev 侧补没补没有记录，周一看开出来的三档奖励对不对。")
sub_item("202", "①", "① ✅ **小红帽典藏阶梯 106157 单已提已审**：15894，12-21～27，三档一起开（12-18 21:15 实查已审待开始）⇒ 改成盯落地：周一 12-21 早上看开没开出来。")
sub_item("202", "②", "② ✅ **第二周单 12 张 15887～15898 已提已审**（每张 88 服，12-18 21:15 实查）⇒ 改成盯落地：周一 08:00 后看开没开。没带的：W2 每日礼包（你定不上）、拜访 105610（见 204 ⑩）、限时抢购第 2 轮、航海之路 P3（不做，第三周上异族）。")
sub_item("203", "①", "① ✅ 纪念册白框修复 master !7656 已合（12-18），安卓 DLC 0.10.5132 已发；iOS DLC 发没发没查到（204 ④）；dev 仍没有 !7632；图片压缩后还差在 Unity 切手机平台看一眼画质（柳柳皮肤大图）。")

text = "\n".join(lines)
pairs = [
    ("双倍券 15765 / 15766 是撤回状态，12-24 开之前要重提", "双倍券已改成两轮重提并过审（15895～15898：12-21～24、12-25～30），旧 15765 / 15766 作废"),
    ("第二、三周 iGame 单没提（草稿 iGame主批提单清单_草稿_20261211.md，第二周 12-21 开，最晚 12-18 审完）", "第二周单已提已审（12-18）；第三周异族单没提，最晚 12-25 提完审完（草稿 iGame主批提单清单_草稿_20261211.md）"),
]
for a, b in pairs:
    n = text.count(a)
    print(f"replace x{n}: {a[:20]}")
    text = text.replace(a, b)
open(path, "w", encoding="utf-8").write(text)
