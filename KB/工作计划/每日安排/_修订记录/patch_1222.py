# -*- coding: utf-8 -*-
"""把 206 ① 改写成 12-22 实查后的状态，再按 head + carry + tail 拼成当天安排。"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
D = "C:/ADHD_agent/KB/工作计划/每日安排/"
R = D + "_修订记录/"
rd = lambda p: open(p, encoding="utf-8").read()

carry = rd(R + "carry_1222.txt")
new = ("① 🔄 **X3NEW-4251 远航赛结算后全服进界面点不动**：✅ 修复 !7854 已在 master / dev / dev_festival；"
       "✅ 安卓 DLC 5161（12-21 12:37 从 master 出，CDN 校验通过）含修复；iOS DLC 4145 的构建提交也含修复，"
       "但线上生效没有没核到。剩：确认 iOS、客服统一口径、真机点一遍返回键 / 帮助键 / 活动中心切页签；"
       "展示期哪天自然结束没核到。② ")
carry, n = re.subn(r"(?m)^(206\. .*?)① .*?② ", lambda m: m.group(1) + new, carry, count=1)
assert n == 1, "206 ① 没匹配到"
text = rd(R + "head_1222.txt").rstrip("\n") + "\n\n" + carry.rstrip("\n") + "\n\n" + rd(R + "tail_1222.txt")
for name in ("2026-12-22.txt", "_latest.txt"):
    open(D + name, "w", encoding="utf-8", newline="\n").write(text)

old = rd(D + "2026-12-21.txt")
ids = lambda t: re.findall(r"(?m)^(\d+)\. ", t[t.index("⚠️ 挂账接续项"):t.index("② 今天可做清单")])
print("字符", len(text), "昨天条数", len(ids(old)), "今天条数", len(ids(text)),
      "丢失", set(ids(old)) - set(ids(text)), "新增", set(ids(text)) - set(ids(old)))
print(re.search(r"(?m)^206\. .*", text).group(0)[:420])
print([l for l in text.split("\n") if l.startswith(("【", "①", "②", "③", "④", "⑤", "⚠️ 挂账"))])
