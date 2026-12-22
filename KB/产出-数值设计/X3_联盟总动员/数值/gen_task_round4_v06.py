# -*- coding: utf-8 -*-
"""公会远航赛 任务池第四轮（2026-10-20 用户「先按你的建议修」）：时限内做不完的任务按游戏上限处理 + 计数类型修正。
用法：python gen_task_round4_v06.py <x3仓 gdconfig/tsv 目录>   （删行/写绝对值，幂等）

上限依据（服务端代码 + ActvTransport 配置，10-20 核）：
- 竞技场挑战 700：每天最多 15 次（免费 5 + 加买 10），任务要 18 次/8h、35 次/24h ⇒ 整类删
- 宝山龟 960：只周一/三/五开、每次 30 分钟，24h 限时一半以上接到就做不完 ⇒ 删
- 护送 1100：同时 2 艘、每趟 22h、每天 2 次（ActivityTransportCondition 每日清零 escortNum）⇒ 48h 最多 4 次；删低档（24h），高档改 4 次
- 劫掠 1102：每天 2 次（每日清零 plunderNum），联盟任务也是一人接一人做 ⇒ 删低档，高档改 4 次
- 开拓航道 731（RouteFixedWinNum：按航道 ID 记当前关卡，Parameter1 空 ⇒ 可能永不涨/一接就完成）→ 改 730（RouteWinNum：累计通关数，无参数）
积分/品质不动（品质按积分档：<150 稀有 / 150~250 史诗 / ≥250 传说，客户端只按品质换底板色）。
"""
import io
import os
import sys

DROP_TYPES = {'700', '960'}
CAP = {'1100': 4, '1102': 4}  # 删低档，高档改 4 次


def main(tsv):
    p = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaTask.tsv')
    data = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    lines = data.split(nl)
    h = next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')
    ix = {k: h.index(k) for k in ('Pool', 'TaskType', 'Parameter1', 'Count', 'Quality')}
    # 每池每个封顶类型的最高档
    top = {}
    for l in lines:
        f = l.split('\t')
        if f[0].isdigit() and len(f) > ix['Quality'] and f[ix['TaskType']] in CAP:
            k = (f[ix['Pool']], f[ix['TaskType']])
            top[k] = max(top.get(k, 0), int(f[ix['Quality']]))
    out, n_drop, n_cap, n_fix = [], 0, 0, 0
    for l in lines:
        f = l.split('\t')
        if f[0].isdigit() and len(f) > ix['Quality']:
            tt = f[ix['TaskType']]
            if tt in DROP_TYPES:
                n_drop += 1
                continue
            if tt in CAP:
                if int(f[ix['Quality']]) < top[(f[ix['Pool']], tt)]:
                    n_drop += 1
                    continue
                n = CAP[tt]
                f[ix['Count']] = str(n)
                f[-1] = ('成功护送 ' if tt == '1100' else '成功劫掠 ') + f'{n} 次珍宝舰队'
                n_cap += 1
            if tt == '731':
                f[ix['TaskType']], f[ix['Parameter1']] = '730', ''
                n_fix += 1
            l = '\t'.join(f)
        out.append(l)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    print(f'删 {n_drop} 行；护送/劫掠高档改 4 次 {n_cap} 行；731→730 {n_fix} 行')


if __name__ == '__main__':
    main(sys.argv[1])
