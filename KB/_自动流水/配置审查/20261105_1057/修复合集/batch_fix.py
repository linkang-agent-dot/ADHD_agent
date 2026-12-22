# -*- coding: utf-8 -*-
"""本周配置审查（20261105_1057）修复合集：在指定 worktree 上按条目改 tsv，每处先断言旧值。
python batch_fix.py <wt> <items,逗号分隔|all>
条目 ID 对应 审查报告.md 的编号；改动只写物理行，不经 csv.writer 回写（防裸引号被重转义）。
"""
import sys, io, os

WT = sys.argv[1]
ITEMS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['all']
T = lambda t: os.path.join(WT, 'gdconfig', 'tsv', t)
LOG = []


class Tab:
    def __init__(self, rel):
        self.p = T(rel); self.lines = open(self.p, 'rb').read().decode('utf-8').split('\n'); self.dirty = False

    def find(self, key, col=0):
        hit = [i for i, l in enumerate(self.lines) if l.split('\t')[col] == key] if col == 0 else \
              [i for i, l in enumerate(self.lines) if len(l.split('\t')) > col and l.split('\t')[col] == key]
        assert len(hit) == 1, (self.p, key, len(hit))
        return hit[0]

    def setf(self, key, col, old, new, kcol=0):
        i = self.find(key, kcol); f = self.lines[i].split('\t')
        assert f[col] == old, (self.p, key, col, f[col], old)
        f[col] = new; self.lines[i] = '\t'.join(f); self.dirty = True
        LOG.append(f'{os.path.basename(self.p)} {key} [{col}] {old!r} -> {new!r}')

    def delrow(self, key):
        i = self.find(key); LOG.append(f'{os.path.basename(self.p)} 删行 {self.lines[i][:60]}'); del self.lines[i]; self.dirty = True

    def clone(self, src, new, after, sets):
        assert not [l for l in self.lines if l.split('\t')[0] == new], ('id used', new)
        f = self.lines[self.find(src)].split('\t')
        for c, v in sets.items():
            f[c] = v
        f[0] = new
        self.lines.insert(self.find(after) + 1, '\t'.join(f)); self.dirty = True
        LOG.append(f'{os.path.basename(self.p)} 新行 {new}（克隆 {src}）{sets}')

    def save(self):
        if self.dirty:
            open(self.p, 'wb').write('\n'.join(self.lines).encode('utf-8'))


class Text(Tab):
    def find_key(self, key):
        hit = [i for i, l in enumerate(self.lines) if key in l.split('\t', 1)[0].split('|')]
        assert len(hit) == 1, (key, len(hit))
        return hit[0]

    def add_alias(self, existing, newkey):
        assert not [l for l in self.lines if newkey in l.split('\t', 1)[0].split('|')], ('key used', newkey)
        i = self.find_key(existing); f = self.lines[i].split('\t'); f[0] = f[0] + '|' + newkey
        self.lines[i] = '\t'.join(f); self.dirty = True; LOG.append(f'Text 复用 {existing} 的译文给 {newkey}')

    def set_lang(self, key, idx, old, new):
        i = self.find_key(key); f = self.lines[i].split('\t')
        assert f[idx] == old, (key, idx, f[idx], old)
        f[idx] = new; self.lines[i] = '\t'.join(f); self.dirty = True

    def replace_in(self, key, idx, a, b, n):
        i = self.find_key(key); f = self.lines[i].split('\t')
        assert f[idx].count(a) == n, (key, a, f[idx].count(a), n)
        f[idx] = f[idx].replace(a, b); self.lines[i] = '\t'.join(f); self.dirty = True
        LOG.append(f'Text {key} 列{idx} {a}->{b} x{n}')


def on(x):
    return 'all' in ITEMS or x in ITEMS


tabs = {}
def tab(rel, cls=Tab):
    if rel not in tabs:
        tabs[rel] = cls(rel)
    return tabs[rel]


TEXT = 'i18n/Text__Text.tsv'

# #1 黑五罗盘累充 629 多出的 4 档（已挪到 633，被 dev→df 合并带回；dev 已由 !5128 删）
if on('1'):
    for k in ('62911', '62912', '62913', '62914'):
        tab('ActvTask__ActvTask.tsv').delrow(k)

# #2 艾琳娜会所互动（HCI 行 47，英雄 1047）耳语/亲昵解锁道具 0 → 1230（同类：42 夜玫瑰、44 星璃 = 1230/1230）
if on('2'):
    t = tab('HeroClubInteract__HeroClubInteract.tsv')
    t.setf('47', 22, '0', '1230'); t.setf('47', 23, '0', '1230')

# #3 黑五皮 ShowReq 去掉「预购 106911 开启」，改回上线态（照 104202：只判等级≥10；6934cde1f74 注明上线时改回）
LV10 = '"{""Op"":""ge"",""Typ"":""player_level"",""Val"":10}"'
OLD3 = '"{""Op"":""and"",""Args"":[{""Op"":""ge"",""Typ"":""player_level"",""Val"":10},{""Op"":""eq"",""Typ"":""actvstart"",""Id"":106911,""Val"":1}]}"'
if on('3'):
    for k in ('104702', '104403', '104004'):
        tab('Hero__HeroSkin.tsv').setf(k, 21, OLD3, LV10)

