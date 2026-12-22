# -*- coding: utf-8 -*-
"""公会远航赛 奖励 v03（2026-10-19 用户定）：联盟总动员宝箱 ×5 + 个人榜名次奖改「传奇信物 + 宝箱」+ 前三名铭牌「远航之星」
+ 公会累计档穿插宝箱 + 去掉个人功勋节点（功勋只点亮军衔图标，铭牌和功勋是两件事）。
用法：python gen_chest_rewards_v03.py <x3仓 gdconfig/tsv 目录>   （幂等：先删本脚本的号/行再重写）

写什么：
- Item：1291~1295 远航宝箱（青铜/白银/黄金/史诗/传说，Type9 随机宝箱=开 Reward 937201~937205 按权重抽 1 样）
        82037 铭牌道具「远航之星（14天）」（UseEffect18 `126|1209600`）
- PlayerTitle：126「远航之星」（铭牌 Category=2，无 BUFF）
- Reward：
  · 937201~937205 宝箱内容（DropType=2 按权重抽一样，DropPara=权重×100）
  · 936101~936125 个人榜名次奖（5 段位 × 5 档）= 万能传奇信物 + 本段位宝箱 ×(3/2/2/1/1) + 前三名(1、2~3 档)铭牌 82037
  · 公会累计档 937004/937008/937011/937013/937014/937015/937016 换成宝箱（17 档保留传奇信物）
  行号 16109601 起（10-19 在 dev/df/qa 查空）
- SpecialRewardSettlement 9361~9365：名次段改 1 / 2~3 / 4~10 / 11~20 / 21~50
- ActvGuildRegattaNode：删 Owner=1 个人功勋节点（原发 5 个军衔铭牌 82031~82035；铭牌/称号本体留表不删，只是不再投放）
- i18n：宝箱名 5 行新译；宝箱描述并进 TXT_Item_Desc_1241 行；铭牌名/获取途径新译，铭牌道具描述并进 82031 行，14d 标签并进 80131 行

⚠️ gen_rewards_config_v02.py 会重写 937001~937017 / Node —— 重跑 v02 后必须再跑本脚本。
期望值/定量的来源 = 用户对话 10-19（传说第 1 名≈$20、青铜第 1 名≈$8；单价表 x3_pack_rate_compare.py UNIT），算法见 chest_ev 记录。
"""
import io
import os
import sys

ROW0 = 16109601
CHEST_ITEMS = [1291, 1292, 1293, 1294, 1295]
CHEST_GROUPS = [937201, 937202, 937203, 937204, 937205]
LEAGUE_CN = ['青铜', '白银', '黄金', '史诗', '传说']
CHEST_BG = ['DK_Bg_CM_Item1', 'DK_Bg_CM_Item2', 'DK_Bg_CM_Item3', 'DK_Bg_CM_Item4', 'DK_Bg_CM_Item5']
STAR_TITLE, STAR_ITEM, DUR = 126, 82037, 1209600
TOKEN, PLATE = 52003, STAR_ITEM

# 物品 → 名（Reward 表 列1 只是备注，取 Item 表名）
NAMES = {55100: '高级木板', 55101: '神秘金属', 160302: 'Ⅱ阶船只装备蓝图', 160303: 'Ⅲ阶船只装备蓝图', 160304: 'Ⅳ阶船只装备蓝图',
         1008: '冒险阅历', 1142: '驯养经验', 11004: '1小时通用加速', 7001: '英雄美酒', 19003: '传奇技能书', 52003: '万能传奇信物',
         165905: '英雄装备材料袋', 1143: '渊海秘币', 82037: '远航之星（14天）'}
NAMES.update({iid: f'{LEAGUE_CN[i]}远航宝箱' for i, iid in enumerate(CHEST_ITEMS)})

