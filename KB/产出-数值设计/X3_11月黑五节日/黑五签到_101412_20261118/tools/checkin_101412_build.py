# -*- coding: utf-8 -*-
"""黑五签到 101412：克隆万圣签到 W3 101411，在 df 新分支 worktree 里落表（2026-11-18）。
用户定：发星璃老虎机币 3791001 + 一枚感恩节表情（第 7 天）。数量按方案 A：每天 2 币，第 7 天 10 币 + 表情。
表情先占位：Emoticons 280 / Item 15495 / DK_BfThanks01 / DK_icon_global_BfThanks01（df/dev/master 三方核过空号），资源由 Codex 出。
图标和背景借周年签到图 DK_img_Activity_anniv_checkin_icon / _bg。
每行保留自己的行尾（tsv 里 LF 和 CRLF 混用）；宽表按表头英文字段名定位列。
python checkin_101412_build.py <worktree>
"""
import io, os, sys

WT = sys.argv[1]
T = os.path.join(WT, 'gdconfig', 'tsv')
CR = '\r'
DAY_COIN, D7_COIN = 2, 10
COIN = '3791001'
LANGS = 'cn en sp fr id de kr zh ru ua jp it pl po tr th'.split()


def load(f):
    p = os.path.join(T, f)
    return p, io.open(p, encoding='utf-8', newline='').read().split('\n')


def save(p, L):
    io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(L))


def cells(l):
    return (l[:-1] if l.endswith(CR) else l).split('\t')


def join(c, like):
    return '\t'.join(c) + (CR if like.endswith(CR) else '')


def header(L, must):
    for l in L[:600]:
        c = cells(l)
        if c and c[0] == 'ID' and must in c:
            return {k: i for i, k in enumerate(c) if k}
    raise SystemExit('header not found ' + must)


def idx(L, key, col=0):
    for i, l in enumerate(L):
        if l and cells(l)[col] == key:
            return i
    return -1


def absent(L, keys, col=0):
    have = {cells(l)[col] for l in L if l and len(cells(l)) > col}
    clash = [k for k in keys if k in have]
    assert not clash, ('ID taken', clash)


# ---------- ActvOnline ----------
p, L = load('ActvOnline__ActvOnline.tsv')
h = header(L, 'ActvType')
absent(L, ['101412'])
i = idx(L, '101411')
c = cells(L[i])
set_ = {'ID': '101412', 'ContentID': '1412', 'GroupId': '168', 'TopResource': COIN,
        'ActvName': '黑五签到', 'ActvDesc': '活动期间每日登录，连续签到 7 天领取星璃老虎机币和感恩节表情！',
        'ActvIcon': 'DK_img_Activity_anniv_checkin_icon', 'ActvImg': 'DK_img_Activity_anniv_checkin_bg'}
for k, v in set_.items():
    c[h[k]] = v
remark_col = 1  # 第 2 列是中文备注列（表头非英文）
c[remark_col] = '26黑五-签到W3 老虎机段(每天2币/第7天10币+感恩节表情；克隆101411；图借周年)'
L.insert(i + 1, join(c, L[i]))
save(p, L)
print('ActvOnline +101412')

# ---------- ActvLogin ----------
p, L = load('ActvLogin__ActvLogin.tsv')
h = header(L, 'ContentID')
absent(L, [str(x) for x in range(516, 523)])
src = [l for l in L if l and cells(l)[h['ContentID']] == '1411']
assert len(src) == 7
last = max(i for i, l in enumerate(L) if l and cells(l)[0] in [cells(s)[0] for s in src] + [str(x) for x in range(504, 516)])
rows = []
for d, s in enumerate(src, 1):
    c = cells(s)
    c[h['ID']] = str(515 + d)
    c[h['ContentID']] = '1412'
    c[h['Name']] = '星璃老虎机币'
    c[h['Reward']] = '62910' if d == 7 else '62909'
    c[len(c) - 1] = '26黑五签到W3老虎机段-第%d天%s' % (d, '(老虎机币×10+感恩节表情)' if d == 7 else '(老虎机币×2)')
    rows.append(join(c, s))
L[last + 1:last + 1] = rows
save(p, L)
print('ActvLogin +516~522 after line', last + 1)

# ---------- Reward ----------
p, L = load('Reward__Reward.tsv')
h = header(L, 'RewardID')
absent(L, ['16107233', '16107234', '16107235'])
absent(L, ['62909', '62910'], col=h['RewardID'])
i = idx(L, '16107232')
base = cells(L[i])


