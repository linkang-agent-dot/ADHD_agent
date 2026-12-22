# -*- coding: utf-8 -*-
"""圣诞双至尊 Text 行（16 语种，AI 译，状态列=AI）。
列序：cn en sp fr id de kr zh ru ua jp it pl po tr th；行宽补到 28 列（与表尾现行一致）。
英雄译名照现役：赛米拉=Samira（印尼 Semira、韩 세밀라），爱莉希雅=Alicia。
"""
L = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']

HERO = {
    'samira': ['赛米拉', 'Samira', 'Samira', 'Samira', 'Semira', 'Samira', '세밀라', '賽米拉', 'Самира', 'Саміра', 'サミラ', 'Samira', 'Samira', 'Samira', 'Samira', 'ซามิรา'],
    'elysia': ['爱莉希雅', 'Alicia', 'Alicia', 'Alicia', 'Alicia', 'Alicia', '앨리시아', '愛莉希雅', 'Алисия', 'Алісія', 'アリシア', 'Alicia', 'Alicia', 'Alicia', 'Alicia', 'อาลีเซีย'],
}
# 皮肤称号
T = {
    '霜银': ['霜银', 'Frost Silver', 'Plata Escarcha', 'Argent Givré', 'Perak Embun Beku', 'Frostsilber', '서리 은빛', '霜銀', 'Морозное серебро', 'Морозне срібло', '霜銀', 'Argento Brina', 'Mroźne Srebro', 'Prata Gélida', 'Ayaz Gümüşü', 'เงินน้ำค้างแข็ง'],
    '圣夜狂猎女王': ['圣夜狂猎女王', 'Holy Night Wild Hunt Queen', 'Reina de la Cacería Salvaje de Nochebuena', 'Reine de la Chasse Sauvage de la Nuit Sainte', 'Ratu Perburuan Liar Malam Suci', 'Königin der Wilden Jagd der Heiligen Nacht', '성야의 와일드 헌트 여왕', '聖夜狂獵女王', 'Королева Дикой охоты Святой ночи', 'Королева Дикого полювання Святої ночі', '聖夜狂猟の女王', 'Regina della Caccia Selvaggia della Notte Santa', 'Królowa Dzikiego Gonu Świętej Nocy', 'Rainha da Caçada Selvagem da Noite Santa', 'Kutsal Gece Vahşi Av Kraliçesi', 'ราชินีล่าอสูรแห่งคืนศักดิ์สิทธิ์'],
    '圣夜绯骑': ['圣夜绯骑', 'Holy Night Crimson Knight', 'Caballera Carmesí de Nochebuena', 'Chevalière Pourpre de la Nuit Sainte', 'Ksatria Merah Malam Suci', 'Purpurritterin der Heiligen Nacht', '성야의 진홍 기사', '聖夜緋騎', 'Багряная рыцарша Святой ночи', 'Багряна лицарка Святої ночі', '聖夜緋騎', 'Cavaliera Cremisi della Notte Santa', 'Szkarłatna Rycerka Świętej Nocy', 'Cavaleira Carmesim da Noite Santa', 'Kutsal Gece Kızıl Şövalyesi', 'อัศวินชาดแห่งคืนศักดิ์สิทธิ์'],
    '曜夜猎王': ['曜夜猎王', 'Midnight Hunt Sovereign', 'Soberana Cazadora de Medianoche', 'Souveraine Chasseresse de Minuit', 'Penguasa Perburuan Tengah Malam', 'Mitternachts-Jagdherrscherin', '한밤의 사냥 군주', '曜夜獵王', 'Владычица полуночной охоты', 'Володарка опівнічного полювання', '曜夜の狩王', 'Sovrana della Caccia di Mezzanotte', 'Władczyni Północnych Łowów', 'Soberana da Caçada da Meia-Noite', 'Gece Yarısı Av Hükümdarı', 'จ้าวแห่งการล่ายามเที่ยงคืน'],
    '冬日公主': ['冬日公主', 'Winter Princess', 'Princesa Invernal', "Princesse de l'Hiver", 'Putri Musim Dingin', 'Winterprinzessin', '겨울 공주', '冬日公主', 'Зимняя принцесса', 'Зимова принцеса', '冬の姫君', "Principessa d'Inverno", 'Zimowa Księżniczka', 'Princesa do Inverno', 'Kış Prensesi', 'เจ้าหญิงฤดูหนาว'],
    '永冬女神': ['永冬女神', 'Eternal Winter Goddess', 'Diosa del Invierno Eterno', "Déesse de l'Hiver Éternel", 'Dewi Musim Dingin Abadi', 'Göttin des Ewigen Winters', '영원한 겨울의 여신', '永冬女神', 'Богиня вечной зимы', 'Богиня вічної зими', '永冬の女神', "Dea dell'Inverno Eterno", 'Bogini Wiecznej Zimy', 'Deusa do Inverno Eterno', 'Ebedi Kış Tanrıçası', 'เทพีแห่งเหมันต์นิรันดร์'],
    '极夜星冕': ['极夜星冕', 'Polar Night Star Crown', 'Corona Estelar de la Noche Polar', 'Couronne Stellaire de la Nuit Polaire', 'Mahkota Bintang Malam Kutub', 'Sternenkrone der Polarnacht', '극야의 별 왕관', '極夜星冕', 'Звёздный венец полярной ночи', 'Зоряний вінець полярної ночі', '極夜の星冠', 'Corona Stellare della Notte Polare', 'Gwiezdna Korona Nocy Polarnej', 'Coroa Estelar da Noite Polar', 'Kutup Gecesi Yıldız Tacı', 'มงกุฎดาราแห่งราตรีขั้วโลก'],
    '圣夜翡翠': ['圣夜翡翠', 'Holy Night Emerald', 'Esmeralda de Nochebuena', 'Émeraude de la Nuit Sainte', 'Zamrud Malam Suci', 'Smaragd der Heiligen Nacht', '성야의 에메랄드', '聖夜翡翠', 'Изумруд Святой ночи', 'Смарагд Святої ночі', '聖夜の翡翠', 'Smeraldo della Notte Santa', 'Szmaragd Świętej Nocy', 'Esmeralda da Noite Santa', 'Kutsal Gece Zümrüdü', 'มรกตแห่งคืนศักดิ์สิทธิ์'],
}
SUP_SUFFIX = ['·至尊', ' (Supreme)', ' (Supremo)', ' (Suprême)', ' (Tertinggi)', ' (Supreme)', ' (최상급)', '·至尊', ' (Высшее)', ' (Вища)', '・至尊', ' (Supremo)', ' (Najwyższa)', ' (Supremo)', ' (Yüce)', ' (สูงสุด)']
SEP = ['·', ' - ', ' - ', ' - ', ' - ', ' - ', ' - ', '·', ' - ', ' - ', '・', ' - ', ' - ', ' - ', ' - ', ' - ']

