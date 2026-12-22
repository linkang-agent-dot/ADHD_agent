# -*- coding: utf-8 -*-
"""公会远航赛 任务三档曲线向 P2 帮派运动会靠（2026-10-19 用户「先调一轮」）。
用法：python gen_task_rebalance_v04.py <x3仓 gdconfig/tsv 目录> [基线ref=origin/dev_festival]
以基线 ref 的 ActvGuildRegattaTask 为源重算后写回（幂等：每次都从基线算，不叠乘）。

依据（任务池总览网页「P2 对照」节；P2 = GSheet 1vt4Dhf…「奖励数值设计42调整」row261+，快照 p2_gangsport_task_pricing_r42_snapshot_20261019.json）：
  P2 中位：普通 90 分/$10 · 稀有 220 分/$33 · 史诗 300 分/$50（1 分=$0.10）
  现行：   普通 60 分/$6.6 · 稀有 200 分/$31 · 史诗 450 分/$82 → 史诗太重、三档拉得比 P2 开
规则：普通 积分 60→90、数量 ×1.5；稀有 积分 200→210、数量不动；史诗 积分 450→300、数量 ×0.6
  不动：付费任务（TaskType 901，按价位固定给分）、破冰池（新手引导）
  数量取 2 位有效数字（<10 四舍五入、最少 1），并保证同一任务 普通<稀有<史诗
  个人池每抽期望积分 149→148，升段线/通行证/公会档门槛不用改
"""
import io
import math
import os
import re
import subprocess
import sys

SCALE = {'1': (90, 1.5), '2': (210, 1.0), '3': (300, 0.6)}
SKIP_TYPES = {'901'}


def nice(x):
    if x < 10:
        return max(1, int(math.floor(x + 0.5)))
    p = 10 ** (int(math.floor(math.log10(x))) - 1)
    return int(math.floor(x / p + 0.5) * p)


def fmt(n):
    return f'{n:,}'


def main(tsv, ref='origin/dev_festival'):
    rel = 'gdconfig/tsv/ActvGuildRegatta__ActvGuildRegattaTask.tsv'
    repo = os.path.abspath(os.path.join(tsv, '..', '..'))
    base = subprocess.run(['git', '-C', repo, 'show', f'{ref}:{rel}'], capture_output=True).stdout.decode('utf-8')
    nl = '\r\n' if '\r\n' in base else '\n'
    lines = base.split(nl)
    h = next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')
    ix = {k: h.index(k) for k in ('Pool', 'TaskType', 'Parameter1', 'Parameter2', 'Count', 'Score', 'Quality')}
    ice = None
    main_rows = subprocess.run(['git', '-C', repo, 'show', f'{ref}:gdconfig/tsv/ActvGuildRegatta__ActvGuildRegatta.tsv'],
                               capture_output=True).stdout.decode('utf-8').splitlines()
    mh = next(l for l in main_rows if l.split('\t', 1)[0] == 'ID').split('\t')
    for l in main_rows:
        f = l.split('\t')
        if f[0].isdigit():
            ice = f[mh.index('IceBreakPool')]
    rows, fam = {}, {}
    for i, l in enumerate(lines):
        f = l.split('\t')
        if not (f[0].isdigit() and len(f) > ix['Quality']):
            continue
        if f[ix['Pool']] == ice or f[ix['TaskType']] in SKIP_TYPES:
            continue
        q = f[ix['Quality']]
        if q not in SCALE:
            continue
        pts, k = SCALE[q]
        old = int(f[ix['Count']])
        new = old if k == 1.0 else nice(old * k)  # 稀有不动，不取整
        f[ix['Score']] = str(pts)
        f[ix['Count']] = str(new)
        rows[i] = (f, old, new)
        fam.setdefault((f[ix['Pool']], f[ix['TaskType']], f[ix['Parameter1']], f[ix['Parameter2']]), []).append(i)
    # 同一任务保证 普通<稀有<史诗
    fixed = 0
    for key, idxs in fam.items():
        idxs = sorted(idxs, key=lambda i: rows[i][0][ix['Quality']])
        prev = 0
        for i in idxs:
            f = rows[i][0]
            c = int(f[ix['Count']])
            if c <= prev:
                c = prev + 1
                f[ix['Count']] = str(c)
                fixed += 1
            prev = c
    # 备注列：把旧数量替换成新数量（备注是策划看的，玩家文字按 Count 走）
    for i, (f, old, new) in rows.items():
        nc = int(f[ix['Count']])
        # 备注首个数字=任务数量（史诗/传说池旧备注抄的是青铜池的数，一并订正）
        f[-1] = re.sub(r'\d[\d,]*', fmt(nc), f[-1], count=1) if f[-1] else f[-1]
        lines[i] = '\t'.join(f)
    lines = adjust_pool(lines, ix, h)
    out = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaTask.tsv')
    io.open(out, 'w', encoding='utf-8', newline='').write(nl.join(lines))
    print(f'改 {len(rows)} 行（跳过付费/破冰），三档递增修正 {fixed} 处')


