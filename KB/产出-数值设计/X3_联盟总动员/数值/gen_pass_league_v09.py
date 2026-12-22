# -*- coding: utf-8 -*-
"""公会远航赛 通行证按段位加档（个人侧门槛 ×0.8 已被用户 10-20 否决：「个人侧门槛不用打8折」，SCALE=1.0 / PMIN 恒等，脚本仍会把旧值写回）（2026-10-20 用户：「通行证可以类似公会累计，加档位」「可以做一下」）。
用法：python gen_pass_league_v09.py <x3仓 gdconfig/tsv 目录>   （写绝对值，幂等）
前提：代码 GuildRegattaUtils.GetPassGroup —— 段位 n 用 主表 PassGroup + (n-1)，没配回落 9351（客户端+服务端，分支 feature/regatta-pass-by-league-20261020）

为什么 ×0.8：任务第五/六轮把数量按目标完成率拉高，自然拿分速度 ≈ 原来 ×0.78~0.81（网页「积分节奏」节）。
公会档变难用户 OK，不动；个人侧有付费通行证，到不了满级 = 付钱领不全，所以门槛一起降：
- 通行证 20 级门槛 ×0.8（100..4400 → 80..3520）
- 公会累计档 个人积分下限 ×0.8（175..1500 → 140..1200）
- 功勋军衔门槛 ×0.8（取整 10）
通行证按段位加档（照公会累计档 12/13/14/15/17 的 +1/+1/+1/+2）：
- 9351 青铜 20 级 / 9352 白银 21 / 9353 黄金 22 / 9354 史诗 23 / 9355 传说 25；前 20 级五组同奖励（同 Reward 组），新档每级 +300 分
- 新档 21~25 奖励照 16~20 级的节奏（每 5 级一个大奖），Reward 组 938LLc（LL=级，c=1 免费/2 远航/3 船长），行号 16109801 起（10-20 dev/df/qa/master 查空）
被否决：前 20 级按段位加量（用户倾向差异只放在多出来的档，和公会档一致）；加 League 新列（要动表结构+产物，改用组号约定，零 schema 变更）
"""
import io
import os
import sys

BASE_SCORE = [100, 250, 400, 550, 700, 850, 1000, 1200, 1400, 1600, 1850, 2100, 2350, 2600, 2900, 3150, 3450, 3700, 4000, 4400]
SCALE = 1.0  # 10-20 用户：个人侧门槛不用打 8 折（原 0.8 作废）
LEVELS = {9351: 20, 9352: 21, 9353: 22, 9354: 23, 9355: 25}
EXTRA_STEP = 300
PMIN_BY_SCORE = {'2500': '0', '6000': '0', '10000': '175', '14000': '175', '19000': '350', '24000': '350', '30000': '525', '36000': '525',
                 '42000': '875', '50000': '875', '60000': '1200', '70000': '1200', '80000': '1200', '92000': '1400', '110000': '1400',
                 '128000': '1500', '150000': '1500'}  # 改前 df 的 Score→PersonalMin（各段位一致）
PMIN = {k: k for k in ('0', '175', '350', '525', '875', '1200', '1400', '1500')}  # 不降（用户 10-20）
MERIT_OLD = {'930101': '350|1050|2050|3000|3950', '930102': '350|1050|2050|3000|3950', '930103': '400|1100|2200|3200|4200',
             '930104': '400|1150|2300|3400|4450', '930105': '450|1250|2450|3600|4750'}
ROW0 = 16109801
# 21~25 级：(免费, 远航, 船长)，每格 [(道具, 名, 数量)]
EXTRA = {
    21: ([(1008, '冒险阅历', 14000)], [(55100, '高级木板', 5)], [(19003, '传奇技能书', 6)]),
    22: ([(1142, '驯养经验', 15000)], [(11004, '1小时通用加速', 2)], [(7001, '英雄美酒', 3)]),
    23: ([(1002, '钻石', 450)], [(1142, '驯养经验', 55000)], [(1142, '驯养经验', 110000)]),
    24: ([(55100, '高级木板', 1)], [(19003, '传奇技能书', 3)], [(55102, '保护液', 3)]),
    25: ([(7001, '英雄美酒', 1), (1008, '冒险阅历', 20000)], [(7001, '英雄美酒', 3), (1002, '钻石', 2000)], [(1002, '钻石', 5000)]),  # 原 信物3+钻2000；10-20 信物封顶每期 9 个，换等值钻石
}
# 船长轨万能传奇信物每期 14 → 9（10-20 用户：对齐现役最多的元旦/深海通行证 9 个）；每少 1 个补 1000 钻（成交价口径 1 信物 = 1000 钻）
# 行号: (数量)。L5 2 不动；L10 3→2；L15 3→2；L20 6→3
# 船长轨保护液减半（10-20 审查：官方面值口径下保护液占船长轨价值一半，船长档 20~26 倍偏上沿）：8→4 瓶（传说段 11→5），
# 每少 1 瓶补 1000 钻（成交价 $9.99→5 瓶=$2/瓶），成交口径回报率不变、官方面值口径下降。
# ☠ Reward 同一 RewardID 的行号必须连续（reward_def.py 校验）⇒ 不能往旧组补行：这 4 级船长奖励改指新组 938LL6（保护液 + 补钻两行，行号连续），
#   旧组 938043/123/193/243 原样保留、不再被引用
PROT_NEW = {4: ('938046', 1, 1000), 12: ('938126', 1, 2000), 19: ('938196', 2, 1000), 24: ('938246', 1, 2000)}  # 级: (新组, 保护液瓶数, 补钻)
PROT_ROW0 = 16109821
TOKEN_FIX = {'16109159': '2', '16109160': '3000', '16109177': '2', '16109178': '3350', '16109195': '3', '16109196': '7000'}


