# -*- coding: utf-8 -*-
"""凌霜[干杯]表情(Item 15478)投放到「星光集结W2(挂弹珠)」至尊档 Lv1。

背景：5 枚周年表情里 15478 原定走「表情阶梯礼包 AO103105」，该礼包已撤(D?)，
      导致它是唯一没有任何投放渠道的一枚。用户要求「凌霜放在弹珠星光通行证里面」。

落点：ActvBpFund 820002 (=AO 108202 星光集结W2·挂弹珠) → col3 组 8203
      → ActvBpFundReward 行 820301 (Level 1) → col6 Purchase2Reward($19.99档) = Reward 组 82033014
      ⚠ W4(820003) 用的是组 8204，不受影响。

☠ Reward 组内行 id 必须严格连续；82033014 现有唯一行 16104022 的下一个 id 已被
  组 82041001 占用 ⇒ 整组搬到两分支都空闲的连续块 16104311-16104312（组号不变，引用方无感）。
"""
import os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = sys.argv[1]
NEW = ["16104311", "16104312"]


def rw(path, fn):
    data = open(path, "rb").read()
    out, i = [], 0
    while i < len(data):
        j = data.find(b"\n", i)
        if j < 0:
            out.append((data[i:], b"")); break
        eol = b"\r\n" if j > i and data[j - 1:j] == b"\r" else b"\n"
        out.append((data[i:j - len(eol) + 1], eol)); i = j + 1
    out = fn(out)
    with open(path, "wb") as f:
        for b, e in out:
            f.write(b); f.write(e)


# ---- 1) Reward：整组搬家 + 加表情行
def reward(lines):
    res, done = [], 0
    for body, eol in lines:
        c = body.decode("utf-8").split("\t")
        if len(c) > 1 and c[1] == "82033014":
            assert c[0] == "16104022", "组 82033014 出现了预期外的行 %s" % c[0]
            keep = list(c)
            keep[0] = NEW[0]
            keep[14] = NEW[0]
            res.append(("\t".join(keep).encode("utf-8"), eol))
            emo = list(c)
            emo[0] = NEW[1]
            emo[2] = "1"          # type=道具
            emo[3] = "15478"      # 干杯（表情）
            emo[4] = "干杯（表情）"
            emo[5] = "1"          # 数量
            emo[11] = "周年庆 凌霜[干杯]表情：星光集结W2(挂弹珠)至尊档 Lv1 投放"
            emo[14] = NEW[1]
            res.append(("\t".join(emo).encode("utf-8"), eol))
            done += 1
            continue
        res.append((body, eol))
    assert done == 1, "命中 %d 组" % done
    return res


# ---- 2) Emoticons 261 备注改成真实投放点
def emoticons(lines):
    res, done = [], 0
    for body, eol in lines:
        c = body.decode("utf-8").split("\t")
        if c and c[0] == "261":
            assert "表情阶梯礼包" in c[6], "261 备注已变过: %r" % c[6]
            c[6] = "周年庆-星光集结W2(挂弹珠)至尊档Lv1投放(Item15478解锁)"
            body = "\t".join(c).encode("utf-8"); done += 1
        res.append((body, eol))
    assert done == 1
    return res


# ---- 3) Item 15478 内部备注同步（col2 非 i18n 字段，已核）
def item(lines):
    res, done = [], 0
    for body, eol in lines:
        c = body.decode("utf-8").split("\t")
        if c and c[0] == "15478":
            assert c[2] == "聊天表情-周年庆表情阶梯礼包", "col2 已变过: %r" % c[2]
            c[2] = "聊天表情-周年星光集结W2"
            body = "\t".join(c).encode("utf-8"); done += 1
        res.append((body, eol))
    assert done == 1
    return res


rw(os.path.join(ROOT, "tsv/Reward__Reward.tsv"), reward)
print("  ✔ Reward 组 82033014 搬到 %s-%s，并加入 Item 15478 干杯（表情）×1" % (NEW[0], NEW[1]))
rw(os.path.join(ROOT, "tsv/Emoticons__Emoticons.tsv"), emoticons)
print("  ✔ Emoticons 261 备注更新")
rw(os.path.join(ROOT, "tsv/Item__Item.tsv"), item)
print("  ✔ Item 15478 内部备注更新")