# ── 第二步：任务内容调整（10-19 数据子任务结论，数仓 10-06~10-18 + 配置核查）──
# 删：地牢 5001 抚慰 / 5002 赠礼 / 5003 探索热区 —— 服务端没有任何加进度代码（只有 BI 事件），抽到必然做不完
#     440×220001 海鳐碎片 —— 限定单只海妖、碎片是付费主卖点，且单次升级至少扣 10，「8 个」点一次就完成
# 改：驯养经验降量（现行完成率 5%/4%）→ 10万/25万/50万
# 增：木板、冒险阅历补史诗档；神秘金属（低权重，满星前不封顶）；低温蜡烛 4800001（顶海妖位，63% 有消耗）
# 10-19 第二轮（用户过表）：觉醒 297 整类删；好感度 292 不出最高档（史诗）
DROP_Q = lambda tt, p1, q: tt == '297' or (tt == '292' and q == '3')  # noqa: E731
DROP = lambda tt, p1: tt in ('5001', '5002', '5003') or (tt == '440' and p1 == '220001')  # noqa: E731
OVERRIDE = {'1142': {'1': 100000, '2': 250000, '3': 500000}}  # 9311 口径；9313 ×1.3
ADD = [  # (道具, 名, 量词, {品质: 数量}, {品质: 权重})
    ('55100', '高级木板', '块', {'3': 80}, {'3': 26}),
    ('1008', '冒险阅历', '点', {'3': 830000}, {'3': 26}),
    ('55101', '神秘金属', '个', {'1': 8, '2': 20, '3': 40}, {'1': 46, '2': 11, '3': 13}),
    ('4800001', '低温蜡烛', '个', {'1': 6000, '2': 30000, '3': 100000}, {'1': 92, '2': 22, '3': 26}),
]
LIMIT = {'1': '480', '2': '1440', '3': '2880'}
POOL_MUL = {'9311': 1.0, '9313': 1.3}


def adjust_pool(lines, ix, h):
    out, tpl, maxid = [], {}, {}
    for l in lines:
        f = l.split('\t')
        if f[0].isdigit() and len(f) > ix['Quality']:
            pool, tt, p1, q = f[ix['Pool']], f[ix['TaskType']], f[ix['Parameter1']], f[ix['Quality']]
            if pool in POOL_MUL:
                maxid[pool] = max(maxid.get(pool, 0), int(f[0]))
                if DROP(tt, p1) or DROP_Q(tt, p1, q):
                    continue
                if tt == '440' and p1 in OVERRIDE and q in OVERRIDE[p1]:
                    n = nice(OVERRIDE[p1][q] * POOL_MUL[pool])
                    f[ix['Count']] = str(n)
                    f[-1] = re.sub(r'\d[\d,]*', fmt(n), f[-1], count=1)
                    l = '\t'.join(f)
                if tt == '440' and p1 == '1002' and q == '1':
                    tpl[pool] = f
        out.append(l)
    new = []
    for pool, mul in POOL_MUL.items():
        rid = maxid[pool]
        for item, name, unit, counts, weights in ADD:
            for q, c in counts.items():
                rid += 1
                f = list(tpl[pool])
                n = nice(c * mul)
                f[0], f[ix['Parameter1']], f[ix['Count']], f[ix['Quality']] = str(rid), item, str(n), q
                f[ix['Score']], f[h.index('LimitMinutes')], f[h.index('Weight')] = str(SCALE[q][0]), LIMIT[q], str(weights[q])
                f[-1] = f'累计使用 {fmt(n)} {unit}{name}'
                new.append('\t'.join(f))
    last = max(i for i, l in enumerate(out) if l.split('\t', 1)[0].isdigit() and l.split('\t', 1)[0][:4] in POOL_MUL)
    out[last + 1:last + 1] = new
    print(f'删 地牢/海鳐碎片任务；驯养经验降量；新增 {len(new)} 行')
    return out


if __name__ == '__main__':
    main(sys.argv[1], *(sys.argv[2:3]))