def rrow(rid, grp, item, name, num, note):
    c = list(base)
    c[h['ID']] = rid
    c[h['RewardID']] = grp
    c[h['ItemID']] = item
    c[h['列1']] = name
    c[h['MinNum']] = str(num)
    c[h['列2']] = note
    c[h['DisplayOrder']] = rid
    return join(c, L[i])


L[i + 1:i + 1] = [
    rrow('16107233', '62909', COIN, '星璃老虎机币', DAY_COIN, '26黑五-签到W3老虎机段第1-6天'),
    rrow('16107234', '62910', COIN, '星璃老虎机币', D7_COIN, '26黑五-签到W3老虎机段第7天'),
    rrow('16107235', '62910', '15495', '感恩（表情）', 1, '26黑五-签到W3老虎机段第7天(感恩节表情，占位待美术)'),
]
save(p, L)
print('Reward +16107233~35 (62909/62910)')

# ---------- Item 15495 ----------
p, L = load('Item__Item.tsv')
h = header(L, 'UseEffect')
absent(L, ['15495'])
i = idx(L, '15494')
c = cells(L[i])
c[h['ID']] = '15495'
c[h['Name']] = '感恩（表情）'
c[2] = '聊天表情-26黑五-感恩节(签到101412第7天；占位待美术)'
c[h['Desc']] = '使用后可获得聊天表情-感恩。'
c[h['UseParameter']] = '280'
c[h['ObtainID']] = ''
c[h['ObtainTips']] = '黑五节活动获取'
for k in h:
    if c[h[k]] == 'DK_icon_global_BfShopBag01':
        c[h[k]] = 'DK_icon_global_BfThanks01'
assert 'DK_icon_global_BfThanks01' in c
L.insert(i + 1, join(c, L[i]))
save(p, L)
print('Item +15495')

# ---------- Emoticons 280 ----------
p, L = load('Emoticons__Emoticons.tsv')
absent(L, ['280'])
i = idx(L, '279')
c = cells(L[i])
c[0] = '280'
c[1] = 'DK_BfThanks01'
c[3] = '[感恩]'
c[4] = '感恩节'
c[-1] = '黑五-签到101412第7天投放(Item15495解锁；占位待美术)'
L.insert(i + 1, join(c, L[i]))
save(p, L)
print('Emoticons +280')

