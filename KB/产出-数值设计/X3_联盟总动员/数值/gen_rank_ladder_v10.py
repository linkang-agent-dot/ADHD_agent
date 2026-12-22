# -*- coding: utf-8 -*-
"""公会远航赛 个人榜名次奖拉开梯度（2026-10-20 用户：「名次奖有几段没拉开」）。
原宝箱 3/2/2/1/1：青铜/黄金/传说的 2~3 名 vs 4~10 名只差一个 14 天称号；青铜/白银/黄金/传说的 11~20 名和 21~50 名完全一样。
改：每个段位的本段位宝箱按名次段 5/4/3/2/1（1 / 2~3 / 4~10 / 11~20 / 21~50），信物和「远航之星」称号不动 ⇒ 每段都比下一段多 1 个宝箱。
代价：每组前 50 名宝箱 61 → 84 个（单个 $0.8~2.1，每组多约 $20~50）。
用法：python gen_rank_ladder_v10.py <x3仓 gdconfig/tsv 目录>   （写绝对值，幂等）。gen_chest_rewards_v03.py 的 NCHEST 已同步改成 5/4/3/2/1。
"""
import io
import os
import sys

NCHEST = [5, 4, 3, 2, 1]
CHESTS = {'1291', '1292', '1293', '1294', '1295'}


def main(tsv):
    p = os.path.join(tsv, 'Reward__Reward.tsv')
    data = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    out, n = [], 0
    for l in data.split(nl):
        f = l.split('\t')
        if len(f) > 5 and f[1].isdigit() and 936101 <= int(f[1]) <= 936125 and f[3] in CHESTS:
            f[5] = str(NCHEST[(int(f[1]) - 936101) % 5])
            l = '\t'.join(f)
            n += 1
        out.append(l)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    print(f'名次奖宝箱改 {n} 行')


if __name__ == '__main__':
    main(sys.argv[1])
