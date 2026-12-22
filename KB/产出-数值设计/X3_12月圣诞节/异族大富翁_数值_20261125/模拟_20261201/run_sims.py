# 调用真规则引擎 runner（E:/X3Worktrees/mm-sim-20261201/build/binsim）跑全部情景；原始结果留 D 盘，摘要由 analyze.py 写进 KB
import json, subprocess, sys, time
W = 'E:/X3Worktrees/mm-sim-20261201/'
DLL = W + 'build/binsim/MonsterMonopoly.Sim.dll'
FX = W + 'x3_B.json'
TIERS = json.load(open('tiers.json', encoding='utf-8'))
jobs = {
    # 校验：同 v0.1 口径（阶段比较容差 0，300 人 × 700 骰）
    'validate_tol0_700': dict(Runs=300, MaxExternal=700, Checkpoints=[700], Tolerance=0.0),
    'validate_tol001_700': dict(Runs=300, MaxExternal=700, Checkpoints=[700], Tolerance=0.01),
    # 分阶段曲线：新号 0→1500 骰，1000 人，生产容差 0.01
    'curve_1500': dict(Runs=1000, MaxExternal=1500, Checkpoints=list(range(10, 1501, 10)), Tolerance=0.01),
}
for t in TIERS:
    for pol in t['policies']:
        jobs[f"tier_{t['key']}_{pol}"] = dict(Runs=1000, MaxExternal=t['dice'], Checkpoints=[t['dice']], Tolerance=0.01,
                                             SpecInitial=t['spec'], SpecPolicy=pol, GreedyMinDamage=14)
only = sys.argv[1:]
for name, s in jobs.items():
    if only and name not in only: continue
    s = dict(s); s['Fixture'] = FX; s.setdefault('Seed', 20261201)
    sp = W + f'runs/{name}.spec.json'; out = W + f'runs/{name}.json'
    json.dump(s, open(sp, 'w', encoding='utf-8'))
    t0 = time.time()
    r = subprocess.run(['dotnet', DLL, sp, out], capture_output=True, text=True)
    print(name, r.returncode, r.stdout.strip(), r.stderr[-400:], f'{time.time()-t0:.1f}s', flush=True)
    if r.returncode: sys.exit(1)
