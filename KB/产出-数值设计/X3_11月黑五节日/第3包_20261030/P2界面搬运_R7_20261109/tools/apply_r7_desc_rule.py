# -*- coding: utf-8 -*-
"""R7（用户 11-09）：活动描述改短 + 原长说明挪进「!」规则（新建 RuleTips 379212）。
- ActvOnline 103791.ActvDesc → 「消耗代币，抽取图案即可获取丰厚奖励」，TXT_ActvOnline_ActvDesc_103791 16 语同步改
- RuleTips 379212（三分支 dev/dev_festival/qa 均空闲）：标题与活动名共用 TXT_ActvOnline_ActvName_103791 行（同福箱 16087 写法），内容新词条
- ActvOnline 103791.ActvRule = 379212
列一律按英文字段名定位；规则文本里的 \\n 保持字面两字符（与现役行一致）。
用法: python apply_r7_desc_rule.py <WT>
"""
import csv, io, sys

WT = sys.argv[1]
TSV = WT + '/gdconfig/tsv/'
NL = '\\n'
LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']

DESC = ['消耗代币，抽取图案即可获取丰厚奖励',
        'Spend tokens and spin the symbols to win generous rewards',
        'Gasta fichas y gira los símbolos para ganar grandes recompensas',
        'Dépensez des jetons et faites tourner les symboles pour gagner de belles récompenses',
        'Gunakan token dan putar simbol untuk mendapatkan hadiah melimpah',
        'Setze Münzen ein und drehe die Symbole, um großzügige Belohnungen zu gewinnen',
        '토큰을 사용해 문양을 돌리고 풍성한 보상을 획득하세요',
        '消耗代幣，抽取圖案即可獲取豐厚獎勵',
        'Тратьте жетоны и крутите символы, чтобы получить щедрые награды',
        'Витрачайте жетони та крутіть символи, щоб отримати щедрі нагороди',
        'トークンを消費して図柄を回し、豪華な報酬を獲得しよう',
        'Spendi gettoni e gira i simboli per ottenere ricche ricompense',
        'Wydawaj żetony i kręć symbolami, aby zdobyć hojne nagrody',
        'Gaste fichas e gire os símbolos para ganhar recompensas generosas',
        'Jeton harca ve sembolleri çevirerek bol ödüller kazan',
        'ใช้เหรียญหมุนสัญลักษณ์ เพื่อรับรางวัลมากมาย']

