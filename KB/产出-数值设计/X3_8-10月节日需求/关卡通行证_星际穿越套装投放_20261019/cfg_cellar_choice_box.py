# -*- coding: utf-8 -*-
"""猜酒杯「酒窖自选箱」9201004（用户 10-20：后面的奖励不要放大镜/酒票，换养成；「你看看挖孔怎么投的」）。
挖孔同关位发的是深海自选箱 8501003（养成自选：万能传奇信物×1 / 高级木板×20 / 神秘金属×10 / 1小时通用加速×8 / 传奇技能书×5），
搬到猜酒杯时被当成活动道具错映射成了放大镜。新建同内容、猜酒杯命名的自选箱（用户选「新做酒窖自选箱」，图标先沿用深海自选箱），
放大镜那 11 关（L33/38/43/48/53/58/73/78/83/93/98，数量照挖孔 1/1/1/1/2/2/3/3/4/6/9）原地换成它。
usage: python cfg_cellar_choice_box.py <worktree 根>
"""
import io, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
SRC, NEW = '8501003', '9201004'
MAG = '9201002'
LEVELS = [33, 38, 43, 48, 53, 58, 73, 78, 83, 93, 98]


def load(n):
    raw = io.open(ROOT + n, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(n, L, nl):
    io.open(ROOT + n, 'wb').write(nl.join(L).encode('utf-8'))


# Item：克隆深海自选箱，插在 9201003 后面
L, nl = load('Item__Item.tsv')
assert not any(l.split('\t')[0] == NEW for l in L)
c = [l for l in L if l.split('\t')[0] == SRC][0].split('\t')
c[0], c[1] = NEW, '酒窖自选箱'
at = [i for i, l in enumerate(L) if l.split('\t')[0] == '9201003'][0]
L.insert(at + 1, '\t'.join(c))
save('Item__Item.tsv', L, nl)

# 关卡奖励：放大镜 → 酒窖自选箱（数量不变，挖孔同关位就是这个数）
L, nl = load('ActvWineCup__ActvWineCupLevel.tsv')
groups = {c[1]: c[4] for c in (l.split('\t') for l in L) if len(c) > 4 and c[0].isdigit()}
want = {groups[str(lv)]: lv for lv in LEVELS}
L, nl = load('Reward__Reward.tsv')
n = 0
for i, l in enumerate(L):
    c = l.split('\t')
    if len(c) > 5 and c[1] in want and c[3] == MAG:
        c[3] = NEW
        c[11] = '猜酒杯 Level %d 通关奖励：放大镜→酒窖自选箱×%s（10-20 照挖孔同关位深海自选箱，养成自选）' % (want[c[1]], c[5])
        L[i] = '\t'.join(c)
        n += 1
assert n == len(LEVELS), n
save('Reward__Reward.tsv', L, nl)

# 文案 16 语（cn en sp fr id de kr zh ru ua jp it pl po tr th）
TR = {
    'TXT_Item_Name_' + NEW: ['酒窖自选箱', 'Cellar Choice Chest', 'Cofre a elección de la bodega', 'Coffre au choix de la cave', 'Peti Pilihan Gudang Anggur',
                            'Weinkeller-Wahltruhe', '술 창고 선택 상자', '酒窖自選箱', 'Сундук выбора погреба', 'Скриня вибору льоху', '酒蔵選択宝箱',
                            'Forziere a scelta della cantina', 'Skrzynia wyboru z piwnicy', 'Baú de escolha da adega', 'Mahzen Seçim Sandığı', 'หีบเลือกของห้องเก็บเหล้า'],
    'TXT_Item_Desc_' + NEW: [
        '使用后可从以下养成材料中任选一种：万能传奇信物×1、高级木板×20、神秘金属×10、1小时通用加速×8、传奇技能书×5。',
        'Select one: Universal Token - Legendary ×1, Premium Plank ×20, Mystic Metal ×10, 1h Universal Speedup ×8, Legendary Skill Book ×5.',
        'Elige uno: Ficha universal legendaria ×1, Tablón superior ×20, Metal místico ×10, Aceleración universal de 1 h ×8, Libro de habilidad legendario ×5.',
        "Choisissez-en un : Jeton universel légendaire ×1, Planche supérieure ×20, Métal mystique ×10, Accélération universelle 1 h ×8, Livre de compétence légendaire ×5.",
        'Pilih satu: Token Universal Legendaris ×1, Papan Premium ×20, Logam Mistis ×10, Percepatan Universal 1 jam ×8, Buku Skill Legendaris ×5.',
        'Wähle eins: Legendäres Universalabzeichen ×1, Edelplanke ×20, Mystisches Metall ×10, 1-Std.-Universalbeschleunigung ×8, Legendäres Fertigkeitsbuch ×5.',
        '다음 중 하나 선택: 만능 전설 신물 ×1, 고급 판자 ×20, 신비 금속 ×10, 1시간 통용 가속 ×8, 전설 스킬북 ×5.',
        '使用後可從以下養成材料中任選一種：萬能傳奇信物×1、高級木板×20、神秘金屬×10、1小時通用加速×8、傳奇技能書×5。',
        'Выберите одно: Легендарный универсальный знак ×1, Отборная доска ×20, Мистический металл ×10, Универсальное ускорение 1 ч ×8, Легендарная книга навыков ×5.',
        'Оберіть одне: Легендарний універсальний знак ×1, Добірна дошка ×20, Містичний метал ×10, Універсальне прискорення 1 год ×8, Легендарна книга навичок ×5.',
        '以下から1つ選択：万能レジェンド信物×1、高級木板×20、神秘の金属×10、1時間汎用加速×8、レジェンドスキルブック×5。',
        'Scegline uno: Gettone universale leggendario ×1, Asse pregiata ×20, Metallo mistico ×10, Accelerazione universale 1 h ×8, Libro abilità leggendario ×5.',
        'Wybierz jedno: Legendarny żeton uniwersalny ×1, Deska premium ×20, Mistyczny metal ×10, Uniwersalne przyspieszenie 1 h ×8, Legendarna księga umiejętności ×5.',
        'Escolhe um: Ficha universal lendária ×1, Tábua premium ×20, Metal místico ×10, Aceleração universal de 1 h ×8, Livro de habilidade lendário ×5.',
        'Birini seç: Efsanevi Evrensel Nişan ×1, Kaliteli Kalas ×20, Mistik Metal ×10, 1 Saatlik Evrensel Hızlandırma ×8, Efsanevi Yetenek Kitabı ×5.',
        'เลือกหนึ่งอย่าง: เหรียญสากลระดับตำนาน ×1, ไม้กระดานชั้นดี ×20, โลหะลึกลับ ×10, เร่งความเร็วสากล 1 ชม. ×8, หนังสือทักษะระดับตำนาน ×5',
    ],
}
L, nl = load('i18n/Text__Text.tsv')
have = set(l.split('\t')[0] for l in L)
for key, tr in TR.items():
    assert key not in have and len(tr) == 16, key
    src_key = key.replace(NEW, SRC)
    at = [i for i, l in enumerate(L) if l.split('\t')[0] == src_key][0]
    c = L[at].split('\t')
    c[0] = key
    c[3:19] = tr
    L.insert(at + 1, '\t'.join(c))
save('i18n/Text__Text.tsv', L, nl)
print('ok rows', n)
