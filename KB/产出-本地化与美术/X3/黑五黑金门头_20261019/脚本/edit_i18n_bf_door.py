"""黑五拜访门头礼包 i18n：以万圣终版（origin/dev_festival）同位行的 16 语译文为底，逐语言把
「南瓜糖果屋 / 万圣邀请函 / 万圣之约 / 万圣活动获取」换成黑五对应词，写进目标工作区 Text 表。校对结果列标 AI。
用法: python edit_i18n_bf_door.py <worktree根>
"""
import io, os, subprocess, sys

WT = sys.argv[1]; F = os.path.join(WT, 'gdconfig', 'tsv', 'i18n', 'Text__Text.tsv')
LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
NEW = {  # 黑五对应词，顺序同 LANGS
 'name': ['黑金名品大厦', 'Black-Gold Boutique', 'Boutique Negro y Oro', 'Boutique Noir et Or', 'Butik Hitam Emas', 'Schwarzgold-Boutique',
          '블랙골드 부티크', '黑金名品大廈', 'Чёрно-золотой бутик', 'Чорно-золотий бутик', 'ブラックゴールド・ブティック', 'Boutique Nero e Oro',
          'Czarno-Złoty Butik', 'Boutique Preto e Ouro', 'Siyah-Altın Butik', 'บูติกดำทอง'],
 'inv': ['黑五邀请函', 'Black Friday Invitation', 'Invitación del Black Friday', 'Invitation du Black Friday', 'Undangan Black Friday',
         'Black-Friday-Einladung', '블랙 프라이데이 초대장', '黑五邀請函', 'Приглашение на Чёрную пятницу', 'Запрошення на Чорну пʼятницю',
         'ブラックフライデー招待状', 'Invito del Black Friday', 'Zaproszenie na Black Friday', 'Convite da Black Friday', 'Kara Cuma Davetiyesi',
         'บัตรเชิญแบล็กฟรายเดย์'],
 'yue': ['黑五之约', 'Black Friday Rendezvous', 'Cita del Black Friday', 'Rendez-vous du Black Friday', 'Janji Black Friday',
         'Black-Friday-Rendezvous', '블랙 프라이데이의 약속', '黑五之約', 'Свидание в Чёрную пятницу', 'Побачення в Чорну пʼятницю',
         'ブラックフライデーの約束', 'Appuntamento del Black Friday', 'Spotkanie w Black Friday', 'Encontro da Black Friday', 'Kara Cuma Buluşması',
         'นัดพบแบล็กฟรายเดย์'],
 'srcdesc': ['黑五活动获取', 'Available from Black Friday events', 'Disponible en eventos del Black Friday', 'Disponible lors des événements du Black Friday',
             'Didapat dari acara Black Friday', 'Verfügbar bei Black-Friday-Events', '블랙 프라이데이 이벤트에서 획득', '黑五活動獲取',
             'Доступно на событиях Чёрной пятницы', 'Доступно під час подій Чорної пʼятниці', 'ブラックフライデーイベントで入手',
             'Disponibile dagli eventi del Black Friday', 'Dostępne z wydarzeń Black Friday', 'Disponível nos eventos da Black Friday',
             'Kara Cuma etkinliklerinden edinilebilir', 'รับได้จากกิจกรรมแบล็กฟรายเดย์'],
}
S = subprocess.run(['git', '-C', WT, 'show', 'origin/dev_festival:gdconfig/tsv/i18n/Text__Text.tsv'], capture_output=True).stdout.decode('utf-8')
SRC = [l.rstrip('\r').split('\t') for l in S.split('\n') if l]
def src(key):
    r = [c for c in SRC if key in c[0].split('|')]; assert len(r) == 1, (key, len(r)); return r[0]
OLD = {'name': src('TXT_Pack_Name_211172')[3:19], 'inv': src('TXT_Item_Name_1240')[3:19],
       'yue': src('TXT_ActvOnline_ActvName_105608')[3:19], 'srcdesc': src('TXT_FurnitureSkin_SourceDesc_1001014')[3:19]}
