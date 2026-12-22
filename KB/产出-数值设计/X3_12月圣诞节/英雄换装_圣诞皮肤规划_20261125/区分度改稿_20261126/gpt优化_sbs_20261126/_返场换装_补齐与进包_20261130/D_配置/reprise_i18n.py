# -*- coding: utf-8 -*-
"""返场换装 Text 行（16 语种，状态 AI）。列序 cn en sp fr id de kr zh ru ua jp it pl po tr th；行宽 28。
皮肤名 = 原皮现役译名 + （换装名），照 103603「拉拉队长·哈妮（黑金）」。"""
BASE = {  # 原皮现役 TXT_HeroSkin_Name_* 原文
    '104301': ['金绣旗袍·凌霜', 'Gilded Qipao Ling Shuang', 'Qipao Dorado Ling Shuang', 'Qipao Doré Ling Shuang', 'Qipao Emas Ling Shuang', 'Goldbrokat-Qipao Ling Shuang', '금수 치파오 링솽', '金繡旗袍·凌霜', 'Златотканое ципао Лин Шуан', 'Златоткане ципао Лін Шуан', '金繍チャイナドレス・凌霜', 'Qipao Dorato Ling Shuang', 'Złocone Qipao Ling Shuang', 'Qipao Dourado Ling Shuang', 'Altın İşlemeli Qipao Ling Shuang', 'กี่เพ้าปักทอง หลิงซวง'],
    '104502': ['月下花魁·露娜', 'Moonlit Oiran Luna', 'Oiran a la Luz de la Luna Luna', 'Oiran au Clair de Lune Luna', 'Oiran Cahaya Bulan Luna', 'Mondschein-Oiran Luna', '달빛 화괴 루나', '月下花魁·露娜', 'Ойран под луной Луна', 'Ойран під місяцем Луна', '月下の花魁・ルナ', 'Oiran al Chiaro di Luna Luna', 'Oiran w Blasku Księżyca Luna', 'Oiran ao Luar Luna', 'Ay Işığı Oiran Luna', 'โออิรันใต้แสงจันทร์ ลูน่า'],
    '104205': ['蓝宝石女公爵·夜玫瑰', 'Sapphire Duchess - Nightrose', 'Duquesa de Zafiro - Nightrose', 'Duchesse de Saphir - Nightrose', 'Adipati Wanita Permata Biru - Mawar malam', 'Saphir-Herzogin - Nightrose', '블루 사파이어 여공작 - 나이트 로즈', '藍寶石女公爵·夜玫瑰', 'Сапфировая Герцогиня - Ночная Роза', 'Сапфірова герцогиня - Нічна троянда', 'ブルーサファイア女公爵・夜バラ', 'Duchessa di Zaffiro - Nightrose', 'Szafirowa Księżna - Nocna Róża', 'Duquesa de Safira - Rosaite', 'Safir Düşes - Gece Gülü', 'ดัชเชสไพลิน - ไนท์โรส'],
    '103001': ['糖杖小红帽·弗莱彻', 'Candy Cane Little Red Riding Hood · Fletcher', 'Caperucita Roja Bastón de Caramelo · Fletcher', "Petit Chaperon Rouge Sucre d'Orge · Fletcher", 'Si Gadis Bertongkat Permen·Fletcher', 'Zuckerstange Rotkäppchen · Fletcher', '캔디스틱 빨간모자·플레처', '糖杖小紅帽·弗萊徹', 'Карамельная Красная Шапочка · Флетчер', 'Цукеркова Тростина Червона Шапочка · Флетчер', 'キャンディケイン赤ずきん・フレッチャー', 'Cappuccetto Rosso con Bastoncino di Zucchero · Fletcher', 'Laski Cukrowe Czerwony Kapturek · Fletcher', 'Chapeuzinho Vermelho de Cana de Açúcar · Fletcher', 'Şeker Kamışı Kırmızı Başlıklı Kız · Fletcher', 'หมวกแดงไม้เท้าลูกกวาด · เฟลตเชอร์'],
}
CH = {
    '104305': ['圣夜松翠', 'Holy Night Pine', 'Pino de Nochebuena', 'Pin de la Nuit Sainte', 'Pinus Malam Suci', 'Tanne der Heiligen Nacht', '성야의 소나무', '聖夜松翠', 'Сосна Святой ночи', 'Сосна Святої ночі', '聖夜松翠', 'Pino della Notte Santa', 'Sosna Świętej Nocy', 'Pinho da Noite Santa', 'Kutsal Gece Çamı', 'สนแห่งคืนศักดิ์สิทธิ์'],
    '104504': ['霜夜星穹', 'Frost Night Starsky', 'Cielo Estrellado Gélido', 'Firmament de Nuit Givrée', 'Langit Bintang Malam Beku', 'Frostnacht-Sternenhimmel', '서리밤 별하늘', '霜夜星穹', 'Звёздное небо морозной ночи', 'Зоряне небо морозної ночі', '霜夜の星穹', 'Cielo Stellato della Notte Gelida', 'Gwiezdne Niebo Mroźnej Nocy', 'Céu Estrelado da Noite Gélida', 'Ayazlı Gece Yıldızları', 'ฟ้าดาราราตรีน้ำค้างแข็ง'],
    '104206': ['圣夜绯绒', 'Holy Night Crimson Velvet', 'Terciopelo Carmesí de Nochebuena', 'Velours Pourpre de la Nuit Sainte', 'Beludru Merah Malam Suci', 'Purpursamt der Heiligen Nacht', '성야의 진홍 벨벳', '聖夜緋絨', 'Багряный бархат Святой ночи', 'Багряний оксамит Святої ночі', '聖夜の緋ビロード', 'Velluto Cremisi della Notte Santa', 'Szkarłatny Aksamit Świętej Nocy', 'Veludo Carmesim da Noite Santa', 'Kutsal Gece Kızıl Kadifesi', 'กำมะหยี่ชาดแห่งคืนศักดิ์สิทธิ์'],
    '103003': ['霜夜雪莓', 'Frost Night Snowberry', 'Baya Nevada Gélida', 'Baie de Neige Givrée', 'Beri Salju Malam Beku', 'Frostnacht-Schneebeere', '서리밤 스노베리', '霜夜雪莓', 'Снежная ягода морозной ночи', 'Сніжна ягода морозної ночі', '霜夜のスノーベリー', 'Bacca di Neve della Notte Gelida', 'Śnieżna Jagoda Mroźnej Nocy', 'Baga de Neve da Noite Gélida', 'Ayazlı Gece Kar Meyvesi', 'สโนว์เบอร์รีราตรีน้ำค้างแข็ง'],
    '103004': ['曜夜甜心', 'Midnight Sweetheart', 'Dulzura de Medianoche', 'Douceur de Minuit', 'Kekasih Tengah Malam', 'Mitternachtsliebling', '한밤의 스위트하트', '曜夜甜心', 'Полуночная сладость', 'Опівнічна солодкість', '曜夜のスイートハート', 'Dolcezza di Mezzanotte', 'Północna Słodycz', 'Doçura da Meia-Noite', 'Gece Yarısı Tatlısı', 'หวานใจยามเที่ยงคืน'],
}
SETS = [('104305', '104301', '5304305', 'epic'), ('104504', '104502', '5304504', 'epic'), ('104206', '104205', '5304206', 'epic'),
        ('103003', '103001', '5303003', 'legend'), ('103004', '103001', '5303004', 'legend')]