# 宝箱内容：(道具, 数量, 权重)，每箱权重合计 100；同箱普通选项单抽价值摊平，蓝图当低权重大奖
CHESTS = [
    [(55100, 2, 20), (55101, 1, 15), (1008, 21000, 20), (1142, 21000, 15), (11004, 1, 17), (7001, 1, 10), (160302, 1, 3)],
    [(55100, 3, 18), (55101, 2, 15), (1008, 34000, 15), (1142, 34000, 15), (11004, 1, 15), (7001, 1, 16), (160302, 1, 5), (160303, 1, 1)],
    [(55100, 5, 15), (55101, 2, 15), (1008, 48000, 12), (1142, 48000, 12), (11004, 2, 14), (7001, 1, 12), (19003, 3, 12), (160302, 1, 6), (160303, 1, 2)],
    [(55100, 6, 14), (55101, 3, 15), (19003, 4, 12), (7001, 2, 11), (165905, 11, 9), (1142, 63000, 10), (11004, 2, 15), (1143, 2, 5), (160302, 1, 6), (160303, 1, 3)],
    [(55100, 5, 12), (55101, 3, 12), (52003, 2, 12), (19003, 3, 12), (7001, 2, 11), (165905, 9, 8), (1142, 51000, 8), (11004, 2, 12), (1143, 2, 8), (160303, 1, 4), (160304, 1, 1)],
]
TIERS = [(1, 1), (2, 3), (4, 10), (11, 20), (21, 50)]
TOKENS = [[2, 0, 0, 0, 0], [2, 1, 0, 0, 0], [2, 1, 1, 0, 0], [2, 2, 1, 1, 0], [3, 2, 2, 1, 1]]
NCHEST = [5, 4, 3, 2, 1]  # 10-20 拉开名次梯度（原 3/2/2/1/1），见 gen_rank_ladder_v10.py
LADDER_SWAP = {937004: [(1291, 1)], 937008: [(1291, 1)], 937011: [(1292, 1), (1142, 19000)], 937013: [(1292, 2)],
               937014: [(1293, 1)], 937015: [(1294, 1)], 937016: [(1295, 1)]}

L16 = lambda *a: list(a)  # noqa: E731  16 语：cn en sp fr id de kr zh ru ua jp it pl po tr th
CHEST_NAME_TXT = [
    L16('青铜远航宝箱', 'Bronze Regatta Chest', 'Cofre de Regata de Bronce', 'Coffre de Régate Bronze', 'Peti Regata Perunggu', 'Bronze-Regattatruhe',
        '청동 원항 상자', '青銅遠航寶箱', 'Бронзовый сундук регаты', 'Бронзова скриня регати', 'ブロンズ遠航宝箱', 'Forziere della Regata Bronzo',
        'Brązowa Skrzynia Regat', 'Baú da Regata de Bronze', 'Bronz Regata Sandığı', 'หีบแข่งเรือบรอนซ์'),
    L16('白银远航宝箱', 'Silver Regatta Chest', 'Cofre de Regata de Plata', 'Coffre de Régate Argent', 'Peti Regata Perak', 'Silber-Regattatruhe',
        '백은 원항 상자', '白銀遠航寶箱', 'Серебряный сундук регаты', 'Срібна скриня регати', 'シルバー遠航宝箱', 'Forziere della Regata Argento',
        'Srebrna Skrzynia Regat', 'Baú da Regata de Prata', 'Gümüş Regata Sandığı', 'หีบแข่งเรือเงิน'),
    L16('黄金远航宝箱', 'Gold Regatta Chest', 'Cofre de Regata de Oro', 'Coffre de Régate Or', 'Peti Regata Emas', 'Gold-Regattatruhe',
        '황금 원항 상자', '黃金遠航寶箱', 'Золотой сундук регаты', 'Золота скриня регати', 'ゴールド遠航宝箱', 'Forziere della Regata Oro',
        'Złota Skrzynia Regat', 'Baú da Regata de Ouro', 'Altın Regata Sandığı', 'หีบแข่งเรือทอง'),
    L16('史诗远航宝箱', 'Epic Regatta Chest', 'Cofre de Regata Épico', 'Coffre de Régate Épique', 'Peti Regata Epik', 'Epische Regattatruhe',
        '에픽 원항 상자', '史詩遠航寶箱', 'Эпический сундук регаты', 'Епічна скриня регати', 'エピック遠航宝箱', 'Forziere della Regata Epico',
        'Epicka Skrzynia Regat', 'Baú da Regata Épico', 'Epik Regata Sandığı', 'หีบแข่งเรืออีพิค'),
    L16('传说远航宝箱', 'Legend Regatta Chest', 'Cofre de Regata Legendario', 'Coffre de Régate Légendaire', 'Peti Regata Legenda', 'Legendäre Regattatruhe',
        '전설 원항 상자', '傳說遠航寶箱', 'Легендарный сундук регаты', 'Легендарна скриня регати', 'レジェンド遠航宝箱', 'Forziere della Regata Leggendario',
        'Legendarna Skrzynia Regat', 'Baú da Regata Lendário', 'Efsanevi Regata Sandığı', 'หีบแข่งเรือตำนาน'),
]
STAR_NAME = L16('远航之星', 'Voyage Star', 'Estrella de Travesía', 'Étoile de Voyage', 'Bintang Pelayaran', 'Reisestern', '원항의 별', '遠航之星',
                'Звезда плавания', 'Зірка плавання', '遠航の星', 'Stella di Traversata', 'Gwiazda Rejsu', 'Estrela de Viagem', 'Sefer Yıldızı',
                'ดาวแห่งการเดินเรือ')
