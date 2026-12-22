# 12-01 用户「异族可以砍一点」：轻砍 ×0.8 / ×0.7，照 run_final.make_half 按调整表逐行真改 → 真引擎重跑（曲线 + 6 条路径，1,000 人/路径）
# 跟随规则与 ×0.5 一致：存钱罐 / 豪礼链 / 成就 / BP / 累充 / 集市价格 / 击杀返骰 / 入场道具 1281 一律不动；投骰池空出来的权重给代币 1202 ×5
import json, subprocess, sys, time
W = 'E:/X3Worktrees/mm-sim-20261201/'
DLL = W + 'build/binsim/MonsterMonopoly.Sim.dll'
PATHS = json.load(open('paths.json', encoding='utf-8'))

# 投骰池 5100001 原值：(道具, 数量, 权重)
POOL = [('165905', 2, 2552), ('55100', 2, 2296), ('11002', 2, 1531), ('11003', 2, 1199),
        ('19003', 1, 868), ('11004', 1, 641), ('55101', 1, 612), ('1002', 1272, 301)]
KILL_P = 2341          # 击杀信物 52003 万分比


def rnd(x): return int(x + 0.5)   # 四舍五入（0.5 进位）


def table(f):
    """×f 调整表（逐行取整后的配置值）。数量 2 的 4 项 ×0.8/×0.7 不是整数 → 数量保持 2、权重 ×f（×0.5 时是数量 2→1、权重不变，价值等价）"""
    pool = [(i, q, rnd(w * f)) for i, q, w in POOL]
    pool.append(('1202', 5, 10000 - sum(w for _, _, w in pool)))
    return dict(pool=pool, kill=rnd(KILL_P * f), stage=lambda v: v * f, revive=lambda v: v * f)


def make(f, tag):
    t = table(f)
    d = json.load(open(W + 'x3_B.json', encoding='utf-8'))
    roll = {}
    for i, q, w in t['pool']: roll[i] = roll.get(i, 0) + q * w / 10000
    for k, v in d['Rewards'].items():
        h = k.split('/')[0]
        if h == 'R': d['Rewards'][k] = dict(roll)
        elif h == 'S':
            nv = dict(v); nv['1202'] = t['stage'](v['1202']); assert abs(nv['1202'] - round(nv['1202'])) < 1e-9, (k, nv); nv['1202'] = round(nv['1202']); d['Rewards'][k] = nv
        elif h == 'K': d['Rewards'][k] = {'52003': t['kill'] / 10000}
        elif h == 'D':
            nv = t['revive'](v['1202']); assert abs(nv - round(nv)) < 1e-9; d['Rewards'][k] = {'1202': round(nv)}
    d['Assumptions'] = list(d['Assumptions']) + [f'x{f} light-cut table applied row by row 2026-12-01 (run_light.py).']
    json.dump(d, open(W + f'x3_{tag}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    return t


if __name__ == '__main__':
    jobs = {}
    for f, tag in [(0.8, 'x08'), (0.7, 'x07')]:
        t = make(f, tag); print(tag, 'pool', t['pool'], 'kill', t['kill'], flush=True)
        jobs[f'{tag}_curve'] = dict(Fixture=W + f'x3_{tag}.json', Runs=1000, MaxExternal=1500, Checkpoints=list(range(10, 1501, 10)), Tolerance=0.01)
        for p in PATHS:
            jobs[f"{tag}_path_{p['key']}"] = dict(Fixture=W + f'x3_{tag}.json', Runs=1000, MaxExternal=p['dice'], Checkpoints=[p['dice']], Tolerance=0.01,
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