for k in OLD: assert len(OLD[k]) == 16 and all(OLD[k]), k

raw = io.open(F, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; L = raw.split(nl)
def has(key): return any(key in l.split('\t')[0].split('|') for l in L)
bad = []
def make(srckey, newkeys, terms):
    c = list(src(srckey)); c[0] = '|'.join(newkeys); c[1] = 'AI'; c[2] = ''
    for j in range(16):
        v = c[3 + j]
        for t in terms:  # 长词先换（「万圣邀请函」含在规则正文里，和名字互不包含）
            if OLD[t][j] in v: v = v.replace(OLD[t][j], NEW[t][j])
        for t in terms:
            if OLD[t][j] in v: bad.append((newkeys[0], LANGS[j], t))
        if any(o and o in v for t in OLD for o in [OLD[t][j]]): bad.append((newkeys[0], LANGS[j], '残留万圣词'))
        c[3 + j] = v
    for k in newkeys: assert not has(k), ('key 已存在', k)
    return '\t'.join(c)
rows = [
    make('TXT_Pack_Name_211172', ['TXT_Pack_Name_211173'], ['name']),
    make('TXT_Pack_Desc_211172', ['TXT_Pack_Desc_211173'], ['name']),
    make('TXT_ActvVisitPack_DailyRewardDesc_5609', ['TXT_ActvVisitPack_DailyRewardDesc_5610'], ['inv', 'name']),
    make('TXT_FurnitureSkin_Name_1001014', ['TXT_FurnitureSkin_Name_1001015', 'TXT_FurnitureSkin_Name_2001020', 'TXT_FurnitureSkin_Name_3001016'], ['name']),
    make('TXT_FurnitureSkin_SourceDesc_1001014', ['TXT_FurnitureSkin_SourceDesc_1001015', 'TXT_FurnitureSkin_SourceDesc_2001020', 'TXT_FurnitureSkin_SourceDesc_3001016'], ['srcdesc']),
    *[make(f'TXT_Item_{f}_{o}', [f'TXT_Item_{f}_{n}'], ['name']) for o, n in [(152033, 152036), (152034, 152037), (152035, 152038)] for f in ('Name', 'Desc')],
    make('TXT_ItemObtain_ObtainName_101118', ['TXT_ItemObtain_ObtainName_101119', 'TXT_ItemObtain_ObtainName_100593'], ['name']),
    make('TXT_Item_Name_1240', ['TXT_Item_Name_1244'], ['inv']),
    make('TXT_Item_Desc_1240', ['TXT_Item_Desc_1244'], ['name']),
    make('TXT_ActvOnline_ActvName_105608', ['TXT_ActvOnline_ActvName_105609', 'TXT_RuleTips_Title_16086'], ['yue']),
    make('TXT_ActvOnline_ActvDesc_105608', ['TXT_ActvOnline_ActvDesc_105609'], []),
    make('TXT_RuleTips_Content_16072', ['TXT_RuleTips_Content_16086'], ['inv', 'name', 'yue']),
]
# 「通过活动获取」共用行：把两个 ObtainDesc key 挂上去
anc = [i for i, l in enumerate(L) if 'TXT_ItemObtain_ObtainDesc_101117' in l.split('\t')[0].split('|')]
assert len(anc) == 1, anc
c = L[anc[0]].split('\t'); assert c[3] == '通过活动获取', c[3]
c[0] += '|TXT_ItemObtain_ObtainDesc_101119|TXT_ItemObtain_ObtainDesc_100593'; L[anc[0]] = '\t'.join(c)
pos = [i for i, l in enumerate(L) if 'TXT_Pack_Desc_211172' in l.split('\t')[0].split('|')]
pos = pos[0] if pos else [i for i, l in enumerate(L) if 'TXT_Pack_Desc_211142' in l.split('\t')[0].split('|')][0]
L[pos + 1:pos + 1] = rows
io.open(F, 'w', encoding='utf-8', newline='').write(nl.join(L))
print('rows', len(rows), 'inserted after line', pos + 1); print('UNREPLACED/残留', bad)