DAYS = ['（14天）', ' (14d)', ' (14d)', ' (14j)', ' (14 hari)', ' (14Tg)', '(14일)', '（14天）', ' (14д)', ' (14д)',
        '（14日）', ' (14g)', ' (14d)', ' (14d)', ' (14g)', ' (14 วัน)']
STAR_OBTAIN = L16('公会远航赛个人排行榜前3名获取', 'Top 3 in the Guild Regatta personal ranking',
                  'Top 3 del ranking individual de la Regata de Gremios', 'Top 3 du classement individuel de la Régate de Guilde',
                  '3 besar peringkat pribadi Regata Guild', 'Top 3 der Einzelrangliste der Gildenregatta', '길드 원항 레이스 개인 랭킹 3위 이내 획득',
                  '公會遠航賽個人排行榜前3名獲取', 'Топ-3 личного рейтинга Регаты гильдий', 'Топ-3 особистого рейтингу Регати гільдій',
                  'ギルド遠航レース個人ランキング上位3位で獲得', 'Top 3 nella classifica individuale della Regata di Gilda',
                  'Top 3 w rankingu indywidualnym Regat Gildii', 'Top 3 no ranking individual da Regata de Guildas',
                  'Lonca Regatası bireysel sıralamasında ilk 3', 'ติด 3 อันดับแรกของอันดับส่วนตัวการแข่งเรือกิลด์')


def rd(path):
    data = io.open(path, encoding='utf-8', newline='').read()
    return data, ('\r\n' if '\r\n' in data else '\n')


def wr(path, lines, nl):
    io.open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))


def header(lines):
    return next(l for l in lines if l.split('\t', 1)[0] == 'ID').split('\t')


def upsert(path, ids, new_rows):
    data, nl = rd(path)
    lines = [l for l in data.split(nl) if l.split('\t', 1)[0] not in ids]
    last = max(i for i, l in enumerate(lines) if l.strip())
    lines[last + 1:last + 1] = new_rows
    wr(path, lines, nl)


