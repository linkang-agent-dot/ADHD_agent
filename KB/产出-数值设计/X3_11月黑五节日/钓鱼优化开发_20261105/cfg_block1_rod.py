# -*- coding: utf-8 -*-
"""块1 配置：鱼竿三档 + 一键全购（组合礼包 mode 5，挂在钓鱼活动 10072106 自身 ChainPackID）。
行级字节编辑 + 断言，不用 csv.writer 回写整表。数值全是占位，等 Codex 对字段。
用法: python -X utf8 cfg_block1_rod.py <worktree>
"""
import sys, os, csv, io

WT = sys.argv[1]
T = lambda p: os.path.join(WT, 'gdconfig/tsv', p)


def load(p):
    raw = open(p, 'rb').read()
    nl = b'\r\n' if b'\r\n' in raw[:4096] else b'\n'
    return raw.decode('utf-8'), nl.decode()


def save(p, s):
    open(p, 'w', encoding='utf-8', newline='').write(s)


def row_span(s, nl, key):
    """物理行区间（按首列等值），断言恰好 1 行。"""
    start = 0; hits = []
    for line in s.split(nl):
        if line.split('\t', 1)[0] == key:
            hits.append((start, start + len(line)))
        start += len(line) + len(nl)
    assert len(hits) == 1, (key, len(hits))
    return hits[0]


def get_row(s, nl, key):
    a, b = row_span(s, nl, key)
    return s[a:b].split('\t')


def set_row(s, nl, key, fields):
    a, b = row_span(s, nl, key)
    return s[:a] + '\t'.join(fields) + s[b:]


def insert_after(s, nl, anchor, fields):
    a, b = row_span(s, nl, anchor)
    return s[:b] + nl + '\t'.join(fields) + s[b:]


def header(p, idx=5):
    rows = list(csv.reader(io.StringIO(open(p, encoding='utf-8').read()), delimiter='\t'))
    return {name: k for k, name in enumerate(rows[idx]) if name}


# ---------- Pack：新增 4 行（链上三档 + 一键全购），克隆 3735001（活动挂载链式礼包的同类行） ----------
p = T('Pack__Pack.tsv'); s, nl = load(p); H = header(p)
for nid in ('4903086', '4903087', '4903088', '4903089'):
    assert all(line.split('\t', 1)[0] != nid for line in s.split(nl)), ('已占用', nid)
tpl = get_row(s, nl, '3735001')
NEW = [  # id, 备注, 价位注, PackPrice 档, Content(沿用原 4903071/73/75 奖励组：含鱼竿道具 9201073/75/78 + 鱼饵 + 钻石/VIP), Tag
    ('4903086', '钓鱼鱼竿链-档1 ×5（原4903071内容）', '4.99', '105', '82062234'),
    ('4903087', '钓鱼鱼竿链-档2 ×10（原4903073内容）', '19.99', '111', '82062236'),
    ('4903088', '钓鱼鱼竿链-档3 跳过动画（原4903075内容）', '49.99', '116', '82062238'),
    ('4903089', '钓鱼鱼竿链-一键全购（发奖=三档内容之和，本行Content不发）', '49.99', '116', ''),
]
anchor = '4903085'
for nid, note, usd, price, content in NEW:
    r = list(tpl)
    r[H['ID']] = nid
    r[H['列1']] = note
    r[H['列4']] = '限购1次/本期'
    r[H['列5']] = usd
    r[H['Price']] = price
    r[H['Content']] = content
    r[H['PlayerLv']] = ''
    for col in ('RoleImg', 'Tag', 'PopUp', 'GuildGift'):
        r[H[col]] = ''
    r[H['Head']] = r[H['Icon']] = 'DK_FishingGame_Tab_main_20261016'
    r[H['Name']] = '升级鱼竿'
    r[H['Desc']] = '×5 一次钓5条；×10 一次钓10条；跳过动画：一次钓完剩余鱼饵（最多50条）' if nid == '4903086' else ''
    r[H['Priority']] = '999'
    s = insert_after(s, nl, anchor, r); anchor = nid
