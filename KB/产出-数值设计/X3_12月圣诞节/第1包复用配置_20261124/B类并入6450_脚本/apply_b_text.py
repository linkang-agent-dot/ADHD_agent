# -*- coding: utf-8 -*-
import re, sys
F = sys.argv[1]
raw = open(F, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in raw else '\n'
L = raw.split(nl)
LANG = L[0].split('\t')
LI = {LANG[i]: i for i in range(3, 19)}


def row_of(key):
    m = [i for i, l in enumerate(L) if key in l.split('\t')[0].split('|')]
    assert len(m) == 1, (key, m); return m[0]


def add_keys(anchor, keys):
    i = row_of(anchor); c = L[i].split('\t')
    have = set(c[0].split('|')); assert not have & set(keys)
    c[0] = c[0] + '|' + '|'.join(keys); L[i] = '\t'.join(c)


# 1) 18 个新抢购包的包名：同名档挂到 P1 同档那一行；钥匙档改罗盘名
P1 = list(range(5826546, 5826555))
P2 = list(range(5826584, 5826593)); P3 = list(range(5826593, 5826602))
KEYMAP = {5826547: 5826548, 5826550: 5826551}
groups = {}
for s, a, b in zip(P1, P2, P3):
    groups.setdefault(KEYMAP.get(s, s), []).extend([f'TXT_Pack_Name_{a}', f'TXT_Pack_Name_{b}'])
for anchor, keys in groups.items():
    add_keys(f'TXT_Pack_Name_{anchor}', keys)

# 2) 两条描述整行替换（16 语）
NEW = {
 'TXT_ActvOnline_ActvDesc_10072152': {
  'cn': '掷出骰子踏上圣诞狂欢航程，雪夜灯火点亮的岛屿藏着珍稀大奖！',
  'en': 'Roll the dice and set sail on the Christmas Carnival voyage—rare prizes hide on islands aglow with festive lights on a snowy night!',
  'sp': '¡Lanza los dados y zarpa en la travesía del Carnaval de Navidad: islas iluminadas por luces festivas en la noche nevada esconden premios raros!',
  'fr': 'Lancez les dés et embarquez pour le voyage du Carnaval de Noël : des îles illuminées par les lumières festives d\'une nuit enneigée cachent de rares trésors !',
  'id': 'Lempar dadu dan berlayar dalam pelayaran Karnaval Natal—pulau yang diterangi lampu-lampu meriah di malam bersalju menyimpan hadiah langka!',
  'de': 'Würfle und stich zur Reise des Weihnachts-Karnevals in See – auf festlich beleuchteten Inseln in verschneiter Nacht warten seltene Preise!',
  'kr': '주사위를 굴려 크리스마스 카니발 항해를 떠나세요. 눈 내리는 밤 축제의 불빛이 밝힌 섬에 희귀한 대상이 숨어 있어요!',
  'zh': '擲出骰子踏上聖誕狂歡航程，雪夜燈火點亮的島嶼藏著珍稀大獎！',
  'ru': 'Бросайте кости и отправляйтесь в плавание Карнавала Рождества — на островах, озарённых праздничными огнями снежной ночи, спрятаны редкие призы!',
  'ua': 'Кидайте кубики та вирушайте в плавання Карнавалу Різдва — на островах, осяяних святковими вогнями сніжної ночі, сховані рідкісні призи!',
  'jp': 'サイコロを振ってクリスマスカーニバルの航海へ！雪の夜の灯りに照らされた島々に希少な大賞が眠っている！',
  'it': 'Lancia i dadi e salpa per la traversata del Carnevale di Natale: isole illuminate dalle luci festive di una notte di neve nascondono premi rari!',
  'pl': 'Rzuć kośćmi i wyrusz w rejs Karnawału Bożego Narodzenia – na wyspach rozświetlonych świątecznymi światłami śnieżnej nocy czekają rzadkie nagrody!',
  'po': 'Lance os dados e zarpe na travessia do Carnaval de Natal: ilhas iluminadas pelas luzes festivas de uma noite de neve escondem prêmios raros!',
  'tr': 'Zarları at ve Noel Karnavalı yolculuğuna çık; karlı gecenin bayram ışıklarıyla aydınlanan adalarda nadir ödüller saklı!',
  'th': 'ทอยลูกเต๋าออกเดินทางสู่คาร์นิวัลคริสต์มาส เกาะที่ส่องสว่างด้วยแสงไฟเทศกาลในคืนหิมะตกซ่อนรางวัลหายากไว้!'},
 'TXT_ActvOnline_ActvDesc_10072155': {
  'cn': '每日购买任意$4.99及以上价位的礼包可领取钥匙；每日通过节日礼包累计获得500充值积分，可额外领取500枚圣诞纪念勋章；次日刷新。',
  'en': 'Buy any pack priced at $4.99 or above each day to claim keys. Earn 500 purchase points from event packs each day to also claim 500 Christmas Medals. Resets daily.',
  'sp': 'Compra cualquier paquete de $4.99 o más al día para reclamar llaves. Gana 500 puntos de compra con paquetes del evento al día para reclamar además 500 Medallas de Navidad. Se reinicia a diario.',
  'fr': 'Achetez un pack à $4.99 ou plus par jour pour obtenir des clés. Gagnez 500 points d\'achat via les lots de l\'événement chaque jour pour obtenir en plus 500 Médailles de Noël. Réinitialisation quotidienne.',
  'id': 'Beli paket apa pun seharga $4.99 atau lebih setiap hari untuk mengklaim kunci. Dapatkan 500 poin Top up dari paket event setiap hari untuk mengklaim tambahan 500 Medali Natal. Direset setiap hari.',
  'de': 'Kaufe täglich ein beliebiges Paket ab $4.99, um Schlüssel zu erhalten. Verdiene täglich 500 Einkaufspunkte durch Event-Pakete, um zusätzlich 500 Weihnachts-Medaillen zu erhalten. Wird täglich zurückgesetzt.',
  'kr': '매일 $4.99 이상 가격의 패키지를 구매하면 열쇠를 받을 수 있습니다. 매일 이벤트 패키지로 충전 포인트 500을 획득하면 크리스마스 기념 메달 500개를 추가로 받을 수 있습니다. 매일 초기화됩니다.',
  'zh': '每日購買任意$4.99及以上價位的禮包可領取鑰匙；每日通過節日禮包累計獲得500充值積分，可額外領取500枚聖誕紀念勳章；次日刷新。',
  'ru': 'Покупайте любой набор за $4.99 или дороже каждый день, чтобы получать ключи. Получите за день 500 очков покупок из праздничных пакетов, чтобы дополнительно забрать 500 Медалей Рождества. Ежедневный сброс.',
  'ua': 'Купуйте будь-який набір за $4.99 або дорожче щодня, щоб отримувати ключі. Отримайте за день 500 балів за покупку зі святкових пакетів, щоб додатково забрати 500 Медалей Різдва. Щоденне скидання.',
  'jp': '毎日$4.99以上のパックを購入すると鍵を受け取れます。毎日イベントパックから充値ポイントを500獲得すると、さらにクリスマスメダル500枚を受け取れます。毎日リセットされます。',
  'it': 'Acquista ogni giorno un pacchetto da $4.99 o più per ottenere chiavi. Ottieni ogni giorno 500 punti acquisto dai pacchetti evento per ricevere in più 500 Medaglie di Natale. Si azzera ogni giorno.',
  'pl': 'Kup dowolny pakiet za co najmniej $4.99 dziennie, aby odebrać klucze. Zdobądź dziennie 500 punktów zakupu z pakietów świątecznych, aby dodatkowo odebrać 500 Medali Bożego Narodzenia. Reset codziennie.',
  'po': 'Compre qualquer pacote de $4.99 ou mais por dia para receber chaves. Ganhe 500 pontos de compra com pacotes de evento por dia para receber também 500 Medalhas de Natal. Reinicia diariamente.',
  'tr': 'Anahtar almak için her gün $4.99 veya üzeri herhangi bir paket satın al. Her gün etkinlik paketlerinden 500 satın alma puanı kazanarak ayrıca 500 Noel Madalyası al. Her gün sıfırlanır.',
  'th': 'ซื้อแพ็กใดก็ได้ราคา $4.99 ขึ้นไปในแต่ละวันเพื่อรับกุญแจ รับคะแนนเติมเงิน 500 จากแพ็กกิจกรรมในแต่ละวันเพื่อรับเหรียญคริสต์มาสเพิ่มอีก 500 เหรียญ รีเซ็ตทุกวัน'},
}
for key, m in NEW.items():
    i = row_of(key); c = L[i].split('\t'); assert c[0] == key, c[0]
    for lg, txt in m.items(): c[LI[lg]] = txt
    L[i] = '\t'.join(c)

# 3) 头衔 → 铭牌（海誓之约 5 个铭牌道具描述）
REP = {'cn': [('获得头衔', '获得铭牌')], 'en': [('the title', 'the nameplate')],
       'sp': [('el título', 'la placa')], 'fr': [('le titre', 'la plaque')], 'id': [('gelar', 'papan nama')],
       'de': [('den Titel', 'das Namensschild')], 'kr': [('칭호', '명패')], 'zh': [('獲得頭銜', '獲得銘牌')],
       'ru': [('титул', 'табличку')], 'ua': [('титул', 'табличку')], 'jp': [('称号', 'ネームプレート')],
       'it': [('il titolo', 'la targa')], 'pl': [('tytuł', 'tabliczkę')], 'po': [('o título', 'a placa')],
       'tr': [('unvanını', 'isimliğini')], 'th': [('ฉายา', 'ป้ายชื่อ')]}
for k in (82058, 82059, 82060, 82144, 82145):
    i = row_of(f'TXT_Item_Desc_{k}'); c = L[i].split('\t')
    for lg, pairs in REP.items():
        for a, b in pairs:
            assert a in c[LI[lg]], (k, lg, c[LI[lg]]); c[LI[lg]] = c[LI[lg]].replace(a, b, 1)
    L[i] = '\t'.join(c)
open(F, 'wb').write(nl.join(L).encode('utf-8'))
print('text ok', {k: len(v) for k, v in groups.items()})