def skin_name(title, hero, supreme):
    return [T[title][i] + SEP[i] + HERO[hero][i] + (SUP_SUFFIX[i] if supreme else '') for i in range(16)]

LEGEND = ['传说', 'Legendary', 'Legendario', 'Légendaire', 'Legenda', 'Legendär', '전설', '傳說', 'Легендарный', 'Легендарний', '伝説', 'Leggendario', 'Legendarny', 'Lendário', 'Efsanevi', 'ตำนาน']
SUPREME = ['至尊', 'Supreme', 'Supremo', 'Suprême', 'Tertinggi', 'Überragend', '최상급', '至尊', 'Высший', 'Вищий', '至高', 'Supremo', 'Najwyższy', 'Supremo', 'Yüce', 'สูงสุด']
PERMANENT = ['永久', 'Permanent', 'Permanente', 'Permanent', 'Permanen', 'Dauerhaft', '영원', '永久', 'Постоянный', 'Постійний', '永久', 'Permanente', 'Stały', 'Permanente', 'Kalıcı', 'ถาวร']
NO_SOURCE = ['暂无获取渠道', 'No available sources', 'No hay fuentes disponibles', 'Aucune source disponible', 'Belum ada cara untuk mendapatkan', 'Keine verfügbaren Quellen', '획득 경로 없음', '暫無獲取渠道', 'Нет доступных источников', 'Немає доступних джерел', '入手手段なし', 'Nessuna fonte disponibile', 'Brak dostępnych źródeł', 'Nenhuma fonte disponível', 'Elde etme kanalı yok', 'ไม่มีช่องทางรับได้ในขณะนี้']
XMAS_EVENT = ['圣诞活动获取', 'Obtain from Christmas events', 'Se obtiene en los eventos de Navidad', 'Obtenu lors des événements de Noël', 'Didapat dari event Natal', 'In Weihnachts-Events erhältlich', '크리스마스 이벤트에서 획득', '聖誕活動獲取', 'Можно получить в рождественских событиях', 'Можна отримати в різдвяних подіях', 'クリスマスイベントで入手', 'Si ottiene negli eventi di Natale', 'Do zdobycia w wydarzeniach świątecznych', 'Obtido nos eventos de Natal', 'Noel etkinliklerinden elde edilir', 'รับได้จากกิจกรรมคริสต์มาส']
XMAS_CELEB = ['圣诞庆典获取', 'Christmas Celebration reward', 'Recompensa de la Celebración de Navidad', 'Récompense de la Célébration de Noël', 'Hadiah Perayaan Natal', 'Belohnung der Weihnachtsfeier', '크리스마스 축제에서 획득', '聖誕慶典獲取', 'Награда рождественского праздника', 'Нагорода різдвяного свята', 'クリスマス祝祭で入手', 'Ricompensa della Celebrazione di Natale', 'Nagroda z Obchodów Bożego Narodzenia', 'Recompensa da Celebração de Natal', 'Noel Kutlaması ödülü', 'รางวัลจากงานฉลองคริสต์มาส']

