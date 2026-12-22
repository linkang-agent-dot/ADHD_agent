# 异族大富翁 配置支线 M4 迁移 + 开活动行（占位数值）。只追加行，不改已有行（PostProcessData 的 SKIP 集除外）。
import csv, io, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
WT = 'E:/X3Worktrees/monster-monopoly-config-m4/gdconfig/tsv/'
OLD, CFG = '5d9430f8ddd', '9947f9f7bcb'
DRY = '--dry' in sys.argv


def git_show(ref, name):
    return subprocess.run(['git', '-C', 'C:/x3-project', 'show', f'{ref}:gdconfig/tsv/{name}.tsv'],
                          capture_output=True, check=True).stdout.decode('utf-8')


def parse(raw):
    recs = list(csv.reader(io.StringIO(raw), delimiter='\t'))
    hi = max(i for i, r in enumerate(recs[:10]) if r and r[0] == 'ID')
    return recs[hi], recs[hi + 1:]


def wt_raw(name):
    return io.open(WT + name + '.tsv', encoding='utf-8', newline='').read()


pending = {}  # name -> list of line strings


def ids_of(name):
    H, rows = parse(wt_raw(name))
    return set(r[0] for r in rows if r)


def add(name, cells_or_dict):
    H, rows = parse(wt_raw(name))
    if isinstance(cells_or_dict, dict):
        cells = [''] * len(H)
        for k, v in cells_or_dict.items():
            cells[H.index(k)] = str(v)
    else:
        cells = list(cells_or_dict)
    assert len(cells) == len(H), (name, cells[0], len(cells), len(H))
    used = ids_of(name) | set(l.split('\t')[0] for l in pending.get(name, []))
    assert cells[0] not in used, ('ID collision', name, cells[0])
    for c in cells:
        assert '\t' not in c and '\n' not in c and '"' not in c, (name, cells[0], c)
    pending.setdefault(name, []).append('\t'.join(cells))


def row_by_id(name, id_, col=0):
    H, rows = parse(wt_raw(name))
    hits = [r for r in rows if len(r) > col and r[col] == str(id_)]
    assert len(hits) == 1, (name, id_, len(hits))
    r = list(hits[0])
    if len(r) < len(H):
        r += [''] * (len(H) - len(r))
    return H, r


J = lambda xs: '|'.join(str(x) for x in xs)

# ---------- 1. 迁移配置线 138 行 ----------
TABLES = ['Item__Item', 'Reward__Reward'] + ['ActvMonsterMonopoly%s__ActvMonsterMonopoly%s' % (t, t) for t in
                                             ('Square', 'Skill', 'Resistance', 'Magic', 'Recover', 'Monster', 'Group', 'Cfg')]
migrated = 0
for name in TABLES:
    Ho, rows_old = parse(git_show(OLD, name))
    Hc, rows_cfg = parse(git_show(CFG, name))
    Hw, _ = parse(wt_raw(name))
    old_ids = set(r[0] for r in rows_old if r)
    new_rows = [r for r in rows_cfg if r and r[0] not in old_ids]
    for r in new_rows:
        d = dict(zip(Hc, r))
        if Hc == Hw:
            add(name, r)
        else:
            extra = [h for h in Hw if h not in Hc]
            missing = [h for h in Hc if h not in Hw]
            assert not missing, (name, missing)
            cells = [d.get(h, '') for h in Hw]
            add(name, cells)
        migrated += 1
    print(f'{name}: migrate {len(new_rows)} (header same={Hc == Hw})')
assert migrated == 138, migrated

# ---------- 2. Cfg 新列（M4 v0.5）+ 打开 Enabled ----------
# 覆盖 pending 中两条 Cfg 行的新列
cfg_name = TABLES[-1]
H, _ = parse(wt_raw(cfg_name))
PIGGY = (285101, 285102, 285103)
newcfg = []
for line in pending[cfg_name]:
    c = line.split('\t')
    d = dict(zip(H, c))
    per = 1 if d['ID'] == '51001' else 2
    d.update({'Enabled': 1,                      # 用户要「能开活动」：Content 打开，上线时间由 iGame 部署控制（AO TC=0）
              'OtherRewardGroupID': 5100 + per,  # 累计伤害五档：组 5101 一期 / 5102 二期
              'RankScoreType': 0,                # 待拍：榜分口径
              'PiggyBankTriggerStep': 6, 'PiggyBankPackID': PIGGY[0], 'PiggyBankPackID2': PIGGY[1], 'PiggyBankPackID3': PIGGY[2],
              'PiggyBankNeedCount': 10, 'PiggyBankNeedCount2': 20, 'PiggyBankNeedCount3': 30,
              'PiggyBankRepeatMode': 2})         # 照现役：每档每日一次 UTC0
    newcfg.append('\t'.join(str(d[h]) for h in H))
pending[cfg_name] = newcfg

# ---------- 3. 累计伤害档位表 ----------
OR = 'ActvMonsterMonopolyOtherReward__ActvMonsterMonopolyOtherReward'
NEED = (300, 1000, 2200, 4400, 9500)
for per, rbase in ((1, 5100050), (2, 5100060)):
    for t in range(1, 6):
        add(OR, {'ID': 5100 + (per - 1) * 5 + t, 'Group': 5100 + per, 'NeedDamage': NEED[t - 1], 'RewardID': rbase + t})

