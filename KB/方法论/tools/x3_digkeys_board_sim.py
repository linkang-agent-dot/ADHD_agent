# -*- coding: utf-8 -*-
"""X3 挖孔(ActvDigKeys)棋盘摆放模拟：按服务端 GenerateDigKeysBoard 同算法，逐关算「宝物放不下」概率。
2026-09-30 生产告警「GenerateDigKeysBoard treasure cannot be placed」排查固化。

用法：python x3_digkeys_board_sim.py [--ref origin/master] [--repo C:/x3-project] [--n 3000] [--retry 1] [--bigfirst] [--dfs]
  --retry N   模拟「整盘重试 N 次」修法（默认 1 = 现网行为）
  --bigfirst  模拟「大件先放」修法
  --dfs       模拟 2026-10-16 修法「回溯摆放」(PlaceDigKeysSpawnItems DFS，预算 DIG_KEYS_PLACE_SEARCH_BUDGET)，另报每关最大搜索步数
算法要点（ActivityMeta.DigKeys.cs / DigKeys.Resolver.cs）：
  - 奖励关(LevelType 2/4)单宝物、棋盘按形状收敛，跳过
  - BlockedCells 为 0 基 [row,col]；TreasurePool=[[id,num,allowRotate,rotateMode(0=HV两态/1=四态),weight]]，空则用 TreasureIDs
  - 全格洗牌后按池顺序逐件取第一个放得下的锚点；放不下只打 Error 跳过；只有一件都没放下才兜底重试
"""
import argparse, csv, io, json, random, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--ref", default="origin/master"); ap.add_argument("--repo", default="C:/x3-project")
ap.add_argument("--n", type=int, default=3000); ap.add_argument("--retry", type=int, default=1)
ap.add_argument("--bigfirst", action="store_true"); ap.add_argument("--dfs", action="store_true")
ap.add_argument("--budget", type=int, default=20000); ap.add_argument("--levels", default="", help="只跑这些关(逗号分隔关卡号)")
a = ap.parse_args(); only = set(a.levels.split(",")) - {""}

def show(p):
    out = subprocess.run(["git", "-C", a.repo, "show", f"{a.ref}:gdconfig/tsv/{p}"], capture_output=True).stdout.decode("utf-8")
    return list(csv.reader(io.StringIO(out), delimiter="\t"))

lv = show("ActvDigKeys__ActvDigKeysLevel.tsv"); tr = show("ActvDigKeys__ActvDigKeysTreasure.tsv")
shape = {r[0]: [tuple(map(int, p.split(","))) for p in r[1].split(";")] for r in tr if r and r[0].isdigit() and r[1]}

def rot(off, k):
    res = []
    for r, c in off:
        for _ in range(k & 3): r, c = c, -r
        res.append((r, c))
    mr = min(r for r, _ in res); mc = min(c for _, c in res)
    return [(r - mr, c - mc) for r, c in res]

def place(occ, R, C, cells, off, allow, mode):
    maxr = 1 if not allow else (4 if mode == 1 else 2); rs = random.randrange(maxr)
    for r, c in cells:
        for i in range(maxr):
            o = rot(off, (rs + i) % maxr)
            if all(0 <= r + x < R and 0 <= c + y < C and not occ[r + x][c + y] for x, y in o):
                for x, y in o: occ[r + x][c + y] = True
                return True
    return False

def dfs_all(occ, R, C, cells, items):
    """对齐服务端回溯：每份按洗牌格×随机起始朝向生成候选，按池顺序 DFS；返回(全放下?, 步数)。"""
    cands = []
    for e in items:
        allow, mode = e[2] != 0, e[3]; maxr = 1 if not allow else (4 if mode == 1 else 2); rs = random.randrange(maxr)
        rots = [rot(shape[str(e[0])], (rs + i) % maxr) for i in range(maxr)]
        cands.append([[(r + x, c + y) for x, y in o] for r, c in cells for o in rots
                      if all(0 <= r + x < R and 0 <= c + y < C for x, y in o)])
    # 前向检查：每层挑「当前能放位置最少」的那份先放（同数格多的先），任一份无处可放即剪枝；步数=候选判定次数
    steps = [0]
    free = lambda pl: all(not occ[x][y] for x, y in pl)
    def go(left):
        if not left: return True
        best = None
        for u in left:
            fits = []
            for pl in cands[u]:
                steps[0] += 1
                if free(pl): fits.append(pl)
            if not fits: return False
            if best is None or (len(fits), -len(fits[0])) < (len(best[1]), -len(best[1][0])): best = (u, fits)
        if steps[0] > a.budget: return False
        u, fits = best; rest = [v for v in left if v != u]
        for pl in fits:
            for x, y in pl: occ[x][y] = True
            if go(rest): return True
            for x, y in pl: occ[x][y] = False
            if steps[0] > a.budget: return False
        return False
    return go(list(range(len(cands)))), steps[0]

res = []; maxsteps = {}
for r in lv:
    if not r or not r[0].isdigit() or r[2] in ("2", "4"): continue
    if only and r[1] not in only: continue
    R, C = int(r[4]), int(r[5])
    pool = json.loads(r[11]) if len(r) > 11 and r[11].strip() else [[int(x), 1, 0, 0, 1] for x in r[6].split("|") if x]
    items = [e for e in pool for _ in range(max(1, int(e[1])))]
    if a.bigfirst: items.sort(key=lambda e: -len(shape[str(e[0])]))
    blocked = [tuple(x) for x in json.loads(r[13])] if len(r) > 13 and r[13].strip() else []
    fail = 0
    for _ in range(a.n):
        ok = False
        for _ in range(a.retry):
            occ = [[False] * C for _ in range(R)]
            for b in blocked:
                if 0 <= b[0] < R and 0 <= b[1] < C: occ[b[0]][b[1]] = True
            cells = [(i, j) for i in range(R) for j in range(C)]; random.shuffle(cells)
            if a.dfs:
                ok, st = dfs_all(occ, R, C, cells, items); maxsteps[r[1]] = max(maxsteps.get(r[1], 0), st)
                if ok: break
                continue
            if all(place(occ, R, C, cells, shape[str(e[0])], e[2] != 0, e[3]) for e in items): ok = True; break
        fail += not ok
    if fail: res.append((r[0], r[1], f"{R}x{C}", len(blocked), fail / a.n))
print(f"{a.ref}  retry={a.retry} bigfirst={a.bigfirst} dfs={a.dfs}  有放不下概率的普通关: {len(res)}")
if a.dfs:
    top = sorted(maxsteps.items(), key=lambda x: -x[1])[:5]
    print("  最大搜索步数 Top5(关:步数):", ", ".join(f"{k}:{v}" for k, v in top), f" 预算={a.budget}")
for x in sorted(res, key=lambda x: -x[4]): print(f"  关{x[1]:>3} cfg={x[0]} {x[2]} 障碍{x[3]:>2}  放不下 {x[4]:.1%}")