def legend_item_desc(hero, title):
    h, t = HERO[hero], T[title]
    return [f'使用后可获得{h[0]}皮肤——{t[0]}。', f'Unlocks the {h[1]} skin —— {t[1]}.', f'Desbloquea la skin de {h[2]} —— {t[2]}.',
            f'Débloque le skin {h[3]} —— {t[3]}.', f'Menggunakan akan mendapatkan skin {h[4]} — {t[4]}.', f'Schaltet den {h[5]}-Skin frei —— {t[5]}.',
            f'사용 시 {h[6]} 스킨—{t[6]}을(를) 획득할 수 있습니다.', f'使用後可獲得{h[7]}皮膚——{t[7]}。', f'Разблокирует облик героини {h[8]} — {t[8]}.',
            f'Розблоковує скін героїні {h[9]} —— {t[9]}.', f'使用すると{h[10]}のスキン——{t[10]}を獲得します。', f'Sblocca la skin di {h[11]} — {t[11]}.',
            f'Odblokowuje skórkę postaci {h[12]} — {t[12]}.', f'Desbloqueia a skin de {h[13]} —— {t[13]}.', f'{h[14]} kostümünü açar —— {t[14]}.',
            f'ปลดล็อกสกิน{h[15]} — {t[15]}']

def chroma_item_desc(name):
    n = name
    return [f'使用后可永久解锁皮肤：{n[0]}。', f'Permanently unlocks the skin: {n[1]}.', f'Desbloquea permanentemente la apariencia: {n[2]}.',
            f'Débloque définitivement l’apparence : {n[3]}.', f'Membuka skin secara permanen: {n[4]}.', f'Schaltet den Skin dauerhaft frei: {n[5]}.',
            f'스킨을 영구적으로 해제합니다: {n[6]}.', f'使用後可永久解鎖皮膚：{n[7]}。', f'Навсегда открывает облик: {n[8]}.',
            f'Назавжди відкриває образ: {n[9]}.', f'スキン「{n[10]}」を永久に解放します。', f'Sblocca permanentemente la skin: {n[11]}.',
            f'Odblokowuje na stałe skórkę: {n[12]}.', f'Desbloqueia permanentemente a aparência: {n[13]}.', f'Şu kostümü kalıcı olarak açar: {n[14]}.',
            f'ปลดล็อกสกินถาวร: {n[15]}']

