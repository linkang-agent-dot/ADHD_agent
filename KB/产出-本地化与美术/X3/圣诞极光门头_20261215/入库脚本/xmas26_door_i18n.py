"""26圣诞拜访门头 i18n：以黑五同位行（工作区 = df tip）16 语译文为底，逐语言把
「黑金名品大厦 / 黑五邀请函 / 黑五之约 / 黑五活动获取」换成圣诞词。校对列标 AI。
用法: python xmas26_door_i18n.py <worktree根> [dry|write]
"""
import io, os, sys
WT = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else 'dry'
F = os.path.join(WT, 'gdconfig', 'tsv', 'i18n', 'Text__Text.tsv')
LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
NEW = {
 'name': ['极光圣夜馆', 'Aurora Holy Night Hall', 'Sala Aurora de Nochebuena', 'Salle Aurore de la Nuit Sainte', 'Balai Malam Kudus Aurora',
          'Polarlicht-Weihnachtshalle', '오로라 성야관', '極光聖夜館', 'Зал северного сияния', 'Зала північного сяйва',
          'オーロラ聖夜館', 'Sala Aurora della Notte Santa', 'Sala Zorzy Świętej Nocy', 'Sala Aurora da Noite Santa',
          'Aurora Kutsal Gece Salonu', 'หอราตรีศักดิ์สิทธิ์แสงเหนือ'],
 'inv': ['圣诞邀请函', 'Christmas Invitation', 'Invitación de Navidad', 'Invitation de Noël', 'Undangan Natal', 'Weihnachtseinladung',
         '크리스마스 초대장', '聖誕邀請函', 'Рождественское приглашение', 'Різдвяне запрошення', 'クリスマス招待状', 'Invito di Natale',
         'Zaproszenie świąteczne', 'Convite de Natal', 'Noel Davetiyesi', 'บัตรเชิญคริสต์มาส'],
 'yue': ['圣诞之约', 'Christmas Rendezvous', 'Cita Navideña', 'Rendez-vous de Noël', 'Janji Natal', 'Weihnachts-Rendezvous',
         '크리스마스의 약속', '聖誕之約', 'Рождественское свидание', 'Різдвяне побачення', 'クリスマスの約束',
         'Appuntamento di Natale', 'Świąteczne spotkanie', 'Encontro de Natal', 'Noel Buluşması', 'นัดพบคริสต์มาส'],
 'srcdesc': ['圣诞活动获取', 'Available from Christmas events', 'Disponible en eventos de Navidad', 'Disponible lors des événements de Noël',
             'Didapat dari acara Natal', 'Verfügbar bei Weihnachts-Events', '크리스마스 이벤트에서 획득', '聖誕活動獲取',
             'Доступно на рождественских событиях', 'Доступно під час різдвяних подій', 'クリスマスイベントで入手',
             'Disponibile dagli eventi di Natale', 'Dostępne z wydarzeń świątecznych', 'Disponível nos eventos de Natal',
             'Noel etkinliklerinden edinilebilir', 'รับได้จากกิจกรรมคริสต์มาส'],
}
raw = io.open(F, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; L = raw.split(nl)
def idx(key):
    r = [i for i, l in enumerate(L) if key in l.split('\t')[0].split('|')]; assert len(r) == 1, (key, len(r)); return r[0]
def src(key): return L[idx(key)].split('\t')
OLD = {'name': src('TXT_Pack_Name_211173')[3:19], 'inv': src('TXT_Item_Name_1244')[3:19],
       'yue': src('TXT_ActvOnline_ActvName_105609')[3:19], 'srcdesc': src('TXT_FurnitureSkin_SourceDesc_1001015')[3:19]}
for k in OLD: assert len(OLD[k]) == 16 and all(OLD[k]), k
RESID = ['黑五', '黑金', 'Black', 'Friday', 'Чорн', 'Чёрн', 'Czarn', 'Kara Cuma', 'Siyah', 'ブラック', '블랙', 'แบล็ก', 'ดำทอง', 'Hitam',
         'Schwarz', 'Negro', 'Noir', 'Nero', 'Preto', 'пятниц', 'пʼятниц', 'бутик', 'Butik', 'Boutique']
bad = []
def has(key): return any(key in l.split('\t')[0].split('|') for l in L)
def make(srckey, newkeys, terms):
    c = list(src(srckey)); c[0] = '|'.join(newkeys); c[1] = 'AI'; c[2] = ''
    for j in range(16):
        v = c[3 + j]
        for t in terms:
            v = v.replace(OLD[t][j], NEW[t][j])
        for r in RESID:
            if r in v: bad.append((newkeys[0], LANGS[j], r, v[:120]))
        c[3 + j] = v
    for k in newkeys: assert not has(k), ('key 已存在', k)
    return c
rows = [
    make('TXT_Pack_Name_211173', ['TXT_Pack_Name_211174'], ['name']),
    make('TXT_Pack_Desc_211173', ['TXT_Pack_Desc_211174'], ['name']),
    make('TXT_ActvVisitPack_DailyRewardDesc_5610', ['TXT_ActvVisitPack_DailyRewardDesc_5611'], ['inv', 'name']),
    make('TXT_FurnitureSkin_Name_1001015', ['TXT_FurnitureSkin_Name_1001016', 'TXT_FurnitureSkin_Name_2001021', 'TXT_FurnitureSkin_Name_3001017'], ['name']),
    make('TXT_FurnitureSkin_SourceDesc_1001015', ['TXT_FurnitureSkin_SourceDesc_1001016', 'TXT_FurnitureSkin_SourceDesc_2001021', 'TXT_FurnitureSkin_SourceDesc_3001017'], ['srcdesc']),
    *[make(f'TXT_Item_{f}_{o}', [f'TXT_Item_{f}_{n}'], ['name']) for o, n in [(152036, 152039), (152037, 152040), (152038, 152041)] for f in ('Name', 'Desc')],
    make('TXT_ItemObtain_ObtainName_101119', ['TXT_ItemObtain_ObtainName_101146', 'TXT_ItemObtain_ObtainName_101147'], ['name']),
    make('TXT_Item_Name_1244', ['TXT_Item_Name_1283'], ['inv']),
    make('TXT_Item_Desc_1244', ['TXT_Item_Desc_1283'], ['name']),
    make('TXT_ActvOnline_ActvName_105609', ['TXT_ActvOnline_ActvName_105610', 'TXT_RuleTips_Title_16090'], ['yue']),
    make('TXT_ActvOnline_ActvDesc_105609', ['TXT_ActvOnline_ActvDesc_105610'], []),
    make('TXT_RuleTips_Content_16086', ['TXT_RuleTips_Content_16090'], ['inv', 'name', 'yue']),
]
FIX = [('TXT_RuleTips_Content_16090', 'ru', '[Приглашением на Чёрную пятницу]', '[Рождественским приглашением]'),
       ('TXT_RuleTips_Content_16090', 'ua', '[Запрошенням на Чорну пʼятницю]', '[Різдвяним запрошенням]'),
       ('TXT_RuleTips_Content_16090', 'pl', '[Zaproszeniem na Black Friday]', '[Zaproszeniem świątecznym]')]
for key, lang, a, b in FIX:
    c = [r for r in rows if r[0].split('|')[0] == key][0]; j = 3 + LANGS.index(lang)
    assert a in c[j], (key, lang, a); c[j] = c[j].replace(a, b)
bad = [b for b in bad if not any(b[0] == k and b[1] == lg for k, lg, _, _ in FIX)]
for c in rows:
    for j in range(16):
        for r in RESID:
            if r in c[3 + j]: bad.append((c[0], LANGS[j], r))
if MODE == 'dry':
    for c in rows:
        print('=====', c[0])
        for j in range(16): print(' ', LANGS[j], c[3 + j][:260])
    print('RESIDUAL', bad); sys.exit(0)
assert not bad, bad
a = idx('TXT_ItemObtain_ObtainDesc_101119'); c = L[a].split('\t'); assert c[3] == '通过活动获取', c[3]
c[0] += '|TXT_ItemObtain_ObtainDesc_101146|TXT_ItemObtain_ObtainDesc_101147'; L[a] = '\t'.join(c)
pos = idx('TXT_Pack_Desc_211173')
anchor = max(idx(k) for k in ['TXT_Pack_Desc_211173', 'TXT_RuleTips_Content_16086', 'TXT_ActvOnline_ActvDesc_105609'])
L[anchor + 1:anchor + 1] = ['\t'.join(c) for c in rows]
io.open(F, 'w', encoding='utf-8', newline='').write(nl.join(L)); print('i18n OK rows', len(rows))
