# -*- coding: utf-8 -*-
r"""黑五动态表情 第二批（P2 克里斯塔尔 / P3 爱莉希雅）落库，由 land_bf_emotes.py 改出（照万圣露娜 858bdba94f0 + 95a16c2e532 的做法）：
client：Res/UI/Gif/Bf*01.bytes + Spirits/Emoticons/Icon/icon_global_Bf*01.png，DK 双写 Display/Path_Emoticons（Path 按字母序同位插 keys/values）。
配置：Emoticons 277/278、Item 15492/15493、Reward 新组 63467/63468（行 16190234-237），
黑五大富翁通行证 P2 17701 / P3 17801 的 SuperReward 改指新组（原借万圣 63462/63463）；Text 16 语。
素材 = KB\产出-本地化与美术\X3\黑五动态表情_20261019\。用法: python land_bf_emotes_p2p3.py
"""
import io, os, re, uuid, shutil, subprocess, sys, csv
sys.stdout.reconfigure(encoding="utf-8"); csv.field_size_limit(10**9)
WT = 'C:/x3-wt-bf202611/'; CL = WT + 'client/Assets/'; TSV = WT + 'gdconfig/tsv/'
A = 'C:/ADHD_agent/KB/产出-本地化与美术/X3/黑五动态表情_20261019/'
# (资源名, Emoticons, Item, 表情名, 英雄, Reward组, 行号×2, BPR 行, 原SuperReward, 16 语名称)
E = [('BfCrystal01', '277', '15492', '推眼镜', '克里斯塔尔', '63467', ('16190234', '16190235'), '17701', '63462', 'P2克里斯塔尔',
      dict(en='Push Glasses', sp='Ajustar Gafas', fr='Remonter ses Lunettes', id='Benerin Kacamata', de='Brille Hochschieben', kr='안경 올리기', zh='推眼鏡',
           ru='Поправить очки', ua='Поправити окуляри', jp='メガネクイッ', it='Sistemare gli Occhiali', pl='Poprawianie Okularów', po='Ajeitar os Óculos',
           tr='Gözlük Düzeltme', th='ดันแว่น')),
     ('BfElysia01', '278', '15493', '送你秋天', '爱莉希雅', '63468', ('16190236', '16190237'), '17801', '63463', 'P3爱莉希雅',
      dict(en='Autumn for You', sp='Otoño para Ti', fr="L'Automne pour Toi", id='Musim Gugur untukmu', de='Herbst für Dich', kr='가을을 너에게', zh='送你秋天',
           ru='Осень для тебя', ua='Осінь для тебе', jp='秋をあなたに', it='Autunno per Te', pl='Jesień dla Ciebie', po='Outono para Você',
           tr='Sana Sonbahar', th='ส่งฤดูใบไม้ร่วงให้คุณ'))]
LUNA = dict(en='Blow a Kiss', sp='Beso Volado', fr='Bisou Volant', id='Kiss Jauh', de='Luftkuss', kr='손키스', zh='飛吻', ru='Воздушный поцелуй',
            ua='Повітряний поцілунок', jp='投げキッス', it='Bacio Volante', pl='Całus', po='Beijo no Ar', tr='Öpücük', th='ส่งจูบ')
OBTAIN = ['黑五节活动获取', 'From Black Friday events', 'Disponible en eventos del Black Friday', "Obtenu lors des événements du Black Friday",
          'Didapat dari acara Black Friday', 'Aus Black-Friday-Events', '블랙 프라이데이 이벤트에서 획득', '黑五節活動獲取',
          'Награда за события Чёрной пятницы', "Нагорода за події Чорної п'ятниці", 'ブラックフライデーイベントで入手',
          'Ottenibile negli eventi del Black Friday', 'Z wydarzeń Black Friday', 'Obtido em eventos da Black Friday',
          'Kara Cuma etkinliklerinden', 'ได้รับจากกิจกรรมแบล็กฟรายเดย์']
LANGS = ['en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']