ADV = ['高级皮肤', 'Advanced Skin', 'Skin Avanzada', 'Skin avancé', 'Skin Lanjutan', 'Fortgeschrittener Skin', '고급 스킨', '高級皮膚', 'Улучшенный облик', 'Покращений вигляд', '上級スキン', 'Skin Avanzata', 'Zaawansowana Skórka', 'Skin Avançada', 'İleri Kostüm', 'สกินระดับสูง']
FRAME = ['主题头像框', 'Themed Avatar Frame', 'Marco de Avatar Temático', "Cadre d'avatar thématique", 'Bingkai Avatar Bertema', 'Themen-Avatarrahmen', '테마 아바타 프레임', '主題頭像框', 'Тематическая рамка аватара', 'Тематична рамка аватара', 'テーマアイコンフレーム', 'Cornice Avatar Tematica', 'Tematyczna Ramka Awatara', 'Moldura de Avatar Temática', 'Temalı Avatar Çerçevesi', 'กรอบอวาตาร์ธีม']
COMP_SEP = ['·', ' - ', ' - ', ' - ', ' - ', ' - ', '·', '·', ' - ', ' - ', '・', ' - ', ' - ', ' - ', ' - ', ' - ']

def comp_name(title, what):
    return [T[title][i] + COMP_SEP[i] + what[i] for i in range(16)]

def comp_desc(setname, kind):
    s = setname
    if kind == 'skin':
        tail = ['获得后自动解锁至尊形态皮肤。', 'Automatically unlocks the Supreme form skin once obtained.', 'Al obtenerlo, desbloquea automáticamente la skin de forma Suprema.',
                'Débloque automatiquement le skin de forme suprême une fois obtenu.', 'Setelah didapat, skin bentuk Tertinggi akan terbuka secara otomatis.',
                'Schaltet nach Erhalt automatisch den Supreme-Form-Skin frei.', '획득하면 최상급 형태 스킨이 자동으로 해금됩니다.', '獲得後自動解鎖至尊形態皮膚。',
                'После получения автоматически открывает облик высшей формы.', 'Після отримання автоматично відкриває вигляд найвищої форми.',
                '入手すると至尊形態スキンが自動で解放されます。', 'Una volta ottenuto, sblocca automaticamente la skin della forma Suprema.',
                'Po zdobyciu automatycznie odblokowuje skórkę formy Najwyższej.', 'Ao ser obtido, desbloqueia automaticamente a skin da forma Suprema.',
                'Elde edildiğinde Yüce form kostümü otomatik olarak açılır.', 'เมื่อได้รับจะปลดล็อกสกินร่างสูงสุดโดยอัตโนมัติ']
    else:
        tail = ['获得后自动解锁主题头像框。', 'Automatically unlocks the Themed Avatar Frame once obtained.', 'Al obtenerlo, desbloquea automáticamente el Marco de Avatar Temático.',
                "Débloque automatiquement le cadre d'avatar thématique une fois obtenu.", 'Setelah didapat, Bingkai Avatar Bertema akan terbuka secara otomatis.',
                'Schaltet nach Erhalt automatisch den Themen-Avatarrahmen frei.', '획득하면 테마 아바타 프레임이 자동으로 해금됩니다.', '獲得後自動解鎖主題頭像框。',
                'После получения автоматически открывает тематическую рамку аватара.', 'Після отримання автоматично відкриває тематичну рамку аватара.',
                '入手するとテーマアイコンフレームが自動で解放されます。', 'Una volta ottenuto, sblocca automaticamente la Cornice Avatar Tematica.',
                'Po zdobyciu automatycznie odblokowuje Tematyczną Ramkę Awatara.', 'Ao ser obtido, desbloqueia automaticamente a Moldura de Avatar Temática.',
                'Elde edildiğinde Temalı Avatar Çerçevesi otomatik olarak açılır.', 'เมื่อได้รับจะปลดล็อกกรอบอวาตาร์ธีมโดยอัตโนมัติ']
    head = [f'「{s[0]}」至尊套装组件。', f'{s[1]} Supreme Set component. ', f'Componente del Conjunto Supremo «{s[2]}». ',
            f'Composant de la Panoplie Suprême « {s[3]} ». ', f'Komponen Set Tertinggi «{s[4]}». ', f'Bestandteil des Supreme-Sets „{s[5]}“. ',
            f'「{s[6]}」 최상급 세트 부품. ', f'「{s[7]}」至尊套裝組件。', f'Компонент высшего набора «{s[8]}». ', f'Компонент найвищого набору «{s[9]}». ',
            f'「{s[10]}」至尊セットのパーツ。', f'Componente del Set Supremo «{s[11]}». ', f'Element Zestawu Najwyższego „{s[12]}”. ',
            f'Componente do Conjunto Supremo «{s[13]}». ', f'{s[14]} Yüce Set parçası. ', f'ชิ้นส่วนเซ็ตสูงสุด «{s[15]}» ']
    return [head[i] + tail[i] for i in range(16)]

