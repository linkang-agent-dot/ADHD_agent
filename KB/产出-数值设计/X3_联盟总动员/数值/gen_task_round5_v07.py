# -*- coding: utf-8 -*-
"""公会远航赛 任务池第五轮（2026-10-20 用户：数量按自然完成率、积分也按完成率、品质跟积分档；之后再按行为趋势加 BUFF/DEBUFF 倍率）。
用法：python gen_task_round5_v07.py <x3仓 gdconfig/tsv 目录>   （写绝对值，幂等）
输入：task_completion_20261020.json（数仓 10-06~10-18，Lv15+ 活跃，按限时长度切块的自然完成率；子任务产出，SQL 在会话 scratchpad tc\）

规则：
- 数量 = 建议数量（使完成率落在目标：8h≈25~30% / 24h≈15% / 48h≈10%）
- 积分 = 90 + 207 × (ln0.275 − ln 完成率)，取整 10、夹在 [40, 450]，同任务三档递增；再乘 MULT 行为倍率（默认 1.0，用户后定）
- 品质 = 积分档：<150 → 1（稀有）/ 150~249 → 2（史诗）/ ≥250 → 3（传说）（客户端只按 1/2/3 换底板色）
- 参与率封顶（json note「不可达」）的行：积分按该时限的目标完成率给，不因没人玩而给高分
- 8h 档数量填 1 仍 <10% 完成率的删掉（船装升级、藏品赠送、驯养经验、神秘金属）
- 9313/9314（史诗/传说池）= 对应 9311/9312 行（ID 后三位相同），数量 ×1.3，积分/品质照搬
"""
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MULT = {}  # {TaskType 或 'TaskType:Parameter1': 倍率} —— 用户按行为趋势定 BUFF/DEBUFF，默认 1.0
DROP_MIN_8H = 0.10
TARGET_CR = {480: 0.275, 1440: 0.15, 2880: 0.10}


def curve(cr):
    cr = max(cr, 0.005)
    return min(450, max(40, int(round((90 + 207 * (math.log(0.275) - math.log(cr))) / 10.0)) * 10))


def band(pts):
    return '1' if pts < 150 else ('2' if pts < 250 else '3')


def nice(x):
    if x < 10:
        return max(1, int(math.floor(x + 0.5)))
    p = 10 ** (int(math.floor(math.log10(x))) - 1)
    return int(math.floor(x / p + 0.5) * p)


def main(tsv):
    comp = {it['ID']: it for it in json.load(io.open(os.path.join(HERE, 'task_completion_20261020.json'), encoding='utf-8'))['items']}
    p = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaTask.tsv')
    data = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    lines = data.split(nl)
    h = next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')
    ix = {k: h.index(k) for k in ('Pool', 'TaskType', 'Parameter1', 'Count', 'Score', 'Quality', 'LimitMinutes')}
    plan, drop = {}, set()
    for rid, it in comp.items():
        cnt, cr = int(it['rec_count']), float(it['rec_completion'])
        if int(it['LimitMinutes']) == 480 and cr < DROP_MIN_8H:
            drop.add(rid)
            continue
        # 「不可达」= 参与率本身就到不了目标（数量填 1 也够不着）：低完成率是没人玩，不是难，积分按该时限的标准完成率给（8h 90 / 24h 220 / 48h 300），要推再 BUFF
        if it.get('note', '').startswith('不可达'):
            cr = TARGET_CR[int(it['LimitMinutes'])]
        plan[rid] = [cnt, curve(cr)]
    # 同任务三档积分递增（按限时排序）
    rows = {l.split('\t', 1)[0]: l.split('\t') for l in lines if l.split('\t', 1)[0].isdigit()}
    fam = {}
    for rid in plan:
        f = rows[rid]
        fam.setdefault((f[ix['Pool']], f[ix['TaskType']], f[ix['Parameter1']]), []).append(rid)
    for ids in fam.values():
        ids.sort(key=lambda r: int(rows[r][ix['LimitMinutes']]))
        prev_p, prev_c = 0, 0
        for r in ids:
            plan[r][1] = max(plan[r][1], prev_p + 10)
            plan[r][0] = max(plan[r][0], prev_c + 1)
            prev_c, prev_p = plan[r]  # plan = [数量, 积分]
    # 倍率
    for rid in plan:
        f = rows[rid]
        m = MULT.get(f"{f[ix['TaskType']]}:{f[ix['Parameter1']]}", MULT.get(f[ix['TaskType']], 1.0))
        plan[rid][1] = min(450, max(40, int(round(plan[rid][1] * m / 10.0)) * 10))
    # 史诗/传说池镜像
    mirror = {}
    for rid, (c, s) in plan.items():
        mirror[('9313' if rid.startswith('9311') else '9314') + rid[4:]] = [nice(c * 1.3), s]
    drop |= {('9313' if r.startswith('9311') else '9314') + r[4:] for r in drop}
    plan.update(mirror)
    out, n_set, n_drop = [], 0, 0
    for l in lines:
        f = l.split('\t')
        rid = f[0]
        if rid in drop:
            n_drop += 1
            continue
        if rid in plan:
            c, s = plan[rid]
            f[ix['Count']], f[ix['Score']], f[ix['Quality']] = str(c), str(s), band(s)
            f[-1] = re.sub(r'\d[\d,]*', f'{c:,}', f[-1], count=1) if f[-1] else f[-1]
            l = '\t'.join(f)
            n_set += 1
        out.append(l)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    print(f'改 {n_set} 行（含史诗/传说池镜像），删 {n_drop} 行（8h 档完成率 <10%）')


if __name__ == '__main__':
    main(sys.argv[1])
