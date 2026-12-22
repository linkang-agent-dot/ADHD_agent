# 收口 12-01：两套奖励（维持原值 base / ×0.5 调整表 half）× 曲线 + 体验路径，全部用真引擎 runner 真跑
# 中间产物放 E:/X3Worktrees/mm-sim-20261201/（源码 git archive 只取 3 个目录，非全量检出）
import json, subprocess, sys, time
W = 'E:/X3Worktrees/mm-sim-20261201/'
DLL = W + 'build/binsim/MonsterMonopoly.Sim.dll'
PATHS = json.load(open('paths.json', encoding='utf-8'))


def make_half():
    """×0.5 调整表（README §4⑧ 原文）按行真改，不是整体乘系数"""
    d = json.load(open(W + 'x3_B.json', encoding='utf-8'))
    pool = [('165905', 1, 2552), ('55100', 1, 2296), ('11002', 1, 1531), ('11003', 1, 1199),
            ('19003', 1, 434), ('11004', 1, 321), ('55101', 1, 306), ('1002', 1272, 150), ('1202', 5, 1211)]
    assert sum(w for _, _, w in pool) == 10000
    roll = {}
    for i, q, w in pool: roll[i] = roll.get(i, 0) + q * w / 10000
    for k, v in d['Rewards'].items():
        t = k.split('/')
        if t[0] == 'R': d['Rewards'][k] = dict(roll)
        elif t[0] == 'S':
            nv = dict(v); nv['1202'] = v['1202'] / 2; d['Rewards'][k] = nv      # 10..80 → 5..40（全是整数）
        elif t[0] == 'K': d['Rewards'][k] = {'52003': 0.117}
        elif t[0] == 'D': d['Rewards'][k] = {'1202': v['1202'] / 2}
    d['Assumptions'] = list(d['Assumptions']) + ['x0.5 table (README 模拟 §4⑧) applied row by row 2026-12-01.']
    json.dump(d, open(W + 'x3_half.json', 'w', encoding='utf-8'), ensure_ascii=False)


make_half()
jobs = {}
for fx in ['B', 'half']:
    jobs[f'{fx}_curve'] = dict(Fixture=W + f'x3_{fx}.json', Runs=1000, MaxExternal=1500, Checkpoints=list(range(10, 1501, 10)), Tolerance=0.01)
    for p in PATHS:
        jobs[f"{fx}_path_{p['key']}"] = dict(Fixture=W + f'x3_{fx}.json', Runs=1000, MaxExternal=p['dice'], Checkpoints=[p['dice']], Tolerance=0.01,
                                             SpecInitial=p['spec'], SpecPolicy=p['policy'], GreedyMinDamage=14)
only = sys.argv[1:]
for name, s in jobs.items():
    if only and name not in only: continue
    s.setdefault('Seed', 20261201)
    sp = W + f'runs/final_{name}.spec.json'; out = W + f'runs/final_{name}.json'
    json.dump(s, open(sp, 'w', encoding='utf-8'))
    t0 = time.time(); r = subprocess.run(['dotnet', DLL, sp, out], capture_output=True, text=True)
    print(name, r.returncode, r.stdout.strip(), r.stderr[-300:], f'{time.time() - t0:.1f}s', flush=True)
    if r.returncode: sys.exit(1)