PLATE_P = {
    'samira': ['狂猎', 'Wild Hunt', 'de la Cacería Salvaje', 'de la Chasse Sauvage', 'Perburuan Liar', 'Wilde-Jagd-', '광렵', '狂獵', 'Дикой охоты', 'Дикого полювання', '狂猟', 'della Caccia Selvaggia', 'Dzikiego Gonu', 'da Caçada Selvagem', 'Vahşi Av', 'ล่าอสูร'],
    'elysia': ['永冬', 'Eternal Winter', 'del Invierno Eterno', "de l'Hiver Éternel", 'Musim Dingin Abadi', 'Ewiger-Winter-', '영원한 겨울', '永冬', 'вечной зимы', 'вічної зими', '永冬', "dell'Inverno Eterno", 'Wiecznej Zimy', 'do Inverno Eterno', 'Ebedi Kış', 'เหมันต์นิรันดร์'],
}
TIER_W = {  # 每语种：璀璨/黄金/白银
    'cn': ['璀璨冠', '黄金冠', '白银冠'], 'en': ['Radiant', 'Golden', 'Silver'], 'sp': ['Radiante', 'Dorada', 'Plateada'],
    'fr': ['Radieuse', 'Dorée', 'Argentée'], 'id': ['Cemerlang', 'Emas', 'Perak'], 'de': ['Strahlende', 'Goldene', 'Silberne'],
    'kr': ['찬란한', '황금', '백은'], 'zh': ['璀璨冠', '黃金冠', '白銀冠'], 'ru': ['Сияющая', 'Золотая', 'Серебряная'],
    'ua': ['Сяйна', 'Золота', 'Срібна'], 'jp': ['煌耀冠', '黄金冠', '白銀冠'], 'it': ['Radiosa', 'Dorata', 'Argentata'],
    'pl': ['Promienna', 'Złota', 'Srebrna'], 'po': ['Radiante', 'Dourada', 'Prateada'], 'tr': ['Işıltılı', 'Altın', 'Gümüş'],
    'th': ['เจิดจ้า', 'ทองคำ', 'เงิน'],
}

