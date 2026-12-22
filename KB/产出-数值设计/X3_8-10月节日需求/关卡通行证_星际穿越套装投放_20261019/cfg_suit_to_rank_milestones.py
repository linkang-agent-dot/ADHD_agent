# -*- coding: utf-8 -*-
"""星际穿越套装部件从猜酒杯关卡挪到「星际争霸」积分榜（106030）的积分档；关卡原位置改发养成线（用户 10-20）。
用户原话：「主城和配件都可以放到排行榜那个活动里面，原位置可以换养成线就行」。高级主城仍只发排行榜前 20 名；能量环流仍在星际挚礼累充。

积分 = 消耗朗姆酒券张数（任务 2352）。按猜酒杯券经济模型 v1 + 通行证：$200≈241~276 张、$400≈306~367 张、$700≈433~492 张；
1000/1500 两档不买锚点礼包到不了 ⇒ 五档改成 100 / 250 / 350 / 450 / 600：
  726201  100 → 825006（原奖励，海妖榜共用组，不动）
  726202  250 → 新组 92819 = 825007 原奖励 + 初级主城·未来战舰 81161（≈$200）
  726203  350 → 新组 92820 = 825008 原奖励 + 启航之翼 81167（≈$400）
  726204  450 → 新组 92821 = 825009 原奖励 + 巡航炮 81171（≈$700，≈上榜门槛 430）
  726205  600 → 825010（原奖励，不动）
☠ 825006-825010 是「海妖排行榜奖励」共用组，不能往里加套装，所以三档新建组（复制原奖励 + 套装件）。
关卡原位置（10-20 定的 L40 / L50 / L60）：套装行原地换成万能传奇信物 52003，L40 ×3、L50 ×4、L60 ×5
（对齐 L55~L70 逢 5 关 52003 ×4~6；L60 原有 52003 ×5，合计 ×10）。
usage: python cfg_suit_to_rank_milestones.py <worktree 根>
"""
import io, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
THRESHOLDS = {'726201': '100', '726202': '250', '726203': '350', '726204': '450', '726205': '600'}
NEW_GROUPS = [  # (积分档, 新组, 复制的原组, 套装道具, 名称)
    ('726202', '92819', '825007', '81161', '初级主城·未来战舰'),
    ('726203', '92820', '825008', '81167', '启航之翼'),
    ('726204', '92821', '825009', '81171', '巡航炮'),
]
ROW0 = 16166129
LEVEL_SWAP = {  # 套装行 → 养成线（行号, 原道具, 新数量）
    '16166003': ('81161', '3', 'L40'),
    '16166128': ('81167', '4', 'L50'),
}
LEGEND = '52003'


def load(name):
    raw = io.open(ROOT + name, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(name, lines, nl):
    io.open(ROOT + name, 'wb').write(nl.join(lines).encode('utf-8'))


# Reward：三个新组；关卡套装行换 52003
lines, nl = load('Reward__Reward.tsv')
ids = set(l.split('\t')[0] for l in lines)
cols = [l.split('\t') for l in lines]
new_rows, row = [], ROW0
for _, gid, src, item, name in NEW_GROUPS:
    src_rows = [c for c in cols if len(c) > 3 and c[1] == src]
    assert src_rows, src
    # 复制原组每一行，再追加一行套装件（以原组第一行为模板）
    for c in src_rows + [src_rows[0]]:
        n = list(c)
        n[0], n[1] = str(row), gid
        n[11] = '26万圣-星际争霸积分档(复制%s)' % src
        n[14] = str(row)   # DisplayOrder：原行填的是自己的行号，组内不能重复
        new_rows.append(n)
        row += 1
    last = new_rows[-1]
    last[3], last[5] = item, '1'
    last[11] = '26万圣-星际争霸积分档 星际穿越·' + name
assert not ids & set(r[0] for r in new_rows), 'Reward 行号已被占'
for i, c in enumerate(cols):
    if c[0] in LEVEL_SWAP:
        old, num, lv = LEVEL_SWAP[c[0]]
        assert c[3] == old, (c[0], c[3])
        c[3], c[5] = LEGEND, num
        c[11] = '猜酒杯%s 养成线(10-20 星际穿越部件挪到星际争霸积分档)' % lv
        lines[i] = '\t'.join(c)
    elif len(c) > 3 and c[1] == '92360' and c[3] == '81171':
        c[3], c[5] = LEGEND, '5'
        c[11] = '猜酒杯L60 养成线(10-20 巡航炮挪到星际争霸积分档)'
        lines[i] = '\t'.join(c)
at = [i for i, l in enumerate(lines) if l.split('\t')[0] == '16166128'][0]
lines[at + 1:at + 1] = ['\t'.join(r) for r in new_rows]
save('Reward__Reward.tsv', lines, nl)

# ScoreGroup：门槛 + 新组
lines, nl = load('ActvScore__ActvScoreGroup.tsv')
hit = 0
gmap = {g[0]: g[1] for g in NEW_GROUPS}
for i, l in enumerate(lines):
    c = l.split('\t')
    if c[0] in THRESHOLDS:
        assert c[1] == '6030', c
        c[2] = THRESHOLDS[c[0]]
        if c[0] in gmap:
            c[3] = gmap[c[0]]
        lines[i] = '\t'.join(c)
        hit += 1
assert hit == 5, hit
save('ActvScore__ActvScoreGroup.tsv', lines, nl)
print('ok rows', len(new_rows), [r[0] for r in new_rows])