# ---------- 4. 存钱罐（现金档，照现役航海罐 280002/4/5 结构；价格待调） ----------
rid = 51000057
RH, _ = parse(wt_raw('Reward__Reward'))
for src_pack, new_pack, grp, tag in ((280002, PIGGY[0], 5100071, '档1'), (280004, PIGGY[1], 5100072, '档2'), (280005, PIGGY[2], 5100073, '档3')):
    PH, p = row_by_id('Pack__Pack', src_pack)
    src_grp = p[PH.index('Content')]
    _, rws = parse(wt_raw('Reward__Reward'))
    for r in [r for r in rws if len(r) > 1 and r[1] == src_grp]:
        d = dict(zip(RH, r + [''] * (len(RH) - len(r))))
        d['ID'] = rid; d['DisplayOrder'] = rid; d['RewardID'] = grp
        d['ItemID'] = {'1057': '1280', '1058': '1281'}.get(d['ItemID'], d['ItemID'])
        d['列1'] = ''
        d['列2'] = f'异族大富翁-存钱罐{tag}(占位,克隆{src_grp},罗盘→异族骰;价格待调)'
        add('Reward__Reward', d)
        rid += 1
    p[0] = str(new_pack)
    p[PH.index('列1')] = f'26圣诞-异族大富翁存钱罐礼包-{tag}(克隆{src_pack};占位价格待调)'
    p[PH.index('Content')] = str(grp)
    p[PH.index('Name')] = '异族珍宝罐'
    add('Pack__Pack', p)

# ---------- 5. 集市（照抄黑五 P2 Exchange 1359，卡 98→本期卡） ----------
EH, erows = parse(wt_raw('ActvExchange__ActvExchange'))
src = [r for r in erows if len(r) > 1 and r[1] == '1359']
assert len(src) == 14
for per, cid, card, cname in ((1, 151003, '180097', '猎月之约（纪念卡）'), (2, 151004, '180098', '包厢里的邀约（纪念卡）')):
    for n, r in enumerate(sorted(src, key=lambda r: int(r[0]))):
        d = dict(zip(EH, r + [''] * (len(EH) - len(r))))
        d['ID'] = cid * 100 + n
        d['ContentID'] = cid
        if d['ChangeItem'] == '180098':
            d['ChangeItem'] = card; d['道具名'] = cname
        add('ActvExchange__ActvExchange', d)

# ---------- 6. ActvOnline 主活动 + 集市子活动 ----------
AH, base = row_by_id('ActvOnline__ActvOnline', 102816)
for aid, cid, note, recycle in (
        (151001, 51001, '26圣诞节-异族大富翁一期(替普通P2;12-17~23;iGame部署TC=0;占位数值v0.1)', ''),
        (151002, 51002, '26圣诞节-异族大富翁二期(替普通P4;12-31~01-07;iGame部署TC=0;占位数值v0.1;期末回收异族骰)', '1280,2100|1281,2100')):
    c = list(base)
    c[0] = str(aid)
    c[AH.index('列1')] = note
    c[AH.index('ActvName')] = '异族大富翁'
    c[AH.index('ActvDesc')] = '掷出骰子击败异族首领，赢取圣诞珍稀奖励！'
    c[AH.index('ContentID')] = str(cid)
    c[AH.index('ActvType')] = '510'
    for k in ('ChainPackID', 'PackDailyRefresh', 'DailyReward', 'MarqueeRuntipsID', 'BaseActvID', 'GroupId', 'ActvRule'):
        c[AH.index(k)] = ''
    c[AH.index('TopResource')] = '1280|1202'
    c[AH.index('ItemRecycle')] = recycle
    add('ActvOnline__ActvOnline', c)
AH, base = row_by_id('ActvOnline__ActvOnline', 101359)
for aid, note in ((151003, '26圣诞节-异族集市-一期(克隆黑五P2集市101359;随151001开)'), (151004, '26圣诞节-异族集市-二期(克隆黑五P2集市101359;随151002开)')):
    c = list(base)
    c[0] = str(aid)
    c[AH.index('列1')] = note
    c[AH.index('ContentID')] = str(aid)
    c[AH.index('TopResource')] = '1280|1202'
    c[AH.index('GroupId')] = ''
    add('ActvOnline__ActvOnline', c)

# ---------- 7. ActvGroupSchedule 主→子绑定（照 10794） ----------
GH, g = row_by_id('ActvOnline__ActvGroupSchedule', 10794)
for gid, main, mname, sub, sname in ((15101, 151001, '异族大富翁一期', 151003, '异族集市-一期'), (15102, 151002, '异族大富翁二期', 151004, '异族集市-二期')):
    c = list(g)
    c[0] = str(gid); c[GH.index('MainActvID')] = str(main); c[GH.index('主活动')] = mname
    c[GH.index('ActvID')] = str(sub); c[GH.index('活动名')] = sname
    add('ActvOnline__ActvGroupSchedule', c)

# ---------- 写盘 ----------
for name, lines in pending.items():
    print(f'{name}: +{len(lines)}')
    if DRY:
        continue
    raw = wt_raw(name)
    if not raw.endswith('\n'):
        raw += '\n'
    io.open(WT + name + '.tsv', 'w', encoding='utf-8', newline='').write(raw + '\n'.join(lines) + '\n')
print('total', sum(len(v) for v in pending.values()), 'DRY' if DRY else 'WRITTEN')