def plate_name(hero, t):
    P = PLATE_P[hero]; w = {k: v[t] for k, v in TIER_W.items()}
    return [f'{P[0]}·{w["cn"]}', f'{w["en"]} {P[1]} Crown', f'Corona {w["sp"]} {P[2]}', f'Couronne {w["fr"]} {P[3]}', f'Mahkota {P[4]} {w["id"]}',
            f'{w["de"]} {P[5]}Krone', f'{P[6]} {w["kr"]} 왕관', f'{P[7]}·{w["zh"]}', f'{w["ru"]} корона {P[8]}', f'{w["ua"]} корона {P[9]}',
            f'{P[10]}・{w["jp"]}', f'Corona {w["it"]} {P[11]}', f'{w["pl"]} Korona {P[12]}', f'Coroa {w["po"]} {P[13]}', f'{w["tr"]} {P[14]} Tacı',
            f'มงกุฎ{P[15]}{w["th"]}']

PLATE_SUFFIX = ['（铭牌）', ' (Nameplate)', ' (Placa)', ' (Plaque)', ' (Papan Nama)', ' (Namensschild)', ' (명패)', '（銘牌）', ' (Табличка)', ' (Табличка)', '（ネームプレート）', ' (Targa)', ' (Tabliczka)', ' (Placa)', ' (İsimlik)', ' (ป้ายชื่อ)']
TIER_LOW = [['璀璨', 'radiant', 'Radiante', 'radieux', 'Cemerlang', 'Strahlend', '찬란한', '璀璨', 'сияющий', 'сяйний', '煌耀', 'radioso', 'promienny', 'radiante', 'ışıltılı', 'เจิดจ้า'],
            ['黄金', 'golden', 'Dorado', 'doré', 'Emas', 'Gold', '황금', '黃金', 'золотой', 'золотий', '黄金', 'dorato', 'złoty', 'dourado', 'altın', 'ทองคำ'],
            ['白银', 'silver', 'Plateado', 'argenté', 'Perak', 'Silber', '백은', '白銀', 'серебряный', 'срібний', '白銀', 'argentato', 'srebrny', 'prateado', 'gümüş', 'เงิน']]

def plate_desc(t):
    w = TIER_LOW[t]
    return [f'使用后可获得传说级铭牌。圣诞庆典的荣耀印记，{w[0]}档。', f'Use to unlock a legendary nameplate. A mark of glory from the Christmas Celebration ({w[1]} tier).',
            f'Úsalo para desbloquear una placa legendaria. Una marca de gloria de la Celebración de Navidad (nivel {w[2]}).',
            f'À utiliser pour débloquer une plaque légendaire. Une marque de gloire de la Célébration de Noël (palier {w[3]}).',
            f'Gunakan untuk membuka papan nama legendaris. Tanda kejayaan dari Perayaan Natal (tingkat {w[4]}).',
            f'Schaltet ein legendäres Namensschild frei. Ein Ruhmeszeichen der Weihnachtsfeier (Stufe {w[5]}).',
            f'사용하면 전설 등급 명패를 해제합니다. 크리스마스 축제의 영광스러운 증표, {w[6]} 등급.', f'使用後可獲得傳說級銘牌。聖誕慶典的榮耀印記，{w[7]}檔。',
            f'Используйте, чтобы открыть легендарную табличку. Знак славы рождественского праздника, {w[8]} уровень.',
            f'Використайте, щоб відкрити легендарну табличку. Знак слави різдвяного свята, {w[9]} рівень.',
            f'使用すると伝説級のネームプレートを解放します。クリスマス祝祭の栄光の証、{w[10]}ランク。',
            f'Usalo per sbloccare una targa leggendaria. Un segno di gloria della Celebrazione di Natale (livello {w[11]}).',
            f'Użyj, aby odblokować legendarną tabliczkę. Znak chwały z Obchodów Bożego Narodzenia (poziom {w[12]}).',
            f'Use para desbloquear uma placa lendária. Uma marca de glória da Celebração de Natal (nível {w[13]}).',
            f'Efsanevi bir isimliğin kilidini açmak için kullan. Noel Kutlaması\'nın şan nişanı, {w[14]} kademe.',
            f'ใช้เพื่อปลดล็อกป้ายชื่อระดับตำนาน เครื่องหมายแห่งเกียรติยศจากงานฉลองคริสต์มาส ระดับ{w[15]}']