def items(tsv):
    p = os.path.join(tsv, 'Item__Item.tsv')
    data, nl = rd(p)
    lines = data.split(nl)
    h = header(lines)
    ix = {k: h.index(k) for k in ('Name', 'Desc', 'Type', 'UseType', 'UseEffect', 'UseParameter', 'ObtainTips', 'DK_Icon',
                                  'DK_Background', 'Subtitle', 'Order')}
    n = len(h)
    rows = []
    for i, iid in enumerate(CHEST_ITEMS):
        c = [''] * n
        c[0] = str(iid)
        for k, v in (('Name', NAMES[iid]), ('Desc', '使用后，可随机获得以下奖励中的一件。'), ('Type', '9'), ('UseType', '3'), ('UseEffect', '2'),
                     ('UseParameter', str(CHEST_GROUPS[i])), ('DK_Icon', f'DK_icon_global_regatta_chest_{i + 1}'), ('DK_Background', CHEST_BG[i]),
                     ('Order', '999')):
            c[ix[k]] = v
        c[2] = '公会远航赛-名次奖/公会档'
        rows.append('\t'.join(c))
    c = [''] * n
    c[0] = str(STAR_ITEM)
    for k, v in (('Name', NAMES[STAR_ITEM]), ('Desc', '使用后可获得公会远航赛头衔，有效期14天。可在装扮界面佩戴！'), ('Type', '9'), ('UseType', '1'),
                 ('UseEffect', '18'), ('UseParameter', f'{STAR_TITLE}|{DUR}'), ('ObtainTips', STAR_OBTAIN[0]),
                 ('DK_Icon', 'DK_icon_global_regattatitle_star'), ('DK_Background', 'DK_Bg_CM_Item5'), ('Subtitle', '14d'), ('Order', '9999')):
        c[ix[k]] = v
    c[2] = '玩家头衔-公会远航赛'
    rows.append('\t'.join(c))
    upsert(p, {str(x) for x in CHEST_ITEMS + [STAR_ITEM]}, rows)


def title(tsv):
    upsert(os.path.join(tsv, 'PlayerTitle__PlayerTitle.tsv'), {str(STAR_TITLE)},
           ['\t'.join([str(STAR_TITLE), STAR_NAME[0], 'DK_img_Activity_regatta_title_star', '', '100|1000', STAR_OBTAIN[0],
                       'DK_icon_global_regattatitle_star', '4', '18', '2', '0'])])


def rewards(tsv):
    p = os.path.join(tsv, 'Reward__Reward.tsv')
    data, nl = rd(p)
    lines = data.split(nl)
    def is_blk(l):  # 远航赛 Reward 行号块 16109xxx（第一版 16109001 本身属名次奖组，会被本脚本删，不能当模板）
        return l[:5] == '16109' and l.split('\t', 1)[0].isdigit()

    tpl = next(l for l in lines if is_blk(l)).split('\t')
    rank_groups = [936100 + i for i in range(1, 26)]
    mine = set(CHEST_GROUPS) | set(rank_groups) | set(LADDER_SWAP)

    def gid_of(l):
        h = l.split('\t', 2)
        return int(h[1]) if len(h) > 2 and h[1].isdigit() else 0

    lines = [l for l in lines if gid_of(l) not in mine and not (l.split('\t', 1)[0].isdigit() and ROW0 <= int(l.split('\t', 1)[0]) < ROW0 + 400)]
    new, rid = [], ROW0

    def row(gid, item, n, remark, weight=None):
        nonlocal rid
        r = list(tpl)
        r[0], r[1], r[3], r[4], r[5], r[11], r[-1] = str(rid), str(gid), str(item), NAMES[item], str(n), remark, str(rid)
        r[7], r[8] = ('2', str(weight * 100)) if weight is not None else ('1', '10000')  # 2=按权重抽一样 / 1=必得
        new.append('\t'.join(r))
        rid += 1

    for i, (gid, pool) in enumerate(zip(CHEST_GROUPS, CHESTS)):
        assert sum(w for *_, w in pool) == 100, gid
        for item, n, w in pool:
            row(gid, item, n, f'公会远航赛 {LEAGUE_CN[i]}远航宝箱 权重{w}', w)
    for L in range(5):
        for t, (b, e) in enumerate(TIERS):
            gid = 936100 + L * 5 + t + 1
            tag = f'公会远航赛 名次奖 {LEAGUE_CN[L]} 个人榜(公会内) {b}~{e}' if b != e else f'公会远航赛 名次奖 {LEAGUE_CN[L]} 个人榜(公会内) {b}'
            if TOKENS[L][t]:
                row(gid, TOKEN, TOKENS[L][t], tag)
            row(gid, CHEST_ITEMS[L], NCHEST[t], tag)
            if t <= 1:
                row(gid, PLATE, 1, tag + ' 前三铭牌')
    for gid, cell in LADDER_SWAP.items():
        for item, n in cell:
            row(gid, item, n, f'公会远航赛 公会档 {gid - 937000}')
    at = max(i for i, l in enumerate(lines) if is_blk(l)) + 1
    lines[at:at] = new
    wr(p, lines, nl)
    print(f'Reward: {len(new)} 行 {ROW0}~{rid - 1}')


