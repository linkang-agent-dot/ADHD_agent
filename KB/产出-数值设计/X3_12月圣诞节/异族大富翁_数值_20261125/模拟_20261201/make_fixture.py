# 由开发 prepare_comparison.py 生成的冻结 P2 夹具 fixture16.json → 按数值稿 v0.1 方案 B「发布表」换成 X3 奖励
# 投骰池/阶段代币(P2勋章1:1)/第4段指定骰5.98%/击杀信物23.41%/复活代币10/20/40；返骰仍按 P2 KillDice 真实抽样
import json, sys
W = 'E:/X3Worktrees/mm-sim-20261201/'
PLANS = r'C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/异族大富翁_数值_20261125/_计算/plans.json'
p = json.load(open(PLANS, encoding='utf-8'))['w100']
d = json.load(open(W + 'fixtures/fixture16.json', encoding='utf-8'))
d0 = json.load(open(W + 'fixtures/fixture16.json', encoding='utf-8'))
roll = {}
for i, q, w in p['pool']:
    roll[i] = roll.get(i, 0) + q * w / 10000
R = {}
for k in d['Rewards']:
    t = k.split('/')
    if t[0] == 'R':
        R[k] = dict(roll)
    elif t[0] == 'S':
        R[k] = {'1202': d0['Rewards'][k].get('11112769', 0)}          # 发布表：P2 勋章表 1:1
        if t[2] == '4':
            R[k]['9100002'] = p['dice_p'] / 10000                      # 5.98% 异族指定骰
    elif t[0] == 'K':
        R[k] = {'52003': p['kill52_p'] / 10000}                       # 23.41% 万能传奇信物；返骰走 KillDice
    elif t[0] == 'D':
        R[k] = {'1202': {'D/21242184': 10, 'D/21242185': 20, 'D/21242186': 40}[k]}
d['Rewards'] = R
d['Assumptions'] = list(d['Assumptions']) + ['X3 published plan B rewards (v0.1 §3) substituted 2026-12-01 for simulation; not production config.']
json.dump(d, open(W + 'x3_B.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', W + 'x3_B.json', 'roll EV items', {k: round(v, 4) for k, v in roll.items()})