FRAME_N = {
    'samira': ['狂猎冠环', 'Wild Hunt Crown Halo', 'Aureola Corona de la Cacería Salvaje', 'Halo Couronne de la Chasse Sauvage', 'Lingkaran Mahkota Perburuan Liar', 'Kronenring der Wilden Jagd', '광렵의 왕관 고리', '狂獵冠環', 'Венечное кольцо Дикой охоты', 'Вінцеве кільце Дикого полювання', '狂猟の冠リング', 'Aureola Corona della Caccia Selvaggia', 'Koronna Aureola Dzikiego Gonu', 'Auréola Coroa da Caçada Selvagem', 'Vahşi Av Taç Halesi', 'วงแหวนมงกุฎล่าอสูร'],
    'elysia': ['永冬霜环', 'Eternal Winter Frost Halo', 'Aureola Escarcha del Invierno Eterno', "Halo Givré de l'Hiver Éternel", 'Lingkaran Embun Beku Musim Dingin Abadi', 'Frostring des Ewigen Winters', '영원한 겨울의 서리 고리', '永冬霜環', 'Морозное кольцо вечной зимы', 'Морозне кільце вічної зими', '永冬の霜リング', "Aureola di Brina dell'Inverno Eterno", 'Mroźna Aureola Wiecznej Zimy', 'Auréola Gélida do Inverno Eterno', 'Ebedi Kış Ayaz Halesi', 'วงแหวนน้ำค้างแข็งเหมันต์นิรันดร์'],
}
BASE_HINT = ['集齐至尊套装后解锁', 'Unlocks after collecting the full Supreme Set.', 'Se desbloquea al reunir el Conjunto Supremo completo.',
             'Se débloque après avoir réuni la Panoplie Suprême complète.', 'Terbuka setelah mengumpulkan Set Tertinggi lengkap.',
             'Wird nach dem Sammeln des kompletten Supreme-Sets freigeschaltet.', '최상급 세트를 모두 모으면 해금됩니다.', '集齊至尊套裝後解鎖',
             'Открывается после сбора полного высшего набора.', 'Відкривається після збору повного найвищого набору.',
             '至尊セットをすべて集めると解放されます。', 'Si sblocca dopo aver raccolto il Set Supremo completo.',
             'Odblokowuje się po zebraniu pełnego Zestawu Najwyższego.', 'Desbloqueia após reunir o Conjunto Supremo completo.',
             'Yüce Set tamamlandığında açılır.', 'ปลดล็อกเมื่อสะสมเซ็ตสูงสุดครบ']
CHROMA_HINT = ['可通过圣诞活动获取', 'Available in Christmas events.', 'Disponible en los eventos de Navidad.', 'Disponible lors des événements de Noël.',
               'Tersedia di event Natal.', 'In Weihnachts-Events erhältlich.', '크리스마스 이벤트에서 획득할 수 있습니다.', '可透過聖誕活動取得',
               'Доступно в рождественских событиях.', 'Доступно в різдвяних подіях.', 'クリスマスイベントで入手できます。',
               'Disponibile negli eventi di Natale.', 'Dostępne w wydarzeniach świątecznych.', 'Disponível nos eventos de Natal.',
               'Noel etkinliklerinde bulunur.', 'รับได้จากกิจกรรมคริสต์มาส']

TITLE_OF = {'101706': ('霜银', False), '101707': ('圣夜狂猎女王', True), '101708': ('圣夜绯骑', True), '101709': ('曜夜猎王', True),
            '104006': ('冬日公主', False), '104007': ('永冬女神', True), '104008': ('极夜星冕', True), '104009': ('圣夜翡翠', True)}

def row(key, vals, width=28):
    assert len(vals) == 16 and all(v and '\t' not in v and '\n' not in v for v in vals), key
    vals = ['"' + v.replace('"', '""') + '"' if '"' in v else v for v in vals]
    f = [key, 'AI', ''] + vals
    return '\t'.join(f + [''] * (width - len(f)))