def srs(tsv):
    p = os.path.join(tsv, 'Rank__SpecialRewardSettlement.tsv')
    data, nl = rd(p)
    out = []
    for l in data.split(nl):
        f = l.split('\t')
        if len(f) > 4 and f[1] in ('9361', '9362', '9363', '9364', '9365') and f[0].isdigit():
            t = int(f[0]) % 100 - 1
            f[2], f[3] = str(TIERS[t][0]), str(TIERS[t][1])
            l = '\t'.join(f)
        out.append(l)
    wr(p, out, nl)


def nodes(tsv):
    p = os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaNode.tsv')
    data, nl = rd(p)
    out, gone = [], 0
    for l in data.split(nl):
        f = l.split('\t')
        if len(f) > 5 and f[0].isdigit() and f[1] in ('9321', '9322', '9323', '9324', '9325') and f[2] == '1':
            gone += 1
            continue
        out.append(l)
    wr(p, out, nl)
    print('Node 删个人功勋节点', gone)


def texts(tsv):
    p = os.path.join(tsv, 'i18n', 'Text__Text.tsv')
    data, nl = rd(p)
    lines = data.split(nl)
    mine = {f'TXT_Item_{f}_{i}' for i in CHEST_ITEMS + [STAR_ITEM] for f in ('Name', 'Desc', 'ObtainTips', 'Subtitle')} \
        | {f'TXT_PlayerTitle_Name_{STAR_TITLE}', f'TXT_PlayerTitle_ObtainDesc_{STAR_TITLE}'}
    out = []
    for l in lines:
        c = l.split('\t')
        ks = c[0].split('|')
        if any(k in mine for k in ks):
            ks = [k for k in ks if k not in mine]
            if not ks:
                continue
            c[0] = '|'.join(ks)
            l = '\t'.join(c)
        out.append(l)
    lines = out

    def add_keys(anchor, keys):
        for i, l in enumerate(lines):
            c = l.split('\t')
            if anchor in c[0].split('|'):
                c[0] = c[0] + '|' + '|'.join(keys)
                lines[i] = '\t'.join(c)
                return
        raise SystemExit('anchor not found: ' + anchor)

    add_keys('TXT_Item_Desc_1241', [f'TXT_Item_Desc_{i}' for i in CHEST_ITEMS])
    add_keys('TXT_Item_Desc_82031', [f'TXT_Item_Desc_{STAR_ITEM}'])
    add_keys('TXT_Item_Subtitle_80131', [f'TXT_Item_Subtitle_{STAR_ITEM}'])
    width = len(next(l for l in lines if l.startswith('TXT_GuildRegatta_League_1')).split('\t'))

    def row(keys, langs):
        assert len(langs) == 16 and all(x.strip() for x in langs), keys
        return '\t'.join((['|'.join(keys), 'AI', ''] + langs + [''] * width)[:width])

    new = [row([f'TXT_Item_Name_{iid}'], CHEST_NAME_TXT[i]) for i, iid in enumerate(CHEST_ITEMS)]
    new.append(row([f'TXT_PlayerTitle_Name_{STAR_TITLE}'], STAR_NAME))
    new.append(row([f'TXT_Item_Name_{STAR_ITEM}'], [a + d for a, d in zip(STAR_NAME, DAYS)]))
    new.append(row([f'TXT_Item_ObtainTips_{STAR_ITEM}', f'TXT_PlayerTitle_ObtainDesc_{STAR_TITLE}'], STAR_OBTAIN))
    last = max(i for i, l in enumerate(lines) if l.strip())
    lines[last + 1:last + 1] = new
    wr(p, lines, nl)
    print('Text 新行', len(new))


def main(tsv):
    items(tsv)
    title(tsv)
    rewards(tsv)
    srs(tsv)
    nodes(tsv)
    texts(tsv)
    print('done')


if __name__ == '__main__':
    main(sys.argv[1])
