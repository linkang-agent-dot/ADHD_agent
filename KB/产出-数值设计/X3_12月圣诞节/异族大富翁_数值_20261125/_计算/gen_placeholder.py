# 异族大富翁 一期/二期 占位配置生成（只追加行，不改已有行）。数值=数值稿v0.1方案B；Content.Enabled=0
import csv, io, sys, json
sys.stdout.reconfigure(encoding='utf-8')
WT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'D:/X3Worktrees/monster-monopoly-config-20261125'
T = WT + '/gdconfig/tsv/'
FX = json.load(open('D:/CodexEvidence/MonsterMonopoly_20261125/board16_comparison/fixture16.json', encoding='utf-8'))


def header(name):
    raw = io.open(T + name + '.tsv', encoding='utf-8', newline='').read()
    recs = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    hi = max(i for i, r in enumerate(recs[:8]) if r and r[0] in ('ID', 'Id'))
    return recs[hi], raw


def find_raw(name, id_):
    for line in io.open(T + name + '.tsv', encoding='utf-8', newline='').read().split('\n'):
        if line.split('\t')[0] == str(id_):
            return line.split('\t')
    raise KeyError(id_)


def append(name, rows):
    hdr, raw = header(name)
    ids = set(l.split('\t')[0] for l in raw.split('\n'))
    out = []
    for r in rows:
        if isinstance(r, dict):
            cells = [''] * len(hdr)
            for k, v in r.items():
                cells[hdr.index(k)] = str(v)
        else:
            cells = r
        assert cells[0] not in ids, (name, cells[0])
        ids.add(cells[0])
        out.append('\t'.join(cells))
    if not raw.endswith('\n'):
        raw += '\n'
    io.open(T + name + '.tsv', 'w', encoding='utf-8', newline='').write(raw + '\n'.join(out) + '\n')
    print(name, '+', len(out))


def J(xs):
    return '|'.join(str(x) for x in xs)


DIE, SPEC, COIN, XW = 1280, 1281, 1202, 52003

# ---------- Item ----------
hdr, _ = header('Item__Item')


def item(src, id_, name, desc):
    c = find_raw('Item__Item', src)
    c[0] = str(id_)
    c[hdr.index('Name')] = name
    c[hdr.index('Desc')] = desc
    c[hdr.index('ObtainID')] = ''
    c[hdr.index('ObtainTips')] = '通过异族大富翁活动获取'
    return c


append('Item__Item', [item(1057, DIE, '异族普通骰', '在异族大富翁活动中投掷，点数会直接攻击异族首领！'),
                      item(1058, SPEC, '异族指定骰', '在异族大富翁活动中使用，可自选1～6点投掷！')])

# ---------- Reward ----------
rid = [51000001]
rows = []


def grp(g, entries, note):
    for (it, n, dt, dp) in entries:
        i = rid[0]
        rid[0] += 1
        rows.append({'ID': i, 'RewardID': g, 'ItemType': 1, 'ItemID': it, 'MinNum': n, 'DropType': dt,
                     'DropPara': dp, '列2': note, 'DisplayOrder': i})


grp(5100001, [(165905, 2, 2, 2552), (55100, 2, 2, 2296), (11002, 2, 2, 1531), (11003, 2, 2, 1199),
              (19003, 1, 2, 868), (11004, 1, 2, 641), (55101, 1, 2, 612), (1002, 1272, 2, 301)],
    '异族大富翁-投骰奖(占位v0.1方案B)')