save(p, s)

# ---------- ChainPack：新增 960（mode 5 组合礼包，[1]=一键全购包，逐档顺序买） ----------
p = T('Pack__ChainPack.tsv'); s, nl = load(p)
assert all(line.split('\t', 1)[0] != '960' for line in s.split(nl))
tpl = get_row(s, nl, '950')
r = list(tpl)
r[0] = '960'; r[1] = '精品鱼竿特卖'; r[2] = '1'; r[3] = 'DK_FishingGame_Tab_main_20261016'
r[4] = '4903086|4903087|4903088'; r[5] = ''; r[6] = ''
r[7] = '5|4903089'
r[9] = '钓鱼3749鱼竿三档+一键全购（2026-11改版）：挂钓鱼活动10072106.ChainPackID，giftId=activityId；链上第i档=第i根付费竿；逐档顺序买，单买过任一档全购不可用'
s = insert_after(s, nl, '952', r[:len(tpl)])
save(p, s)

# ---------- ActvOnline 10072106：ChainPackID=960，绑定礼包去掉原鱼竿 4903071~075 ----------
p = T('ActvOnline__ActvOnline.tsv'); s, nl = load(p); H = header(p)
r = get_row(s, nl, '10072106')
assert r[H['ChainPackID']] in ('', '0'), r[H['ChainPackID']]
r[H['ChainPackID']] = '960'
bound = [x.strip() for x in r[H['ActivityBoundPacks']].split('|')]
for x in ('4903071', '4903072', '4903073', '4903074', '4903075'):
    assert x in bound, x
    bound.remove(x)
r[H['ActivityBoundPacks']] = ' | '.join(bound)
s = set_row(s, nl, '10072106', r)
save(p, s)

# ---------- ActvFishingGameRod：保留 116/117/119/123；删 118/120；只留「单次条数」，其余加成归零，判定区统一默认 3000 ----------
p = T('ActvFishingGameRod__ActvFishingGameRod.tsv'); s, nl = load(p); H = header(p)
WANT = {'21219116': '1', '21219117': '5', '21219119': '10', '21219123': '50'}
for rid, cnt in WANT.items():
    r = get_row(s, nl, rid)
    r[H['HitAreaBp']] = '3000'; r[H['FishCoinBonusBp']] = '0'; r[H['ScoreBonusBp']] = '0'; r[H['BigFishLowerBoundBp']] = '0'
    r[H['MaxCatchCount']] = cnt
    s = set_row(s, nl, rid, r)
for rid in ('21219118', '21219120'):
    a, b = row_span(s, nl, rid)
    s = s[:a] + s[b + len(nl):]
save(p, s)

# ---------- i18n ----------
p = T('i18n/Text__Text.tsv'); s, nl = load(p)
LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']


def text_row(key, vals):
    r = [key, 'AI', ''] + [vals[l] for l in LANGS]
    return r + [''] * (27 - len(r))


SKIP = dict(cn='跳过动画', en='Skip Animation', sp='Saltar animación', fr="Passer l'animation", id='Lewati Animasi',
            de='Animation überspringen', kr='애니메이션 건너뛰기', zh='跳過動畫', ru='Пропустить анимацию', ua='Пропустити анімацію',
            jp='アニメスキップ', it='Salta animazione', pl='Pomiń animację', po='Pular animação', tr='Animasyonu Atla', th='ข้ามแอนิเมชัน')
r = get_row(s, nl, 'Text_FishingGame_EVENT_actv_fishing_auto')
new = text_row(r[0], SKIP)
s = set_row(s, nl, 'Text_FishingGame_EVENT_actv_fishing_auto', new[:max(len(r), len(new))])