# ---------- client ----------
allg = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-o', '^guid: [0-9a-f]*', 'origin/dev_festival', '--', 'client/Assets'],
                      capture_output=True, text=True).stdout
used = set(x.split()[-1] for x in allg.split('\n') if x)
def ng():
    while True:
        g = uuid.uuid4().hex
        if g not in used: used.add(g); return g
GIF = CL + 'Res/UI/Gif/'; ICO = CL + 'Res/UI/Spirits/Emoticons/Icon/'
mb = io.open(GIF + 'HwLuna01.bytes.meta', encoding='utf-8').read(); mi = io.open(ICO + 'icon_global_HwLuna01.png.meta', encoding='utf-8').read()
disp, newk = [], []
for res, *_ in E:
    for dst, src, tpl, key, obj in [(GIF + res + '.bytes', A + res + '.bytes', mb, res, f'Assets/Res/UI/Gif/{res}.bytes'),
                                     (ICO + f'icon_global_{res}.png', A + f'icon_global_{res}.png', mi, f'icon_global_{res}',
                                      f'Assets/Res/UI/Spirits/Emoticons/Icon/icon_global_{res}.png')]:
        assert not os.path.exists(dst), dst
        shutil.copyfile(src, dst); g = ng()
        m = re.sub(r'^guid: [0-9a-f]+', 'guid: ' + g, tpl, count=1, flags=re.M)
        m = re.sub(r'spriteID: [0-9a-f]+', lambda _: 'spriteID: ' + uuid.uuid4().hex, m)
        io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(m)
        disp.append(f'  - key: {key}\n    type: Emoticons\n    desc: \n    guid: {g}\n    exportCode: 0\n'); newk.append(('DK_' + key, obj))
p = CL + 'Editor/Config/DisplayKey/Display_Emoticons.asset'; s = io.open(p, encoding='utf-8', newline='').read()
assert s.endswith('\n'); io.open(p, 'w', encoding='utf-8', newline='').write(s + ''.join(disp))
p = CL + 'Res/Config/DisplayKey/Path_Emoticons.asset'; s = io.open(p, encoding='utf-8', newline='').read()
for k, obj in newk:
    keys = re.findall(r'^    - (DK_\S+)$', s, re.M); assert k not in keys
    nxt = next(x for x in keys if x.lower() > k.lower())
    s = s.replace(f'    - {nxt}\n', f'    - {k}\n    - {nxt}\n', 1)
    s = s.replace(f'    - key: {nxt}\n', f'    - key: {k}\n      objPath: {obj}\n    - key: {nxt}\n', 1)
ks = re.findall(r'^    - (DK_\S+)$', s, re.M); vs = re.findall(r'^    - key: (DK_\S+)$', s, re.M); assert ks == vs, 'Path keys/values 错位'
io.open(p, 'w', encoding='utf-8', newline='').write(s)

# ---------- 配置 ----------
def rd(name):
    raw = io.open(TSV + name + '.tsv', encoding='utf-8', newline='').read(); L = raw.split('\n')
    R = list(csv.reader(io.StringIO(raw, newline=''), delimiter='\t')); hi = next(i for i in range(12) if R[i] and R[i][0] in ('ID', 'Id', 'optional'))
    return raw, L, R[hi]
def wr(name, L): io.open(TSV + name + '.tsv', 'w', encoding='utf-8', newline='').write('\n'.join(L))
def insert_after(L, anchor_id, rows):
    i = max(k for k, l in enumerate(L) if l.split('\t', 1)[0] == anchor_id); L[i + 1:i + 1] = rows
def find(L, id_): return next(l.split('\t') for l in L if l.split('\t', 1)[0] == id_)
# Emoticons
raw, L, cols = rd('Emoticons__Emoticons'); rows = []
for res, eid, item, nm, hero, rg, rids, bpr, old, tag, tr in E:
    c = find(L, '274'); c[0] = eid; c[cols.index('Res')] = 'DK_' + res; c[cols.index('Name')] = f'[{nm}]'; c[cols.index('列1')] = hero
    c[cols.index('备注')] = f'黑五-大富翁通行证{tag}至尊轨Lv1投放(Item{item}解锁)'; rows.append('\t'.join(c))