EPIC = ['史诗', 'Epic', 'Épico', 'Épique', 'Epik', 'Episch', '에픽', '史詩', 'Эпический', 'Епік', 'エピック', 'Epico', 'Epicka', 'Épico', 'Epik', 'อีพิค']
LEGEND = ['传说', 'Legendary', 'Legendario', 'Légendaire', 'Legenda', 'Legendär', '전설', '傳說', 'Легендарный', 'Легендарний', '伝説', 'Leggendario', 'Legendarny', 'Lendário', 'Efsanevi', 'ตำนาน']
NO_SOURCE = ['暂无获取渠道', 'No available sources', 'No hay fuentes disponibles', 'Aucune source disponible', 'Belum ada cara untuk mendapatkan', 'Keine verfügbaren Quellen', '획득 경로 없음', '暫無獲取渠道', 'Нет доступных источников', 'Немає доступних джерел', '入手手段なし', 'Nessuna fonte disponibile', 'Brak dostępnych źródeł', 'Nenhuma fonte disponível', 'Elde etme kanalı yok', 'ไม่มีช่องทางรับได้ในขณะนี้']
HINT_PACK = ['可通过圣夜松翠换装礼包获取', 'Available in the Holy Night Pine Outfit Pack.', 'Disponible en el paquete de atuendo Pino de Nochebuena.', 'Disponible dans le pack de tenue Pin de la Nuit Sainte.', 'Tersedia di Paket Busana Pinus Malam Suci.', 'Im Outfit-Paket „Tanne der Heiligen Nacht“ erhältlich.', '성야의 소나무 의상 패키지에서 획득할 수 있습니다.', '可透過聖夜松翠換裝禮包取得', 'Доступно в наборе нарядов «Сосна Святой ночи».', 'Доступно в наборі вбрання «Сосна Святої ночі».', '聖夜松翠着せ替えパックで入手できます。', 'Disponibile nel pacchetto abito Pino della Notte Santa.', 'Dostępne w pakiecie stroju Sosna Świętej Nocy.', 'Disponível no pacote de traje Pinho da Noite Santa.', 'Kutsal Gece Çamı Kıyafet Paketi’nde bulunur.', 'รับได้จากแพ็กชุดสนแห่งคืนศักดิ์สิทธิ์']
HINT_XMAS = ['可通过圣诞活动获取', 'Available in Christmas events.', 'Disponible en los eventos de Navidad.', 'Disponible lors des événements de Noël.', 'Tersedia di event Natal.', 'In Weihnachts-Events erhältlich.', '크리스마스 이벤트에서 획득할 수 있습니다.', '可透過聖誕活動取得', 'Доступно в рождественских событиях.', 'Доступно в різдвяних подіях.', 'クリスマスイベントで入手できます。', 'Disponibile negli eventi di Natale.', 'Dostępne w wydarzeniach świątecznych.', 'Disponível nos eventos de Natal.', 'Noel etkinliklerinde bulunur.', 'รับได้จากกิจกรรมคริสต์มาส']
PACK = ['圣夜松翠换装礼包', 'Holy Night Pine Outfit Pack', 'Paquete de atuendo Pino de Nochebuena', 'Pack de tenue Pin de la Nuit Sainte', 'Paket Busana Pinus Malam Suci', 'Outfit-Paket „Tanne der Heiligen Nacht“', '성야의 소나무 의상 패키지', '聖夜松翠換裝禮包', 'Набор нарядов «Сосна Святой ночи»', 'Набір вбрання «Сосна Святої ночі»', '聖夜松翠着せ替えパック', 'Pacchetto abito Pino della Notte Santa', 'Pakiet stroju Sosna Świętej Nocy', 'Pacote de traje Pinho da Noite Santa', 'Kutsal Gece Çamı Kıyafet Paketi', 'แพ็กชุดสนแห่งคืนศักดิ์สิทธิ์']
PAREN = [('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')')]

def chroma_item_desc(n):
    return [f'使用后可永久解锁皮肤：{n[0]}。', f'Permanently unlocks the skin: {n[1]}.', f'Desbloquea permanentemente la apariencia: {n[2]}.',
            f'Débloque définitivement l’apparence : {n[3]}.', f'Membuka skin secara permanen: {n[4]}.', f'Schaltet den Skin dauerhaft frei: {n[5]}.',
            f'스킨을 영구적으로 해제합니다: {n[6]}.', f'使用後可永久解鎖皮膚：{n[7]}。', f'Навсегда открывает облик: {n[8]}.',
            f'Назавжди відкриває образ: {n[9]}.', f'スキン「{n[10]}」を永久に解放します。', f'Sblocca permanentemente la skin: {n[11]}.',
            f'Odblokowuje na stałe skórkę: {n[12]}.', f'Desbloqueia permanentemente a aparência: {n[13]}.', f'Şu kostümü kalıcı olarak açar: {n[14]}.',
            f'ปลดล็อกสกินถาวร: {n[15]}']

def row(key, vals, width=28):
    assert len(vals) == 16 and all(v and '\t' not in v and '\n' not in v for v in vals), key
    vals = ['"' + v.replace('"', '""') + '"' if '"' in v else v for v in vals]
    f = [key, 'AI', ''] + vals
    return '\t'.join(f + [''] * (width - len(f)))

def build():
    rows = []
    for sid, base, item, tier in SETS:
        name = [BASE[base][i] + PAREN[i][0] + CH[sid][i] + PAREN[i][1] for i in range(16)]
        rows.append(row(f'TXT_HeroSkin_Name_{sid}|TXT_Item_Name_{item}', name))
        rows.append(row(f'TXT_HeroSkin_CollectTxt_{sid}', EPIC if tier == 'epic' else LEGEND))
        rows.append(row(f'TXT_Item_Desc_{item}', chroma_item_desc(name)))
        rows.append(row(f'TXT_Item_ObtainTips_{item}', NO_SOURCE))
        rows.append(row(f'TXT_HeroSkinChroma_{sid}', CH[sid]))
        rows.append(row(f'TXT_HeroSkinChroma_{sid}_UnlockHint', HINT_PACK if sid == '104305' else HINT_XMAS))
    rows.append(row('TXT_Pack_Name_2081008|TXT_ActvOnline_ActvName_106154', PACK))
    return rows