DESC = dict(
    cn='×5：一次钓5条；×10：一次钓10条；跳过动画：一次钓完剩余鱼饵（最多50条）。一键全购三档全拿！',
    en='x5: catch 5 fish per cast; x10: catch 10 per cast; Skip Animation: use up the remaining bait in one go (up to 50). Buy All to get all three!',
    sp='x5: atrapa 5 peces por lanzamiento; x10: atrapa 10; Saltar animación: usa todo el cebo restante de una vez (máx. 50). ¡Compra todo y consigue los tres!',
    fr="x5 : 5 poissons par lancer ; x10 : 10 poissons par lancer ; Passer l'animation : utilise tout l'appât restant d'un coup (50 max). Achetez tout pour obtenir les trois !",
    id='x5: tangkap 5 ikan per lemparan; x10: tangkap 10 ikan; Lewati Animasi: habiskan sisa umpan sekaligus (maks. 50). Beli Semua untuk dapatkan ketiganya!',
    de='x5: 5 Fische pro Wurf; x10: 10 Fische pro Wurf; Animation überspringen: verbraucht den restlichen Köder auf einmal (max. 50). Alles kaufen und alle drei erhalten!',
    kr='x5: 한 번에 5마리 낚기; x10: 한 번에 10마리 낚기; 애니메이션 건너뛰기: 남은 미끼를 한 번에 모두 사용(최대 50마리). 일괄 구매로 세 가지 모두 획득!',
    zh='×5：一次釣5條；×10：一次釣10條；跳過動畫：一次釣完剩餘魚餌（最多50條）。一鍵全購三檔全拿！',
    ru='x5: 5 рыб за заброс; x10: 10 рыб за заброс; Пропуск анимации: весь оставшийся корм за раз (до 50). Купите всё и получите все три!',
    ua='x5: 5 риб за закидання; x10: 10 риб за закидання; Пропуск анімації: уся решта наживки за раз (до 50). Купіть усе та отримайте всі три!',
    jp='×5：1回で5匹釣る；×10：1回で10匹釣る；アニメスキップ：残りの餌を一度に使い切る（最大50匹）。一括購入で3つすべて入手！',
    it="x5: 5 pesci per lancio; x10: 10 pesci per lancio; Salta animazione: usa tutta l'esca rimasta in una volta (max 50). Compra tutto per ottenerli tutti e tre!",
    pl='x5: 5 ryb na rzut; x10: 10 ryb na rzut; Pomiń animację: zużyj całą pozostałą przynętę naraz (maks. 50). Kup wszystko i zdobądź wszystkie trzy!',
    po='x5: pegue 5 peixes por lançamento; x10: pegue 10; Pular animação: use toda a isca restante de uma vez (máx. 50). Compre tudo e ganhe os três!',
    tr='x5: atış başına 5 balık; x10: atış başına 10 balık; Animasyonu Atla: kalan tüm yemi tek seferde kullan (en fazla 50). Hepsini Al ile üçünü de kazan!',
    th='x5: ตกได้ 5 ตัวต่อครั้ง; x10: ตกได้ 10 ตัวต่อครั้ง; ข้ามแอนิเมชัน: ใช้เหยื่อที่เหลือทั้งหมดในครั้งเดียว (สูงสุด 50 ตัว) ซื้อทั้งหมดเพื่อรับครบทั้งสามระดับ!')
assert 'TXT_Pack_Desc_4903086' not in s
s = insert_after(s, nl, 'Text_FishingGame_EVENT_actv_fishing_auto', text_row('TXT_Pack_Desc_4903086', DESC))

# 名称复用现有文案：礼包名 = 「升级鱼竿」(TXT_Pack_Name_4903071)，链标题 = 「精品鱼竿特卖」
for old, add in (('TXT_Pack_Name_4903071', ['TXT_Pack_Name_4903086', 'TXT_Pack_Name_4903087', 'TXT_Pack_Name_4903088', 'TXT_Pack_Name_4903089']),
                 ('Text_FishingGame_IAP_actv_fishing_rod_pkg_title', ['TXT_ChainPack_Name_960'])):
    r = get_row(s, nl, old)
    for k in add:
        assert k not in s, k
    r[0] = '|'.join([r[0]] + add)
    s = set_row(s, nl, old, r)
save(p, s)
print('block1 config done')