def build_text_rows(HEROES, NAMES):
    rows = []
    for ch, h in HEROES.items():
        sids = [h['legend'], h['sup']] + h['chroma']
        for sid in sids:
            title, sup = TITLE_OF[sid]
            nm = skin_name(title, ch, sup)
            assert nm[0] == NAMES[sid], (nm[0], NAMES[sid])
            rows.append(row(f'TXT_HeroSkin_Name_{sid}', nm))
            rows.append(row(f'TXT_HeroSkin_CollectTxt_{sid}', SUPREME if sup else LEGEND))
        # 道具：传说皮
        lt = TITLE_OF[h['legend']][0]
        rows.append(row(f'TXT_Item_Name_{h["item_legend"]}', skin_name(lt, ch, False)))
        rows.append(row(f'TXT_Item_Desc_{h["item_legend"]}', legend_item_desc(ch, lt)))
        rows.append(row(f'TXT_Item_ObtainTips_{h["item_legend"]}', NO_SOURCE))
        # 道具：换装
        for k, cid in enumerate(h['chroma']):
            nm = skin_name(TITLE_OF[cid][0], ch, True)
            rows.append(row(f'TXT_Item_Name_{h["item_chroma"][k]}', nm))
            rows.append(row(f'TXT_Item_Desc_{h["item_chroma"][k]}', chroma_item_desc(nm)))
            rows.append(row(f'TXT_Item_ObtainTips_{h["item_chroma"][k]}', NO_SOURCE))
        # 道具：至尊组件
        st = TITLE_OF[h['sup']][0]
        setname = skin_name(st, ch, False)
        rows.append(row(f'TXT_Item_Name_{h["item_comp"]}', comp_name(st, ADV)))
        rows.append(row(f'TXT_Item_Desc_{h["item_comp"]}', comp_desc(setname, 'skin')))
        rows.append(row(f'TXT_Item_ObtainTips_{h["item_comp"]}', NO_SOURCE))
        rows.append(row(f'TXT_Item_Name_{h["item_frame"]}', comp_name(st, FRAME)))
        rows.append(row(f'TXT_Item_Desc_{h["item_frame"]}', comp_desc(setname, 'frame')))
        rows.append(row(f'TXT_Item_ObtainTips_{h["item_frame"]}', NO_SOURCE))
        # 铭牌 3 品质：道具 + PlayerTitle
        for t in range(3):
            pn = plate_name(ch, t)
            iid, tid = h['title_items'][t], h['titles'][t]
            rows.append(row(f'TXT_Item_Name_{iid}', [pn[i] + PLATE_SUFFIX[i] for i in range(16)]))
            rows.append(row(f'TXT_Item_Desc_{iid}', plate_desc(t)))
            rows.append(row(f'TXT_Item_ObtainTips_{iid}', XMAS_EVENT))
            rows.append(row(f'TXT_Item_Subtitle_{iid}', PERMANENT))
            rows.append(row(f'TXT_PlayerTitle_Name_{tid}', pn))
            rows.append(row(f'TXT_PlayerTitle_ObtainDesc_{tid}', XMAS_EVENT))
        # 头像框
        rows.append(row(f'TXT_PersonalizeAvatarFrameCfg_Name_{h["frame_id"]}', FRAME_N[ch]))
        rows.append(row(f'TXT_PersonalizeAvatarFrameCfg_SourceDesc_{h["frame_id"]}', XMAS_CELEB))
        # 换装（ChromaNameLC / UnlockHintLC 是显式 key）
        rows.append(row(f'TXT_HeroSkinChroma_{h["sup"]}_UnlockHint', BASE_HINT))
        for cid in h['chroma']:
            rows.append(row(f'TXT_HeroSkinChroma_{cid}', T[TITLE_OF[cid][0]]))
            rows.append(row(f'TXT_HeroSkinChroma_{cid}_UnlockHint', CHROMA_HINT))
    return rows