for v in (10, 20, 30, 40, 50, 60, 70):
    grp(5100010 + v // 10, [(COIN, v, 1, 10000)], f'异族大富翁-阶段奖代币{v}')
for v in (40, 50, 60, 80):
    grp(5100020 + v // 10, [(COIN, v, 1, 10000), (SPEC, 1, 1, 598)], f'异族大富翁-第4段代币{v}+指定骰5.98%')
KD = {1: [(3, 10), (2, 50), (1, 200)], 2: [(4, 10), (3, 50), (2, 100), (1, 100)], 3: [(5, 10), (4, 50), (3, 100), (2, 100)]}
for lv, dd in KD.items():
    grp(5100030 + lv, [(DIE, n, 2, w) for n, w in dd] + [(XW, 1, 1, 2341)], f'异族大富翁-击杀Lv{lv}返骰+信物23.41%')
for k, v in ((1, 10), (2, 20), (3, 40)):
    grp(5100040 + k, [(COIN, v, 1, 10000)], f'异族大富翁-复活奖代币{v}')
TIER = [[(XW, 4)], [(XW, 6)], [(XW, 4), ('CARD', 2)], [(XW, 10), ('CARD', 2)], [(XW, 6), ('CARD', 4)]]
for base, card, tag in ((5100050, 180097, '一期卡97'), (5100060, 180098, '二期卡98')):
    for t, ent in enumerate(TIER, 1):
        grp(base + t, [(card if it == 'CARD' else it, n, 1, 10000) for it, n in ent], f'异族大富翁-累计伤害第{t}档-{tag}')
append('Reward__Reward', rows)

# ---------- MM tables ----------
C = FX['Config']
TYPE = {'Start': 0, 'MagicDice': 1, 'IceAttack': 2, 'FireAttack': 3, 'WeaponAttack': 4, 'Recover': 5, 'RecoverSpecial': 6, 'Upgrade': 7}
sq = []
for n, sid in enumerate(C['BoardSquareIDs']):
    v = C['Squares'][str(sid)]
    L = v['MaxLevel']
    r = {'ID': 5101001 + n, 'SquareType': TYPE[v['Type']], 'MaxLevel': L, 'WeightLevel': J([100] * L), 'IgnoreResistance': 0, 'Variant': 0}
    ut, uv = [], []
    for e in v['Effects']:
        vals = e['Values'] or [e['Value']] * L
        if e['Type'] == 'Attack':
            r['AttackValues'] = J(vals)
            r['IgnoreResistance'] = 1 if e['IgnoreResistance'] else 0
        elif e['Type'] == 'Recover':
            r['RecoverValues'] = J(vals)
        elif e['Type'] == 'HealthMax':
            r['HealthMaxValues'] = J(vals)
        elif e['Type'] == 'Upgrade':
            ut.append(TYPE[e['TargetType']])
            uv.append(e['Value'])
    if ut:
        r['UpgradeTargetTypes'] = J(ut)
        r['UpgradeValues'] = J(uv)
    if v['Type'] == 'WeaponAttack':
        r['Variant'] = 1 if r['IgnoreResistance'] else 2
    if v['Type'] == 'Recover':
        r['Variant'] = 1 if r['RecoverValues'].startswith('3') else 2
    sq.append(r)
append('ActvMonsterMonopolySquare__ActvMonsterMonopolySquare', sq)
append('ActvMonsterMonopolySkill__ActvMonsterMonopolySkill',
       [{'ID': 5101, 'SkillType': 0, 'Value': 6}, {'ID': 5102, 'SkillType': 1, 'Value': 1000}, {'ID': 5103, 'SkillType': 2, 'Value': 10}])
RES = {'IceAttack': 5101, 'FireAttack': 5102, 'WeaponAttack': 5103}
append('ActvMonsterMonopolyResistance__ActvMonsterMonopolyResistance',
       [{'ID': 5101, 'AttackType': 2, 'Value': 5000}, {'ID': 5102, 'AttackType': 3, 'Value': 5000}, {'ID': 5103, 'AttackType': 4, 'Value': 5000}])
MT = {'FullRecover': 1, 'UpgradeIceAndFire': 2, 'UpgradeWeapon': 3, 'UpgradeRecover': 4, 'ImmuneAllAttack': 5, 'IneffectiveMonsterSkill': 6, 'None': 7}
AT = {'ImmuneAllAttack': 0, 'IneffectiveMonsterSkill': 1}
mg = []
for n, m in enumerate(C['Magic']):
    r = {'ID': 5101 + n, 'Weight': m['Weight'], 'MagicType': MT[m['Type']]}
    if m['Upgrades']:
        r['UpgradeTypes'] = J(TYPE[u['TargetType']] for u in m['Upgrades'])
        r['UpgradeValues'] = J(u['Value'] for u in m['Upgrades'])
    if m['Attributes']:
        r['AttributeTypes'] = J(AT[a['Type']] for a in m['Attributes'])
        r['AttributeRounds'] = J(a['Rounds'] for a in m['Attributes'])
    mg.append(r)
append('ActvMonsterMonopolyMagic__ActvMonsterMonopolyMagic', mg)
append('ActvMonsterMonopolyRecover__ActvMonsterMonopolyRecover',
       [{'ID': 5101, 'GroupID': 51, 'Sort': 1, 'DiceTotals': '3|4|5|6', 'RewardID': 5100041},
        {'ID': 5102, 'GroupID': 51, 'Sort': 2, 'DiceTotals': J(range(7, 15)), 'RewardID': 5100042},
        {'ID': 5103, 'GroupID': 51, 'Sort': 3, 'DiceTotals': J(range(15, 19)), 'RewardID': 5100043}])


def p2med(mid, k):
    return FX['Rewards'][f'S/{mid}/{k}'].get('11112769', 0)


order = C['IntervalMonsterIDs'] + [x for g in C['LevelMonsterGroups'] for x in g]
mons, grps, cfgs = [], [], []
for per, mbase, gbase, cid in ((1, 5111001, 5111, 51001), (2, 5112001, 5121, 51002)):
    MID = {mid: mbase + i for i, mid in enumerate(order)}
    for mid in order:
        m = C['Monsters'][str(mid)]
        st = [(5100020 if k == 4 else 5100010) + p2med(mid, k) // 10 for k in (1, 2, 3, 4)]
        mons.append({'ID': MID[mid], 'Level': m['Level'], 'Weight': m['Weight'], 'Health': m['Health'], 'AttackCD': m['AttackCD'],
                     'AttackValue': m['AttackValue'], 'SkillCD': m['SkillCD'], 'SkillIDs': '5101|5102|5103',
                     'SkillWeights': J(s['Weight'] for s in m['Skills']), 'RollRewardID': 5100001, 'StageRewardIDs': J(st),
                     'KillRewardID': 5100030 + m['Level'], 'ResistanceIDs': J(RES[r['AttackType']] for r in m['Resistances'])})
    for i, g in enumerate(C['LevelMonsterGroups']):
        grps.append({'ID': gbase + i, 'MonsterIDs': J(MID[x] for x in g)})
    cfgs.append({'ID': cid, 'ActivityType': 510, 'BoardSize': 16, 'DiceSides': 6, 'NormalDiceItemID': DIE, 'SpecificDiceItemID': SPEC,
                 'NormalDiceCount': 1, 'SpecificDiceCount': 1, 'RecoverDiceCount': 1,
                 'InitialPieceHP': C['InitialPieceHP'], 'InitialPieceMaxHP': C['InitialPieceMaxHP'], 'PieceMaxHPLimit': C['PieceMaxHPLimit'],
                 'RecoverHP': C['RecoverHP'], 'MagicRollTimes': C['MagicRollTimes'], 'SquareIDs': J(range(5101001, 5101017)),
                 'IntervalMonsterIDs': J(MID[x] for x in C['IntervalMonsterIDs']), 'MonsterGroupIDs': J(gbase + i for i in range(3)),
                 'MagicIDs': J(range(5101, 5108)), 'RecoverDropGroupID': 51, 'Enabled': 0})
append('ActvMonsterMonopolyMonster__ActvMonsterMonopolyMonster', mons)
append('ActvMonsterMonopolyGroup__ActvMonsterMonopolyGroup', grps)
append('ActvMonsterMonopolyCfg__ActvMonsterMonopolyCfg', cfgs)

# ---------- ActvOnline ----------
hdr, _ = header('ActvOnline__ActvOnline')


def ao(id_, cid, note):
    c = find_raw('ActvOnline__ActvOnline', 102816)
    H = hdr.index
    c[0] = str(id_)
    c[H('列1')] = note
    c[H('ActvName')] = '异族大富翁'
    c[H('ActvDesc')] = '掷出骰子击败异族首领，赢取圣诞珍稀奖励！'
    c[H('ContentID')] = str(cid)
    c[H('ActvType')] = '510'
    for k in ('ChainPackID', 'DailyReward', 'MarqueeRuntipsID', 'BaseActvID', 'GroupId', 'ActvRule'):
        c[H(k)] = ''
    c[H('TopResource')] = f'{DIE}|{COIN}'
    return c


if '--with-ao' in sys.argv:
  append('ActvOnline__ActvOnline', [ao(151001, 51001, '26圣诞节-异族大富翁一期(替普通P2;12-17~23;占位v0.1,Content.Enabled=0)'),
                                    ao(151002, 51002, '26圣诞节-异族大富翁二期(替普通P4;12-31~01-07;占位v0.1,Content.Enabled=0)')])