R = {
 'cn': ['【活动介绍】', '活动期间，消耗【星璃老虎机币】转动转轮，按停下的图案组合获得奖励。', '可切换×1、×5、×10倍数，消耗与奖励同倍放大。',
        '累计消耗老虎机币达到指定数量，可领取额外奖励：累计3000枚领取星璃普通皮肤，累计5000枚领取星璃私密皮肤。', '至尊皮肤仅由积分榜前20名获得。',
        '活动结束后，剩余【星璃老虎机币】每枚回收为1钻石，剩余【星璃纪念勋章】每枚回收为1个1分钟通用加速。'],
 'en': ['[Event Info]', "During the event, spend [Celeste Slot Tokens] to spin the reels and earn rewards based on the symbols they stop on.",
        'Switch between ×1, ×5 and ×10; cost and rewards scale by the same multiplier.',
        "Reach spending milestones to claim extra rewards: spend 3000 tokens in total for Celeste's Standard skin, and 5000 for Celeste's Private skin.",
        'The Supreme skin is only awarded to the Top 20 on the ranking.',
        'After the event, each remaining [Celeste Slot Token] is recycled into 1 Diamond, and each remaining [Celeste Commemorative Medal] into one 1-minute Speedup.'],
 'sp': ['[Info del evento]', 'Durante el evento, gasta [Fichas de tragamonedas de Celeste] para girar los rodillos y obtener recompensas según los símbolos.',
        'Cambia entre ×1, ×5 y ×10; el coste y las recompensas se multiplican por igual.',
        'Alcanza hitos de gasto para reclamar recompensas extra: gasta 3000 fichas en total para el aspecto estándar de Celeste y 5000 para el aspecto privado.',
        'El aspecto Supremo solo se otorga al Top 20 de la clasificación.',
        'Al terminar el evento, cada [Ficha de tragamonedas de Celeste] restante se recicla en 1 Diamante y cada [Medalla conmemorativa de Celeste] en 1 Acelerador de 1 minuto.'],
 'fr': ["[Infos de l'événement]", "Pendant l'événement, dépensez des [Jetons de machine à sous de Céleste] pour faire tourner les rouleaux et gagner des récompenses selon les symboles.",
        'Passez de ×1 à ×5 ou ×10 ; le coût et les récompenses sont multipliés d’autant.',
        'Atteignez des paliers de dépense pour obtenir des récompenses : 3000 jetons au total pour l’apparence Standard de Céleste, 5000 pour l’apparence Privée.',
        "L'apparence Suprême est réservée au Top 20 du classement.",
        "À la fin de l'événement, chaque [Jeton de machine à sous de Céleste] restant est recyclé en 1 Diamant et chaque [Médaille commémorative de Céleste] en 1 Accélération d'1 minute."],
 'id': ['[Info Event]', 'Selama event, gunakan [Token Slot Celeste] untuk memutar gulungan dan dapatkan hadiah sesuai simbol yang berhenti.',
        'Ganti pengganda ×1, ×5, atau ×10; biaya dan hadiah dikalikan sama.',
        'Capai target penggunaan untuk klaim hadiah tambahan: total 3000 token untuk skin Standar Celeste, 5000 untuk skin Privat.',
        'Skin Agung hanya untuk Top 20 di peringkat.',
        'Setelah event berakhir, setiap [Token Slot Celeste] tersisa didaur ulang menjadi 1 Berlian dan setiap [Medali Kenangan Celeste] menjadi 1 Percepatan 1 menit.'],
 'de': ['[Event-Info]', 'Setze während des Events [Celestes Spielautomaten-Münzen] ein, um die Walzen zu drehen und je nach Symbolen Belohnungen zu erhalten.',
        'Wechsle zwischen ×1, ×5 und ×10; Kosten und Belohnungen werden gleich multipliziert.',
        'Erreiche Verbrauchsmeilensteine für Extrabelohnungen: insgesamt 3000 Münzen für Celestes Standard-Skin, 5000 für ihren Privat-Skin.',
        'Der Höchste Skin wird nur an die Top 20 der Rangliste vergeben.',
        'Nach dem Event wird jede übrige [Spielautomaten-Münze] in 1 Diamant und jede übrige [Gedenkmedaille] in 1 Beschleunigung (1 Min.) umgewandelt.'],
 'kr': ['[이벤트 안내]', '이벤트 기간 동안 [셀레스트 슬롯 코인]을 사용해 릴을 돌리고, 멈춘 문양 조합에 따라 보상을 획득합니다.',
        '×1, ×5, ×10 배수를 전환할 수 있으며, 소모량과 보상이 같은 배수로 증가합니다.',
        '누적 소모량 달성 시 추가 보상 수령: 누적 3000개 소모 시 셀레스트 일반 스킨, 5000개 소모 시 셀레스트 프라이빗 스킨.',
        '지존 스킨은 랭킹 상위 20명에게만 지급됩니다.',
        '이벤트 종료 후 남은 [셀레스트 슬롯 코인]은 개당 다이아 1개로, 남은 [셀레스트 기념 훈장]은 개당 1분 범용 가속 1개로 회수됩니다.'],
 'zh': ['【活動介紹】', '活動期間，消耗【星璃老虎機幣】轉動轉輪，按停下的圖案組合獲得獎勵。', '可切換×1、×5、×10倍數，消耗與獎勵同倍放大。',
        '累計消耗老虎機幣達到指定數量，可領取額外獎勵：累計3000枚領取星璃普通外觀，累計5000枚領取星璃私密外觀。', '至尊外觀僅由積分榜前20名獲得。',
        '活動結束後，剩餘【星璃老虎機幣】每枚回收為1鑽石，剩餘【星璃紀念勳章】每枚回收為1個1分鐘通用加速。'],
 'ru': ['[Об ивенте]', 'Во время ивента тратьте [Жетоны автомата Селесты], чтобы крутить барабаны и получать награды за выпавшие символы.',
        'Переключайте множитель ×1, ×5 или ×10 — расход и награды умножаются одинаково.',
        'Достигайте порогов расхода за доп. награды: всего 3000 жетонов — обычный облик Селесты, 5000 — приватный облик.',
        'Высший облик получают только топ-20 рейтинга.',
        'После ивента каждый оставшийся [Жетон автомата Селесты] превращается в 1 алмаз, а каждая [Памятная медаль Селесты] — в 1 ускорение на 1 мин.'],
 'ua': ['[Про івент]', 'Під час івенту витрачайте [Жетони автомата Селести], щоб крутити барабани й отримувати нагороди за символи.',
        'Перемикайте множник ×1, ×5 або ×10 — витрати й нагороди множаться однаково.',
        'Досягайте порогів витрат для додаткових нагород: усього 3000 жетонів — звичайний образ Селести, 5000 — приватний образ.',
        'Найвищий образ отримують лише топ-20 рейтингу.',
        'Після івенту кожен залишений [Жетон автомата Селести] перетворюється на 1 алмаз, а кожна [Пам’ятна медаль Селести] — на 1 прискорення на 1 хв.'],
 'jp': ['【イベント紹介】', 'イベント期間中、【セレステスロットコイン】を消費してリールを回し、止まった図柄の組み合わせに応じて報酬を獲得できます。',
        '×1・×5・×10の倍率を切り替えでき、消費と報酬が同じ倍率で増えます。',
        '累計消費が指定数に達すると追加報酬を受け取れます：累計3000枚でセレステの通常スキン、5000枚でプライベートスキン。',
        '至尊スキンはランキング上位20名のみ獲得できます。',
        'イベント終了後、残った【セレステスロットコイン】は1枚につきダイヤ1個、【セレステ記念勲章】は1枚につき1分加速1個に変換されます。'],
 'it': ['[Info evento]', "Durante l'evento, spendi [Gettoni slot di Celeste] per far girare i rulli e ottenere ricompense in base ai simboli.",
        'Passa tra ×1, ×5 e ×10; costo e ricompense si moltiplicano allo stesso modo.',
        "Raggiungi le soglie di spesa per ricompense extra: 3000 gettoni in totale per l'aspetto Standard di Celeste, 5000 per l'aspetto Privato.",
        "L'aspetto Supremo è riservato alla Top 20 della classifica.",
        "Al termine dell'evento, ogni [Gettone slot di Celeste] rimasto viene convertito in 1 Diamante e ogni [Medaglia commemorativa di Celeste] in 1 Velocizzazione da 1 minuto."],
 'pl': ['[Informacje]', 'W trakcie wydarzenia wydawaj [Żetony automatu Celeste], aby kręcić bębnami i zdobywać nagrody za wylosowane symbole.',
        'Przełączaj mnożnik ×1, ×5 lub ×10 — koszt i nagrody mnożą się tak samo.',
        'Osiągaj progi wydatków po dodatkowe nagrody: łącznie 3000 żetonów — standardowy wygląd Celeste, 5000 — wygląd prywatny.',
        'Najwyższy wygląd otrzymuje tylko top 20 rankingu.',
        'Po wydarzeniu każdy pozostały [Żeton automatu Celeste] zamienia się w 1 diament, a każdy [Medal pamiątkowy Celeste] w 1 przyspieszenie 1-minutowe.'],
 'po': ['[Info do evento]', 'Durante o evento, gaste [Fichas do caça-níqueis de Celeste] para girar os rolos e ganhar recompensas conforme os símbolos.',
        'Alterne entre ×1, ×5 e ×10; custo e recompensas são multiplicados igualmente.',
        'Atinja metas de gasto para resgatar recompensas extras: 3000 fichas no total para o visual Padrão de Celeste e 5000 para o visual Privado.',
        'O visual Supremo é concedido apenas ao Top 20 do ranking.',
        'Após o evento, cada [Ficha do caça-níqueis de Celeste] restante vira 1 Diamante e cada [Medalha comemorativa de Celeste] vira 1 Aceleração de 1 minuto.'],
 'tr': ['[Etkinlik Bilgisi]', 'Etkinlik süresince [Celeste Slot Jetonu] harcayarak makaraları çevir ve duran sembollere göre ödül kazan.',
        '×1, ×5 ve ×10 çarpanları arasında geçiş yap; maliyet ve ödüller aynı oranda katlanır.',
        'Harcama hedeflerine ulaşarak ek ödüller al: toplam 3000 jeton ile Celeste Standart Kostümü, 5000 jeton ile Özel Kostümü.',
        'Yüce Kostüm yalnızca sıralamada ilk 20\'ye verilir.',
        'Etkinlik bitince kalan her [Celeste Slot Jetonu] 1 Elmasa, her [Celeste Hatıra Madalyası] 1 adet 1 dakikalık Hızlandırmaya dönüştürülür.'],
 'th': ['[ข้อมูลกิจกรรม]', 'ระหว่างกิจกรรม ใช้ [เหรียญสล็อตเซเลสต์] หมุนวงล้อ และรับรางวัลตามสัญลักษณ์ที่หยุด',
        'สลับตัวคูณ ×1, ×5, ×10 ได้ ค่าใช้จ่ายและรางวัลจะคูณเท่ากัน',
        'ใช้ครบตามเป้าเพื่อรับรางวัลเพิ่ม: ใช้รวม 3000 เหรียญรับสกินปกติของเซเลสต์ และ 5000 เหรียญรับสกินส่วนตัว',
        'สกินสูงสุดมอบให้เฉพาะ 20 อันดับแรกของการจัดอันดับ',
        'หลังจบกิจกรรม เหรียญสล็อตเซเลสต์ที่เหลือจะถูกแปลงเป็นเพชร 1 เม็ดต่อเหรียญ และเหรียญที่ระลึกเซเลสต์เป็นเร่งความเร็ว 1 นาที 1 ชิ้นต่อเหรียญ'],
}