# ---------- Text ----------
TX = {
    'TXT_ActvOnline_ActvName_101412': ['黑五签到', 'Black Friday Check-In', 'Registro del Black Friday', 'Connexion du Black Friday', 'Absen Black Friday', 'Black-Friday-Anmeldung', '블랙 프라이데이 출석 체크', '黑五簽到', 'Отметка Чёрной пятницы', "Відмітка Чорної п'ятниці", 'ブラックフライデーログインボーナス', 'Accesso del Black Friday', 'Logowanie Black Friday', 'Registro da Black Friday', 'Kara Cuma Girişi', 'เช็กอินแบล็กฟรายเดย์'],
    'TXT_ActvOnline_ActvDesc_101412': ['活动期间每日登录，连续签到 7 天领取星璃老虎机币和感恩节表情！',
        'Log in daily during the event and check in 7 days in a row to collect Celeste Slot Tokens and a Thanksgiving emote!',
        '¡Inicia sesión a diario durante el evento y regístrate 7 días seguidos para recibir fichas de tragamonedas de Celeste y un emoticono de Acción de Gracias!',
        "Connectez-vous chaque jour pendant l'événement et validez 7 jours d'affilée pour recevoir des jetons de machine à sous de Céleste et une émoticône de Thanksgiving !",
        'Login setiap hari selama event dan absen 7 hari berturut-turut untuk mendapatkan Token Slot Xingli dan emote Thanksgiving!',
        'Melde dich während des Events täglich an und checke 7 Tage in Folge ein, um Celeste-Spielautomat-Marken und ein Thanksgiving-Emote zu erhalten!',
        '이벤트 기간 동안 매일 접속하여 7일 연속 출석하면 성리 슬롯 코인과 추수감사절 이모티콘을 받을 수 있습니다!',
        '活動期間每日登入，連續簽到 7 天領取星璃老虎機幣和感恩節表情！',
        'Заходите в игру каждый день во время события и отмечайтесь 7 дней подряд, чтобы получить жетоны игрового автомата Селесты и смайлик Дня благодарения!',
        'Заходьте в гру щодня під час події та відмічайтеся 7 днів поспіль, щоб отримати жетони грального автомата Селести та емодзі Дня подяки!',
        'イベント期間中、毎日ログインして7日連続でログインすると、セレステのスロットコインと感謝祭スタンプがもらえます！',
        "Accedi ogni giorno durante l'evento e registrati per 7 giorni di fila per ottenere Gettoni Slot di Celeste e un'emote del Ringraziamento!",
        'Loguj się codziennie podczas wydarzenia i zamelduj się 7 dni z rzędu, aby otrzymać żetony automatu Celeste i emotkę Święta Dziękczynienia!',
        'Faça login diariamente durante o evento e registre-se 7 dias seguidos para receber Fichas do Caça-níquel da Celeste e um emote de Ação de Graças!',
        'Etkinlik süresince her gün giriş yap ve 7 gün üst üste giriş yaparak Celeste Slot Jetonları ve bir Şükran Günü ifadesi kazan!',
        'ล็อกอินทุกวันระหว่างกิจกรรม และเช็กอินติดต่อกัน 7 วันเพื่อรับเหรียญสล็อตเซเลสเต้และอีโมตวันขอบคุณพระเจ้า!'],
    'TXT_Emoticons_Name_280': ['[感恩]', '[Thankful]', '[Agradecido]', '[Reconnaissant]', '[Bersyukur]', '[Dankbar]', '[감사해요]', '[感恩]', '[Спасибо]', '[Дякую]', '[感謝]', '[Grato]', '[Wdzięczny]', '[Grato]', '[Minnettar]', '[ขอบคุณ]'],
    'TXT_Item_Name_15495': ['感恩（表情）', 'Thankful (Emote)', 'Agradecido (Emoticono)', 'Reconnaissant (Émoticône)', 'Bersyukur (Emote)', 'Dankbar (Emote)', '감사해요(이모티콘)', '感恩（表情）', 'Спасибо (эмодзи)', 'Дякую (емодзі)', '感謝（スタンプ）', 'Grato (Emote)', 'Wdzięczny (emotka)', 'Grato (Emote)', 'Minnettar (İfade)', 'ขอบคุณ (อีโมต)'],
    'TXT_Item_Desc_15495': ['使用后可获得聊天表情-感恩。', 'Use to unlock the chat emote “Thankful”.', 'Úsalo para desbloquear el emoticono de chat «Agradecido».', "Utilisez pour débloquer l'émoticône de discussion « Reconnaissant ».", 'Gunakan untuk membuka emote obrolan “Bersyukur”.', 'Benutze es, um das Chat-Emote „Dankbar“ freizuschalten.', '사용 시 채팅 이모티콘 "감사해요"를 획득합니다.', '使用後可獲得聊天表情-感恩。', 'Используйте, чтобы открыть смайлик чата «Спасибо».', 'Використайте, щоб відкрити емодзі чату «Дякую».', '使用するとチャットスタンプ「感謝」を獲得できます。', "Usalo per sbloccare l'emote della chat “Grato”.", 'Użyj, aby odblokować emotkę czatu „Wdzięczny”.', 'Use para desbloquear o emote de chat “Grato”.', 'Kullanarak “Minnettar” sohbet ifadesinin kilidini aç.', 'ใช้เพื่อปลดล็อกอีโมตแชท "ขอบคุณ"'],
}
p, L = load('i18n/Text__Text.tsv')
keyrow = {cells(l)[0].split('|')[0]: i for i, l in enumerate(L) if l}
coin = cells(L[keyrow['TXT_Item_Name_3791001']])
for d in range(516, 523):
    TX['TXT_ActvLogin_Name_%d' % d] = coin[3:3 + 16]
for k in TX:
    assert k not in keyrow, ('key exists', k)
tmpl = cells(L[keyrow['TXT_ActvLogin_Name_503']])
anchor_for = {'TXT_ActvOnline_ActvName_101412': 'TXT_ActvOnline_ActvName_101411', 'TXT_ActvOnline_ActvDesc_101412': 'TXT_ActvOnline_ActvDesc_101411',
              'TXT_Emoticons_Name_280': 'TXT_Emoticons_Name_279', 'TXT_Item_Name_15495': 'TXT_Item_Name_15494', 'TXT_Item_Desc_15495': 'TXT_Item_Desc_15494'}
inserts = []
for k, v in TX.items():
    assert len(v) == 16, (k, len(v))
    c = list(tmpl)
    c[0] = k
    c[3:3 + 16] = v
    a = anchor_for.get(k, 'TXT_ActvLogin_Name_503')
    inserts.append((keyrow[a], join(c, L[keyrow[a]])))
from collections import OrderedDict
blocks = OrderedDict()
for pos, row in inserts:
    blocks.setdefault(pos, []).append(row)
for pos in sorted(blocks, reverse=True):
    L[pos + 1:pos + 1] = blocks[pos]
save(p, L)
print('Text +', len(TX))