insert_after(L, '276', rows); wr('Emoticons__Emoticons', L)
# Item
raw, L, cols = rd('Item__Item'); rows = []
for res, eid, item, nm, hero, rg, rids, bpr, old, tag, tr in E:
    c = find(L, '15489'); c[0] = item; c[cols.index('Name')] = f'{nm}（表情）'; c[2] = f'聊天表情-26黑五-{hero}'
    c[cols.index('Desc')] = f'使用后可获得聊天表情-{nm}。'; c[cols.index('UseParameter')] = eid
    c[c.index('万圣活动获取')] = '黑五节活动获取'; c[c.index('DK_icon_global_HwLuna01')] = f'DK_icon_global_{res}'; rows.append('\t'.join(c))
insert_after(L, '15491', rows); wr('Item__Item', L)
# Reward：新组照万圣 63464 两行（罗盘×7 + 表情）
raw, L, cols = rd('Reward__Reward'); src = [l.split('\t') for l in L if l.split('\t')[1:2] == ['63464']]; assert len(src) == 2
rows = []
for res, eid, item, nm, hero, rg, rids, bpr, old, tag, tr in E:
    for r, rid in zip(src, rids):
        c = list(r); c[0] = rid; c[1] = rg; c[-1] = rid
        if c[3] == '15488': c[3] = item; c[4] = f'{nm}（表情）'
        c[c.index('26万圣-大富翁通行证P4阿迪娜-Lv1至尊')] = f'26黑五-大富翁通行证{tag}-Lv1至尊'; rows.append('\t'.join(c))
insert_after(L, '16190233', rows); wr('Reward__Reward', L)
# 通行证 Lv1 至尊轨
raw, L, cols = rd('ActvBattlePassScore__BattlePassScoreReward'); j = cols.index('SuperReward')
for res, eid, item, nm, hero, rg, rids, bpr, old, tag, tr in E:
    k = next(i for i, l in enumerate(L) if l.split('\t', 1)[0] == bpr); c = L[k].split('\t'); assert c[j] == old, (bpr, c[j]); c[j] = rg; L[k] = '\t'.join(c)
wr('ActvBattlePassScore__BattlePassScoreReward', L)
# Text 16 语（名称 / 道具名 / 道具描述照露娜行替换名字；获取途径新行）
raw, L, cols = rd('i18n/Text__Text'); rows = []
def swap(line, tr, cn):
    c = line.split('\t'); c[3] = c[3].replace('飞吻', cn)
    for lg in LANGS:
        j = cols.index(lg); assert LUNA[lg] in c[j], (lg, c[j]); c[j] = c[j].replace(LUNA[lg], tr[lg])
    return c
for res, eid, item, nm, hero, rg, rids, bpr, old, tag, tr in E:
    for src_key, new_key in [('TXT_Emoticons_Name_274', f'TXT_Emoticons_Name_{eid}'), ('TXT_Item_Name_15489', f'TXT_Item_Name_{item}'),
                             ('TXT_Item_Desc_15489', f'TXT_Item_Desc_{item}')]:
        c = swap(next(l for l in L if l.split('\t', 1)[0] == src_key), tr, nm); c[0] = new_key; rows.append('\t'.join(c))
c = next(l for l in L if l.split('\t', 1)[0] == 'TXT_Item_Name_15489').split('\t')
c = c[:3] + OBTAIN + c[3 + len(OBTAIN):]; c[0] = '|'.join(f'TXT_Item_ObtainTips_{e[2]}' for e in E); rows.append('\t'.join(c))
insert_after(L, 'TXT_Item_Desc_15489', rows); wr('i18n/Text__Text', L)
print('ok: client 4 DK + Emoticons 2 + Item 2 + Reward 4 + BPR 2 + Text', len(rows))