def rule_text(lang):
    head, *items = R[lang]
    return '<color=#18962D>' + head + '</color>' + NL + NL.join(f'{i + 1}.{t}' for i, t in enumerate(items))


def read(path):
    raw = io.open(path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    return raw.split(nl), nl


def write(path, lines, nl):
    io.open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))


# ActvOnline: header row with English field names
lines, nl = read(TSV + 'ActvOnline__ActvOnline.tsv')
hdr = next(i for i in range(200) if 'ActvRule' in lines[i].split('\t'))
h = lines[hdr].split('\t')
ci_desc, ci_rule = h.index('ActvDesc'), h.index('ActvRule')
for i, l in enumerate(lines):
    c = l.split('\t')
    if c and c[0] == '103791':
        c[ci_desc] = DESC[0]
        assert c[ci_rule] == '', c[ci_rule]
        c[ci_rule] = '379212'
        lines[i] = '\t'.join(c)
write(TSV + 'ActvOnline__ActvOnline.tsv', lines, nl)

# RuleTips 379212: copy 16087 row shape
lines, nl = read(TSV + 'RuleTips__RuleTips.tsv')
assert not any(l.startswith('379212\t') for l in lines)
src = next(l for l in lines if l.startswith('16087\t')).split('\t')
row = ['379212', '', '星璃老虎机', rule_text('cn')] + [''] * (len(src) - 4)
idx = max(i for i, l in enumerate(lines) if l.startswith('379211\t'))
lines.insert(idx + 1, '\t'.join(row))
write(TSV + 'RuleTips__RuleTips.tsv', lines, nl)

# Text
lines, nl = read(TSV + 'i18n/Text__Text.tsv')
n = len(lines[0].split('\t'))
for i, l in enumerate(lines):
    c = l.split('\t')
    if c[0] == 'TXT_ActvOnline_ActvDesc_103791':
        c[3:3 + 16] = DESC
        lines[i] = '\t'.join(c)
    elif c[0] == 'TXT_ActvOnline_ActvName_103791':
        c[0] = 'TXT_ActvOnline_ActvName_103791|TXT_RuleTips_Title_379212'
        lines[i] = '\t'.join(c)
assert not any(l.startswith('TXT_RuleTips_Content_379212') for l in lines)
anchor = next(i for i, l in enumerate(lines) if l.startswith('TXT_ActvOnline_ActvDesc_103791\t'))
content = ['TXT_RuleTips_Content_379212', 'AI', ''] + [rule_text(k) for k in LANGS]
content += [''] * (n - len(content))
lines.insert(anchor + 1, '\t'.join(content[:n]))
write(TSV + 'i18n/Text__Text.tsv', lines, nl)
print('ok: desc + rule 379212 + i18n (16 langs)')
