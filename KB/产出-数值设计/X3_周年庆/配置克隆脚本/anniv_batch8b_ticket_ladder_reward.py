# -*- coding: utf-8 -*-
"""批次8b：补 门票阶梯 3 档的 Reward 组 81323/81324/81325（batch8 漏了这层）

batch8 建了 Pack 81323-81325 但它们的 content 指向同名 Reward 组，组不存在 → 导表
`Exception: data_name: Reward, depend_keys: {81323,81324,81325} not existed`。

克隆源 81320/81321/81322，改两处：
  1. `1207 马戏团寻宝券` → **`1228 周年寻宝券`**
  2. **丢掉马戏专属外显行**：`80116 欢庆之环头像框`（档2）、`15476 喝彩表情`（档3）
     —— 未建的周年头像框/表情不拿马戏的顶位（D8-c）。
     ⚠️ 这两个位子就是用户说的「后面头像框、表情会塞进来」的地方，建好后往
     81324 / 81325 组里追加行即可。
"""
import io, os, sys
sys.stdout.reconfigure(encoding="utf-8")
P = os.path.join(os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824"),
                 "tsv", "Reward__Reward.tsv")
lines = io.open(P, encoding="utf-8", newline="").read().split("\n")
tail = [""] if lines and lines[-1] == "" else []
if tail: lines = lines[:-1]

DROP = {"80116", "15476"}          # 马戏专属头像框 / 表情
MAP = [("81323", "81320"), ("81324", "81321"), ("81325", "81322")]
exist = {ln.split("\t")[1] for ln in lines if len(ln.split("\t")) > 1}
for n, _ in MAP:
    assert n not in exist, "Reward 组已存在 " + n

new, dropped = [], []
for newg, oldg in MAP:
    src = [ln.split("\t") for ln in lines if len(ln.split("\t")) > 5 and ln.split("\t")[1] == oldg]
    assert src, "源组缺失 " + oldg
    seq = 1
    for r0 in src:
        if r0[3] in DROP:
            dropped.append("%s 组丢弃 %s(%s)" % (newg, r0[3], r0[4]))
            continue
        r = list(r0)
        rid = "%s%02d" % (newg, seq); seq += 1
        r[0] = rid
        r[1] = newg
        if r[3] == "1207":
            r[3], r[4] = "1228", "周年寻宝券"
        if len(r) > 14:
            r[14] = rid                    # DisplayOrder 组内唯一
        new.append("\t".join(r))
lines.extend(new)
io.open(P, "w", encoding="utf-8", newline="").write("\n".join(lines + tail))
print("Reward OK: 组 81323/81324/81325 共 %d 行（1207→1228；行 id 组内连续）" % len(new))
for d in dropped: print("  -", d)
print("\n⚠️ 周年头像框/表情建好后，往 81324 / 81325 组追加行（那是马戏放头像框和表情的位子）")