def r10(x):
    return int(round(x / 10.0)) * 10


def rw_open(tsv, name):
    p = os.path.join(tsv, name)
    data = io.open(p, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    return p, nl, data.split(nl)


def main(tsv):
    # 1) 通行证
    p, nl, lines = rw_open(tsv, 'ActvGuildRegatta__ActvGuildRegattaPass.tsv')
    head = [l for l in lines if not l.split('\t', 1)[0].isdigit()]
    tail_blank = head and head[-1] == ''
    head = [l for l in head if l != '']
    scores = [r10(s * SCALE) for s in BASE_SCORE]
    rows = []
    for g, n in LEVELS.items():
        for lv in range(1, n + 1):
            sc = scores[lv - 1] if lv <= 20 else scores[-1] + EXTRA_STEP * (lv - 20)
            cap = PROT_NEW[lv][0] if lv in PROT_NEW else 938000 + lv * 10 + 3
            rows.append('\t'.join(map(str, [g * 100 + lv, g, lv, sc, 938000 + lv * 10 + 1, 938000 + lv * 10 + 2, cap])))
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(head + rows + ([''] if tail_blank else [])))
    # 2) Reward：新档 21~25
    p, nl, lines = rw_open(tsv, 'Reward__Reward.tsv')
    mine = lambda l: l.split('\t', 1)[0].isdigit() and ROW0 <= int(l.split('\t', 1)[0]) < ROW0 + 100  # noqa: E731
    tpl = next(l for l in lines if l.startswith('16109126\t')).split('\t')  # 938011 那行当模板（DropType/权重/尾列）
    keep = [l for l in lines if not mine(l)]
    new, rid = [], ROW0
    for lv, cols in EXTRA.items():
        for c, items in enumerate(cols, 1):
            for iid, name, cnt in items:
                f = list(tpl)
                f[0], f[1], f[3], f[4], f[5] = str(rid), str(938000 + lv * 10 + c), str(iid), name, str(cnt)
                f[11] = f'公会远航赛 通行证 Lv{lv} {["免费", "远航", "船长"][c - 1]}（高段位加档）'  # 列 11 = 备注
                f[-1] = str(rid)  # 末列 = 行号副本（同模板行）
                new.append('\t'.join(f))
                rid += 1
    # 插在 938203（Lv20 船长）最后一行之后
    at = max(i for i, l in enumerate(keep) if l.split('\t')[1:2] == ['938203']) + 1
    keep[at:at] = new
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(keep))
    p, nl, lines = rw_open(tsv, 'Reward__Reward.tsv')
    out = []
    for l in lines:
        f = l.split('	')
        if f[0] in TOKEN_FIX:
            f[5] = TOKEN_FIX[f[0]]
            l = '	'.join(f)
        out.append(l)
    prot_rows = {str(PROT_ROW0 + k) for k in range(2 * len(PROT_NEW))}
    out = [l for l in out if l.split('\t', 1)[0] not in prot_rows]  # 幂等：先删再加
    gem_tpl = next(l for l in out if l.startswith('16109142\t')).split('\t')   # 钻石行模板（938053）
    prot_tpl = next(l for l in out if l.startswith('16109137\t')).split('\t')  # 保护液行模板（938043）
    rid = PROT_ROW0
    for lv, (grp, n_prot, n_gem) in sorted(PROT_NEW.items()):
        at = max(i for i, l in enumerate(out) if l.split('\t')[1:2] == [str(938000 + lv * 10 + 3)]) + 1
        new = []
        for tpl, n in ((prot_tpl, n_prot), (gem_tpl, n_gem)):
            g = list(tpl)
            g[0], g[1], g[5], g[-1] = str(rid), grp, str(n), str(rid)
            g[11] = f'公会远航赛 通行证 Lv{lv} 船长（保护液减半补钻）'
            new.append('\t'.join(g))
            rid += 1
        out[at:at] = new
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    # 3) Node 个人下限
    p, nl, lines = rw_open(tsv, 'ActvGuildRegatta__ActvGuildRegattaNode.tsv')
    out = []
    for l in lines:
        f = l.split('\t')
        if f[0].isdigit() and f[1].startswith('932') and len(f) > 4:
            f[4] = PMIN[PMIN_BY_SCORE[f[3]]]  # 按公会门槛反查原值（幂等；☠ 别按现值反推，1500→1200 会和原 1200 撞）
            l = '\t'.join(f)
        out.append(l)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    # 4) 军衔门槛
    p, nl, lines = rw_open(tsv, 'ActvGuildRegatta__ActvGuildRegattaLeague.tsv')
    h = next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')
    mi = h.index('MeritTitleScores')
    out = []
    for l in lines:
        f = l.split('\t')
        if f[0] in MERIT_OLD:
            f[mi] = '|'.join(str(r10(int(x) * SCALE)) for x in MERIT_OLD[f[0]].split('|'))
            l = '\t'.join(f)
        out.append(l)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(out))
    print(f'通行证 {len(rows)} 行（5 组）；Reward 新增 {len(new)} 行；Node 个人下限 ×0.8；军衔门槛 ×0.8')


if __name__ == '__main__':
    main(sys.argv[1])
