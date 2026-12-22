# 关卡BP 2280 + 猜酒杯榜 106030 + 星际穿越套装：整体投放数据（读主工作区 HEAD = 本地快照，即将搬去 df 的版本）→ JSON
import io, json, subprocess
REPO = 'C:/x3-project'


def show(f):
    return subprocess.run(['git', '-C', REPO, 'show', 'HEAD:gdconfig/tsv/' + f], capture_output=True).stdout.decode('utf-8', 'replace').replace('\r\n', '\n')


def table(f, col=0):
    out = {}
    for l in show(f).split('\n'):
        c = l.split('\t')
        if l and len(c) > col:
            out.setdefault(c[col], []).append(c)
    return out


txt = {}
for l in show('i18n/Text__Text.tsv').split('\n'):
    c = l.split('\t')
    if len(c) > 3:
        for k in c[0].split('|'):
            txt.setdefault(k, c[3])
rw = table('Reward__Reward.tsv', 1)


def items(g):
    return [{'id': r[3], 'name': txt.get('TXT_Item_Name_' + r[3], r[3]), 'n': r[5]} for r in rw.get(str(g), [])]


bp = sorted((r for rs in table('ActvBattlePassScore__BattlePassScoreReward.tsv').values() for r in rs if len(r) > 6 and r[1] == '180'), key=lambda r: int(r[2]))
tiers = [{'lv': int(r[2]), 'need': r[3], 'free': items(r[4]), 'adv': items(r[5]), 'sup': items(r[6]), 'gids': r[4:7]} for r in bp]
rank = [{'from': r[2], 'to': r[3], 'rw': items(r[4])} for rs in table('Rank__RankRewardSlotCfg.tsv').values() for r in rs if len(r) > 4 and r[1] == '2095']
score = [{'aim': r[2], 'rw': items(r[3])} for rs in table('ActvScore__ActvScoreGroup.tsv').values() for r in rs if len(r) > 3 and r[1] == '6030']
packs = [{'id': r[0], 'name': r[2], 'price': r[7]} for k in ('130092', '130093') for r in table('Pack__Pack.tsv').get(k, [])]
suit_items = [{'id': str(i), 'name': txt.get('TXT_Item_Name_%d' % i, '')} for i in range(81161, 81179)]
json.dump({'tiers': tiers, 'rank': rank, 'score': score, 'packs': packs, 'suit_items': suit_items},
          io.open(r'C:/Users/linkang/AppData/Local/Temp/claude/C--Users-linkang/b94fc8ce-ab63-4987-aaaa-39365229b939/scratchpad/bp_overview.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for t in tiers:
    f = lambda xs: ' + '.join('%s×%s' % (x['name'], x['n']) for x in xs)
    print('Lv%-2d 免费: %s || 高级: %s || 至尊: %s' % (t['lv'], f(t['free']), f(t['adv']), f(t['sup'])))
print('packs', packs)
for r in rank: print('rank %s-%s' % (r['from'], r['to']), ' + '.join('%s×%s' % (x['name'], x['n']) for x in r['rw']))
for s in score: print('score %s' % s['aim'], ' + '.join('%s×%s' % (x['name'], x['n']) for x in s['rw']))