# #6 前往获取
if on('6'):
    io_ = tab('ItemObtain__ItemObtain.tsv'); it = tab('Item__Item.tsv'); tx = tab(TEXT, Text)
    io_.clone('101137', '101914', '101137', {1: '26黑五-黑五珍宝集市(万能互动信物)', 5: '101357', 6: 'DK_img_Activity_bf_icon_6', 7: '黑五珍宝集市'})
    io_.clone('101914', '101915', '101914', {1: '26黑五-黑五福箱(月下猎手)', 5: '101047', 6: 'DK_img_Activity_bf_box_elina_icon', 7: '黑五福箱'})
    io_.clone('101915', '101916', '101915', {1: '26黑五-巡航珍宝集市P2(魅影魔术师·琥珀返场)', 5: '101359', 6: 'DK_img_Activity_bf_icon_6', 7: '巡航珍宝集市'})
    tx.add_alias('TXT_ActvOnline_ActvName_101357', 'TXT_ItemObtain_ObtainName_101914')
    tx.add_alias('TXT_ActvOnline_ActvName_101047', 'TXT_ItemObtain_ObtainName_101915')
    tx.add_alias('TXT_ActvOnline_ActvName_101359', 'TXT_ItemObtain_ObtainName_101916')
    for k in ('101914', '101915', '101916'):
        tx.add_alias('TXT_ItemObtain_ObtainDesc_100597', 'TXT_ItemObtain_ObtainDesc_' + k)
    it.setf('1230', 10, '101132', '101914')
    it.setf('5304702', 10, '', '101915')
    it.setf('5300901', 10, '100365', '101916')
    it.setf('5300901', 11, '通过马戏福箱活动可获得', '通过活动获取')
    tx.add_alias('TXT_ItemObtain_ObtainDesc_100597', 'TXT_Item_ObtainTips_5300901')

# #7 103911 描述补「$4.99 及以上」（门槛=ActvKvkTask 112 价位档 105，与 103912 同）；句式取 103912，道具名取 103911 原译名
R7 = [('黑五钥匙', '航海罗盘'), ('Black Friday Key', 'Navigator’s Compass'), ('Llave del Black Friday', 'Brújula de navegación'),
      ('Clé du Black Friday', 'Boussole de navigation'), ('Kunci Black Friday', 'Kompas Navigasi'), ('Black-Friday-Schlüssel', 'Navigationskompass'),
      ('블랙 프라이데이 열쇠', '항해 나침반'), ('黑五鑰匙', '航海羅盤'), ('Ключ Чёрной пятницы', 'Морской компас'),
      ('Ключ Чорної п\'ятниці', 'Морський компас'), ('ブラックフライデーの鍵', '航海の羅針盤'), ('Chiave del Black Friday', 'Bussola del Navigatore'),
      ('Klucz Black Friday', 'Kompas Nawigatora'), ('Chave da Black Friday', 'Bússola Náutica'), ('Kara Cuma Anahtarı', 'Denizcinin Pusulası'),
      ('กุญแจแบล็กฟรายเดย์', 'เข็มทิศนักเดินเรือ')]
if on('7'):
    tx = tab(TEXT, Text)
    src = tx.lines[tx.find_key('TXT_ActvOnline_ActvDesc_103912')].split('\t')
    i = tx.find_key('TXT_ActvOnline_ActvDesc_103911'); f = tx.lines[i].split('\t')
    for n, (a, b) in enumerate(R7):
        col = 3 + n
        assert src[col].count(a) == 1, (col, a)
        new = src[col].replace(a, b)
        assert b in f[col], (col, b, f[col])  # 原 103911 该语言确实用这个译名
        f[col] = new
    tx.lines[i] = '\t'.join(f); tx.dirty = True; LOG.append('Text TXT_ActvOnline_ActvDesc_103911 16 语改为「$4.99 及以上」句式')

# #11 远航赛 109401 日历条背景（照 109301）
if on('11'):
    tab('ActvOnline__ActvOnline.tsv').setf('109401', 30, '', 'DK_img_calendar_arrow_4')

# #12 繁中异体字（zh 列=10）
if on('12'):
    tx = tab(TEXT, Text)
    for key, a, b in (('TXT_ActvOnline_ActvDesc_10071708', '爲', '為'), ('TXT_ActvOnline_ActvDesc_101047', '啓', '啟'),
                      ('TXT_ActvOnline_ActvDesc_102267', '啓', '啟'), ('TXT_ActvOnline_ActvDesc_102815', '着', '著'),
                      ('TXT_RuleTips_Content_16075', '啓', '啟'), ('TXT_RuleTips_Content_16087', '爲', '為')):
        tx.replace_in(key, 10, a, b, 1)

