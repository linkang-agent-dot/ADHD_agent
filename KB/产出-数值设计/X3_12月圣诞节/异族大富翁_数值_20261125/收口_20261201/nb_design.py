# 新棋盘结构（用户 12-01 定：少回血、多攻击、升级格取消改「踩满 X 次升 1 级」、等级挂 Boss 难度；ROI 不变；删绕的 / 没反馈的机制）
# 生成新棋盘夹具（基于 ×0.8 档 x3_x08.json）并用 sim_nb 引擎（开发分支规则副本 + 踩格计数升级）快速评估。
# 用法：python nb_design.py tune   → 打印若干参数组合的击杀 / 死亡 / 伤害 / 每只 Boss 骰数
import json, copy, subprocess, sys, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
W = 'E:/X3Worktrees/mm-sim-20261201/'
NB_SQ = W + 'build/nb_sq/nb_sq.dll'; NB_RUN = W + 'build/nb_run/nb_run.dll'
BASE = json.load(open(W + 'x3_x08.json', encoding='utf-8'))
NEW_IDS = iter(range(21527350, 21527399))
ADV_IDS = []   # 最近一次 build 的高级格 ID


def build(p):
    """p: dict(ice, fire, weapon, rec, rec_vals, atk_vals, hits, by_type, hp_mult{1,2,3}, drop_resist, drop_magic, skills, revive_fixed, maxlv)"""
    d = copy.deepcopy(BASE); c = d['Config']; sq = c['Squares']
    tmpl = {t: copy.deepcopy(sq[str(i)]) for t, i in [('Start', 21527321), ('IceAttack', 21527323), ('FireAttack', 21527326), ('WeaponAttack', 21527329), ('Recover', 21527333), ('MagicDice', 21527322)]}
    ids = [21527321]; newsq = {'21527321': tmpl['Start']}
    ids_iter = iter(range(21527350, 21527399))
    def add(t, vals, kind):
        sid = next(ids_iter); q = copy.deepcopy(tmpl[t]); q['ID'] = sid
        n = p.get('maxlv', 3); q['MaxLevel'] = n; q['WeightLevel'] = [100] * n
        if kind == 'atk': q['Effects'] = [dict(Type='Attack', Value=0, Values=vals[:n], TargetType='Start', IgnoreResistance=False)]
        elif kind == 'rec': q['Effects'] = [dict(Type='Recover', Value=0, Values=vals[:n], TargetType='Start', IgnoreResistance=False)]
        newsq[str(sid)] = q; ids.append(sid)
    # NB5：每类攻击格里有 adv 个「高级格」（大冰 / 大火 / 高级武器），同类型（共用升级计数），伤害 = 普通 × adv_mult
    adv = p.get('adv', 0); advv = p.get('adv_vals') or [int(round(v * p.get('adv_mult', 2.5))) for v in p['atk_vals']]
    ADV_IDS.clear()
    for t, n in [('IceAttack', p['ice']), ('FireAttack', p['fire']), ('WeaponAttack', p['weapon'])]:
        for k_ in range(n):
            is_adv = k_ >= n - adv
            add(t, advv if is_adv else p['atk_vals'], 'atk')
            if is_adv: ADV_IDS.append(ids[-1])
    for k_ in range(p['rec']):
        if p.get('rec_special') and k_ == p['rec'] - 1:   # 消融用：最后一个回血格换回「特殊回血」（血上限 +6 + 回血）
            sid = next(ids_iter); q = copy.deepcopy(sq['21527339']); q['ID'] = sid; q['Effects'][1]['Values'] = p['rec_vals']; newsq[str(sid)] = q; ids.append(sid)
        else: add('Recover', p['rec_vals'], 'rec')
    if not p.get('drop_magic', True):
        q = copy.deepcopy(tmpl['MagicDice']); newsq['21527322'] = q; ids.append(21527322)
    assert len(ids) == 16, len(ids)
    c['Squares'] = newsq; c['BoardSquareIDs'] = ids
    c['LevelUpHits'] = p['hits']; c['LevelByType'] = p.get('by_type', True)
    for m in c['Monsters'].values():
        m['Health'] = int(round(m['Health'] * p['hp_mult'][m['Level']]))
        if p.get('drop_resist', True): m['Resistances'] = []
        if p.get('skills') == 'attack_only': m['Skills'] = [s for s in m['Skills'] if s['ID'] == 21810001]
        if p.get('skill_cd'): m['SkillCD'] = p['skill_cd']
    if p.get('revive_fixed') is not None:
        d['Rewards']['D/fixed'] = {'1202': p['revive_fixed']}
        c['RecoverDrops'] = [dict(DiceTotals=list(range(3, 19)), Reward='D/fixed')]
    return d


def quick(p, tag, runs=300, ext=1500):
    d = build(p); fx = W + f'x3_nb_{tag}.json'; json.dump(d, open(fx, 'w', encoding='utf-8'), ensure_ascii=False)
    out = W + f'runs/nb_{tag}_sq.json'
    subprocess.run(['dotnet', NB_SQ, fx, str(runs), str(ext), '20261201', out], check=True, capture_output=True)
    R = json.load(open(out, encoding='utf-8')); E = R['Externals']
    return dict(kills=R['Kills'] / E * 800, deaths=R['Deaths'] / E * 800, dmg=R['Damage'] / E, rolls=R['Rolls'] / E,
                boss=[(b['Idx'], round(b['Ext']), round(b['Rolls'], 1), round(b['Lvl'], 2), round(b['HP'])) for b in R['Boss'][:15]])


DEFAULT = dict(ice=4, fire=4, weapon=5, rec=2, rec_vals=[3, 6, 9], atk_vals=[6, 12, 18], hits=[3, 3], by_type=True,
               hp_mult={1: 1.0, 2: 1.0, 3: 1.0}, drop_resist=True, drop_magic=True, skills='attack_only', revive_fixed=16, maxlv=3)

if __name__ == '__main__' and sys.argv[1:2] == ['tune']:
    import itertools
    grid = json.loads(sys.argv[2]) if len(sys.argv) > 2 else [{}]
    for i, over in enumerate(grid):
        p = dict(DEFAULT); p.update({k: ({int(a): b for a, b in v.items()} if k == 'hp_mult' else v) for k, v in over.items()})
        r = quick(p, f'tune{i}')
        print(json.dumps(over, ensure_ascii=False), '| kills/800', round(r['kills'], 1), 'deaths/800', round(r['deaths'], 1), 'dmg/ext', round(r['dmg'], 2), 'rolls/ext', round(r['rolls'], 3), flush=True)
        print('   boss', r['boss'], flush=True)
