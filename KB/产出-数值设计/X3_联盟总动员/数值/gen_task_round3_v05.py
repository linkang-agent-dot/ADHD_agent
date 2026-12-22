# -*- coding: utf-8 -*-
"""公会远航赛 任务池第三轮（2026-10-19 用户选方案 A：「N 级」参数按池固定，三档只拉数量）。
用法：python gen_task_round3_v05.py <x3仓 gdconfig/tsv 目录>   （写绝对值，幂等）

1) 集结击败海兽 TaskType 450（联盟池）：等级按池固定，数量按自然完成率定
   数仓 10-06~10-18（JoinRallyBattle，Lv15+ 活跃）：玩家多开自动集结、基本都打 6 级 ⇒ 3/4 级门槛完成率几乎一样；
   现行 2/3/4 只完成率 58%/65%/65%（8h/24h/48h）。目标 普通~25%@8h / 稀有~15%@24h / 史诗~10%@48h：
   8h P75 = 16 只，24h P85~P90 ≈ 60~72，48h P90 = 132 ⇒ 16 / 60 / 130；史诗/传说池 ×1.3 = 20 / 80 / 170
   9312（青铜~黄金）3 级及以上；9314（史诗/传说）4 级及以上
2) 买礼包 TaskType 901：每池只认一个价位，三档 = 买 1/2/3 个
   9311/9312（青铜~黄金）$4.99 及以上（PackPrice 档 105）；9313/9314（史诗/传说）$9.99 及以上（档 107）。☠ 档 ID ≠ 价格：111=$19.99、112=$29.99（第一版写错，!4014 后修）；计数按 ID 顺序遇更贵即停，116($49.99) 排在 115($99.99) 后，单笔 $49.99 记不进 116
   积分对齐原来同等花费给的分（原 $4.99→150 / $9.99→200 / $19.99→250 / $49.99→300）
   权重：三档合计 = 原 5 条合计（1350），按原 普通/稀有/史诗 占比（727/436/187）分
"""
import io
import os
import sys

RALLY = {'9312': ('3', {'1': 16, '2': 60, '3': 130}), '9314': ('4', {'1': 20, '2': 80, '3': 170})}
PACK = {'9311': ('105', '$4.99', {'1': 150, '2': 200, '3': 250}), '9312': ('105', '$4.99', {'1': 150, '2': 200, '3': 250}),
        '9313': ('107', '$9.99', {'1': 200, '2': 250, '3': 300}), '9314': ('107', '$9.99', {'1': 200, '2': 250, '3': 300})}
PACK_W = {'1': 727, '2': 436, '3': 187}
PACK_CNT = {'1': 1, '2': 2, '3': 3}
LIMIT = {'1': '480', '2': '1440', '3': '2880'}


def main(tsv):
    p = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaTask.tsv')
    data = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    lines = data.split(nl)
    h = next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')
    ix = {k: h.index(k) for k in ('Pool', 'TaskType', 'Parameter1', 'Count', 'Score', 'Quality', 'Weight', 'LimitMinutes')}
    out, pack_tpl, pack_slot = [], {}, {}
    for l in lines:
        f = l.split('\t')
        if f[0].isdigit() and len(f) > ix['Quality']:
            pool, tt, q = f[ix['Pool']], f[ix['TaskType']], f[ix['Quality']]
            if tt == '450' and pool in RALLY:
                lv, cnt = RALLY[pool]
                f[ix['Parameter1']], f[ix['Count']] = lv, str(cnt[q])
                f[-1] = f'累计击败 {cnt[q]} 只 {lv} 级及以上海兽（集结）'
                l = '\t'.join(f)
            elif tt == '901' and pool in PACK:
                pack_tpl.setdefault(pool, f)
                pack_slot.setdefault(pool, len(out))  # 新三行放回原位置
                continue  # 原 5 条全删，下面按池重写 3 条
        out.append(l)
    for pool in sorted(pack_slot, key=lambda k: -pack_slot[k]):
        tid, price, pts = PACK[pool]
        base = int(pack_tpl[pool][0])
        rows = []
        for i, q in enumerate(('1', '2', '3')):
            f = list(pack_tpl[pool])
            f[0] = str(base + i)
            f[ix['Parameter1']], f[ix['Count']], f[ix['Quality']] = tid, str(PACK_CNT[q]), q
            f[ix['Score']], f[ix['Weight']], f[ix['LimitMinutes']] = str(pts[q]), str(PACK_W[q]), LIMIT[q]
            f[-1] = f'购买 {PACK_CNT[q]} 个 {price} 及以上价位的礼包'
            rows.append('\t'.join(f))
        out[pack_slot[pool]:pack_slot[pool]] = rows
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    print('ok: 集结 450 ×2 池重写；礼包 901 每池 5→3 条')


if __name__ == '__main__':
    main(sys.argv[1])