# #10 拜访门头展示 TC1519 与 105609 拜访礼包窗口对齐（排期 11-27~12-03）
if on('10'):
    tab('TimeCycle__TimeCycle.tsv').setf('1519', 5, '2026-11-20 00:00:00', '2026-11-27 00:00:00')
    tab('TimeCycle__TimeCycle.tsv').setf('1519', 1, '活动-26黑五节-门头装扮展示(黑金名品大厦)-2026/11/20 UTC 0点开，持续7天',
                                         '活动-26黑五节-门头装扮展示(黑金名品大厦)-2026/11/27 UTC 0点开，持续7天(对齐105609拜访礼包)')

# R6 P4 巡航集市（11-28~12-03）在挖孔 108502（11-20~26）结束后还卖能量铲 → 整行下架（先例：万圣 !4146 删 135409/135509）
# 用户 11-05 口径：集市那一期窗口「完全落在挖孔 108502 的 11-20~26 内」才保留能量铲；四期集市随宿主大富翁
# P1 11-13~17 / P2 11-18~22 / P3 11-23~27 / P4 11-28~12-03，没有一期完全在内 ⇒ 四行都下架（改动最小，照万圣 !4146 删行）
if on('R6'):
    t = tab('ActvExchange__ActvExchange.tsv')
    for k in ('135809', '135909', '136009', '136109'):
        i = t.find(k); assert t.lines[i].split('\t')[3] == '8501001', t.lines[i]
        t.delrow(k)

# #4 克里斯塔尔 IPO 三款皮 DK_Model 空 → 家具展示台/英雄展示界面/钓鱼木筏英雄消失（FurnitureComp.cs:208 空串不回退）；照同英雄 100804 填本体模型
if on('4'):
    for k in ('100801', '100802', '100803'):
        tab('Hero__HeroSkin.tsv').setf(k, 8, '', 'DK_Role_Gem')

# #8 3735 海妖驯养礼包 106150 只对拥有海妖的玩家开（照 107021~107024 的 OpenReq has_mecha；1104 只是功能开放，挡不住没海妖的）
if on('8'):
    tab('ActvOnline__ActvOnline.tsv').setf('106150', 59, '', '"{""Op"":""ge"",""Typ"":""has_mecha"",""Val"":1}"')

# R4 福箱 101047（11-13~19）结束后仍投钥匙 1242 的三条途径 → 改投航海罗盘 1057（四期大富翁通用；比例照 101051：钥匙:罗盘=2:1）
def reward_swap(rid, seq, old_qty, new_qty, note):
    t = tab('Reward__Reward.tsv'); i = t.find(seq); f = t.lines[i].split('\t')
    assert f[1] == rid and f[3] == '1242' and f[5] == old_qty, f[:8]
    f[3], f[4], f[5] = '1057', note, new_qty; t.lines[i] = '\t'.join(f); t.dirty = True
    LOG.append(f'Reward {rid}（行{seq}）1242x{old_qty} -> 1057x{new_qty}')


def text_copy(dst, src):
    tx = tab(TEXT, Text); a = tx.find_key(dst); b = tx.find_key(src)
    fa, fb = tx.lines[a].split('\t'), tx.lines[b].split('\t')
    assert fa[0] == dst, ('dst 是共享行，不能整行覆盖', fa[0])
    tx.lines[a] = '\t'.join([fa[0]] + fb[1:]); tx.dirty = True; LOG.append(f'Text {dst} 译文改为 {src} 的')


if on('R4'):
    # 抢购 101049（11-21~22）：照 101051 的 211241/211246
    reward_swap('211201', '16133001', '25', '12', '航海罗盘；福箱已结束改投罗盘，同101051：25钥匙->12罗盘')
    reward_swap('211204', '16133010', '500', '250', '航海罗盘；福箱已结束改投罗盘，同101051：500钥匙->250罗盘')
    p = tab('Pack__Pack.tsv')
    p.setf('211201', 35, '黑五钥匙礼包', '航海罗盘礼包'); p.setf('211204', 35, '黑五钥匙豪礼', '航海罗盘豪礼')
    text_copy('TXT_Pack_Name_211201', 'TXT_Pack_Name_211241'); text_copy('TXT_Pack_Name_211204', 'TXT_Pack_Name_211246')
    # 酒馆 10071708（11-13~22）阶段奖 1/2/3/4 把 → 罗盘 1/1/2/2（2:1 向上取整，避免 0）
    for rid, seq, o, n in (('786064', '16121005', '1', '1'), ('786065', '16121006', '2', '1'),
                           ('786066', '16121007', '3', '2'), ('786067', '16121008', '4', '2')):
        reward_swap(rid, seq, o, n, '26黑五节-黑五酒馆阶段奖(福箱D6结束,钥匙改罗盘2:1向上取整)')
    # 拜访 105609（11-27~12-03，整期在福箱后）：阶段奖 5 把→2 罗盘（2:1 向下取整，同101051），每次拜访 1 把→1 罗盘（不能给 0）
    reward_swap('2097', '16151087', '5', '2', '26黑五节-拜访奖励(钥匙改罗盘2:1向下取整)')
    reward_swap('2098', '16151088', '1', '1', '26黑五节-拜访奖励(钥匙改罗盘,每次1个)')

for t in tabs.values():
    t.save()
print('\n'.join(LOG))
