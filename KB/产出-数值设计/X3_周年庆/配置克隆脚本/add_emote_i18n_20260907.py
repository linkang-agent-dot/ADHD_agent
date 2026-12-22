# -*- coding: utf-8 -*-
"""26周年庆·表情阶梯礼包 i18n（16 语，直写 tsv 真源）。

☠ 直写 tsv 建的 key **不要再跑 CompositeI18n 扫描**（会被标回"新增"重翻，见 skill 陷阱 6）。
列位：[0]keys(多 key 用 | 打包) [1]校对结果 [2]中文修改备份 [3]cn [4]en [5]sp [6]fr [7]id
      [8]de [9]kr [10]zh [11]ru [12]ua [13]jp [14]it [15]pl [16]po [17]tr [18]th  (共 27 列)
含英文双引号的 cell 沿用表内既有 CSV 转义写法：整体加引号 + 内层引号翻倍。
术语抄自：TXT_Item_Name_1226(周年庆典钥匙) / 51043(信物-凌霜) / 51014(信物-柳柳)
          / 15476(喝彩表情，句式模板) / 103104+81323(门票阶梯，礼包名与描述句式)
"""
import io, os, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TSV = r"C:/x3/gdconfig-emote-pack/tsv/i18n/Text__Text.tsv"
NCOL = 27
L = ["cn", "en", "sp", "fr", "id", "de", "kr", "zh", "ru", "ua", "jp", "it", "pl", "po", "tr", "th"]

ROWS = [
    # ---- 活动名（与礼包名同文，走同一套译法）----
    ("TXT_ActvOnline_ActvName_103105|TXT_Pack_Name_81326|TXT_Pack_Name_81327|TXT_Pack_Name_81328", [
        "周年表情特惠",
        "Anniversary Emote Deal",
        "Oferta de Emoticonos del Aniversario",
        "Offre d'Émoticônes de l'Anniversaire",
        "Promo Emote Anniversary",
        "Jubiläums-Emote-Angebot",
        "주년 이모티콘 특가",
        "週年表情特惠",
        "Спецпредложение к юбилею: эмодзи",
        "Спецпропозиція до ювілею: емодзі",
        "周年スタンプ特価",
        "Offerta Emote dell'Anniversario",
        "Jubileuszowa oferta emotek",
        "Oferta de Emotes do Aniversário",
        "Yıl Dönümü İfade Fırsatı",
        "ดีลอิโมตครบรอบ",
    ]),
    # ---- 活动描述 ----
    ("TXT_ActvOnline_ActvDesc_103105", [
        "限时阶梯礼包，逐档解锁凌霜与柳柳的专属聊天表情，末档送双英雄信物！",
        "Limited-time tiered packs — unlock Ling Shuang's and Willow's exclusive chat emotes tier by tier, with both heroine tokens in the final tier!",
        "¡Packs escalonados por tiempo limitado: desbloquea los emoticonos de chat exclusivos de Ling Shuang y Willow nivel a nivel, con ambas fichas de heroína en el último nivel!",
        "Packs progressifs à durée limitée : débloquez les émoticônes de discussion exclusives de Ling Shuang et Willow palier par palier, avec les deux jetons d'héroïne au dernier palier !",
        "Paket bertingkat waktu terbatas — buka emote obrolan eksklusif Ling Shuang dan Willow tahap demi tahap, dengan kedua jimat heroine di tahap terakhir!",
        "Zeitlich begrenzte Stufenpakete – schalte die exklusiven Chat-Emotes von Ling Shuang und Willow Stufe für Stufe frei, mit beiden Heldinnen-Token in der letzten Stufe!",
        "기간 한정 단계 패키지 — 링솽과 윌로우의 전용 채팅 이모티콘을 단계별로 해금하고, 마지막 단계에서 두 영웅의 증표를 받으세요!",
        "限時階梯禮包，逐檔解鎖凌霜與柳柳的專屬聊天表情，末檔送雙英雄信物！",
        "Ступенчатые наборы на ограниченное время — открывайте эксклюзивные эмодзи чата Лин Шуан и Виллоу уровень за уровнем, а на последнем уровне получите оба токена героинь!",
        "Ступеневі набори на обмежений час — відкривайте ексклюзивні емодзі чату Лін Шуан і Віллоу рівень за рівнем, а на останньому рівні отримайте обидва токени героїнь!",
        "期間限定の段階パック — 凌霜とウィローの専用チャットスタンプを段階ごとに解放、最終段階では二人のトークンをプレゼント！",
        "Pacchetti a livelli a tempo limitato: sblocca le emote di chat esclusive di Ling Shuang e Willow livello per livello, con entrambi i pegni delle eroine nell'ultimo livello!",
        "Pakiety progowe na czas ograniczony — odblokowuj ekskluzywne emotki czatu Ling Shuang i Willow stopień po stopniu, a na ostatnim stopniu odbierz oba żetony bohaterek!",
        "Pacotes em níveis por tempo limitado — desbloqueie os emotes de chat exclusivos de Ling Shuang e Willow nível a nível, com os dois símbolos das heroínas no último nível!",
        "Sınırlı süreli kademeli paketler — Ling Shuang ve Willow'un özel sohbet ifadelerini kademe kademe aç, son kademede iki kahraman nişanesini birden kap!",
        "แพ็กเกจขั้นบันไดจำกัดเวลา — ปลดล็อกอิโมตแชทสุดพิเศษของหลิงซวงและวิลโลว์ทีละขั้น และรับโทเค็นฮีโร่ทั้งสองในขั้นสุดท้าย!",
    ]),
    # ---- 三档礼包描述 ----
    ("TXT_Pack_Desc_81326", [
        "凌霜专属聊天表情【干杯】+ 周年庆典钥匙，逐档解锁！",
        "Ling Shuang's exclusive chat emote [Toast] plus Anniversary Celebration Keys — unlock tier by tier!",
        "¡Emoticono de chat exclusivo de Ling Shuang [¡Salud!] más Llaves de Celebración del Aniversario: desbloquea nivel a nivel!",
        "Émoticône de discussion exclusive de Ling Shuang [Santé] et Clés de Célébration d'anniversaire : débloquez palier par palier !",
        "Emote obrolan eksklusif Ling Shuang [Bersulang] plus Kunci Perayaan Anniversary — buka tahap demi tahap!",
        "Ling Shuangs exklusives Chat-Emote [Prost] plus Jubiläums-Festschlüssel – Stufe für Stufe freischalten!",
        "링솽 전용 채팅 이모티콘 [위하여] + 주년 축제의 열쇠 — 단계별로 해금하세요!",
        "凌霜專屬聊天表情【乾杯】+ 週年慶典鑰匙，逐檔解鎖！",
        "Эксклюзивное эмодзи чата Лин Шуан [За нас!] и ключи юбилейного праздника — открывайте уровень за уровнем!",
        "Ексклюзивне емодзі чату Лін Шуан [За нас!] і ключі ювілейного свята — відкривайте рівень за рівнем!",
        "凌霜専用チャットスタンプ「乾杯」＋周年祝祭の鍵 — 段階ごとに解放！",
        "Emote di chat esclusiva di Ling Shuang [Cin cin] più Chiavi della Festa dell'Anniversario: sblocca livello per livello!",
        "Ekskluzywna emotka czatu Ling Shuang [Na zdrowie] plus Klucze Jubileuszowego Święta — odblokowuj stopień po stopniu!",
        "Emote de chat exclusivo de Ling Shuang [Saúde] mais Chaves da Celebração do Aniversário — desbloqueie nível a nível!",
        "Ling Shuang'ın özel sohbet ifadesi [Şerefe] ve Yıl Dönümü Kutlama Anahtarları — kademe kademe aç!",
        "อิโมตแชทสุดพิเศษของหลิงซวง [ชนแก้ว] พร้อมกุญแจงานฉลองครบรอบ — ปลดล็อกทีละขั้น!",
    ]),
    ("TXT_Pack_Desc_81327", [
        "柳柳专属聊天表情【比心】+ 周年庆典钥匙，逐档解锁！",
        "Willow's exclusive chat emote [Heart Hands] plus Anniversary Celebration Keys — unlock tier by tier!",
        "¡Emoticono de chat exclusivo de Willow [Corazón con las Manos] más Llaves de Celebración del Aniversario: desbloquea nivel a nivel!",
        "Émoticône de discussion exclusive de Willow [Cœur avec les Mains] et Clés de Célébration d'anniversaire : débloquez palier par palier !",
        "Emote obrolan eksklusif Willow [Hati dari Tangan] plus Kunci Perayaan Anniversary — buka tahap demi tahap!",
        "Willows exklusives Chat-Emote [Herz mit den Händen] plus Jubiläums-Festschlüssel – Stufe für Stufe freischalten!",
        "윌로우 전용 채팅 이모티콘 [손하트] + 주년 축제의 열쇠 — 단계별로 해금하세요!",
        "柳柳專屬聊天表情【比心】+ 週年慶典鑰匙，逐檔解鎖！",
        "Эксклюзивное эмодзи чата Виллоу [Сердечко руками] и ключи юбилейного праздника — открывайте уровень за уровнем!",
        "Ексклюзивне емодзі чату Віллоу [Сердечко руками] і ключі ювілейного свята — відкривайте рівень за рівнем!",
        "ウィロー専用チャットスタンプ「ハートポーズ」＋周年祝祭の鍵 — 段階ごとに解放！",
        "Emote di chat esclusiva di Willow [Cuore con le Mani] più Chiavi della Festa dell'Anniversario: sblocca livello per livello!",
        "Ekskluzywna emotka czatu Willow [Serce z Dłoni] plus Klucze Jubileuszowego Święta — odblokowuj stopień po stopniu!",
        "Emote de chat exclusivo de Willow [Coração com as Mãos] mais Chaves da Celebração do Aniversário — desbloqueie nível a nível!",
        "Willow'un özel sohbet ifadesi [Elle Kalp] ve Yıl Dönümü Kutlama Anahtarları — kademe kademe aç!",
        "อิโมตแชทสุดพิเศษของวิลโลว์ [ทำมือรูปหัวใจ] พร้อมกุญแจงานฉลองครบรอบ — ปลดล็อกทีละขั้น!",
    ]),
    ("TXT_Pack_Desc_81328", [
        "凌霜与柳柳的英雄信物 + 周年庆典钥匙，压轴大奖！",
        "Ling Shuang's and Willow's heroine tokens plus Anniversary Celebration Keys — the grand finale reward!",
        "¡Fichas de heroína de Ling Shuang y Willow más Llaves de Celebración del Aniversario: el gran premio final!",
        "Jetons d'héroïne de Ling Shuang et Willow avec des Clés de Célébration d'anniversaire : la récompense finale !",
        "Jimat heroine Ling Shuang dan Willow plus Kunci Perayaan Anniversary — hadiah pamungkas!",
        "Heldinnen-Token von Ling Shuang und Willow plus Jubiläums-Festschlüssel – die große Abschlussbelohnung!",
        "링솽과 윌로우의 영웅 증표 + 주년 축제의 열쇠 — 대미를 장식하는 보상!",
        "凌霜與柳柳的英雄信物 + 週年慶典鑰匙，壓軸大獎！",
        "Токены героинь Лин Шуан и Виллоу вместе с ключами юбилейного праздника — главная награда финала!",
        "Токени героїнь Лін Шуан і Віллоу разом із ключами ювілейного свята — головна нагорода фіналу!",
        "凌霜とウィローのトークン＋周年祝祭の鍵 — 大トリの豪華報酬！",
        "Pegni delle eroine Ling Shuang e Willow più Chiavi della Festa dell'Anniversario: il gran premio finale!",
        "Żetony bohaterek Ling Shuang i Willow plus Klucze Jubileuszowego Święta — wielka nagroda finałowa!",
        "Símbolos das heroínas Ling Shuang e Willow mais Chaves da Celebração do Aniversário — a grande recompensa final!",
        "Ling Shuang ve Willow'un kahraman nişaneleri ve Yıl Dönümü Kutlama Anahtarları — büyük final ödülü!",
        "โทเค็นฮีโร่ของหลิงซวงและวิลโลว์ พร้อมกุญแจงานฉลองครบรอบ — รางวัลใหญ่ส่งท้าย!",
    ]),
    # ---- 表情道具名 ----
    ("TXT_Item_Name_15477", [
        "二周年快乐（表情）", "Happy 2nd Anniversary (Emote)", "¡Feliz 2.º Aniversario! (Emoticono)",
        "Joyeux 2e Anniversaire (Émoticône)", "Selamat Anniversary ke-2 (Emote)",
        "Alles Gute zum 2. Jubiläum (Emote)", "2주년 축하해요(이모티콘)", "二週年快樂（表情）",
        "С 2-й годовщиной (эмодзи)", "З 2-ю річницею (емодзі)", "2周年おめでとう（スタンプ）",
        "Buon 2° Anniversario (Emote)", "Wszystkiego najlepszego w 2. rocznicę (emotka)",
        "Feliz 2º Aniversário (Emote)", "2. Yıl Dönümü Kutlu Olsun (İfade)", "สุขสันต์ครบรอบ 2 ปี (อิโมต)",
    ]),
    ("TXT_Item_Name_15478", [
        "干杯（表情）", "Toast (Emote)", "¡Salud! (Emoticono)", "Santé (Émoticône)", "Bersulang (Emote)",
        "Prost (Emote)", "위하여(이모티콘)", "乾杯（表情）", "За нас! (эмодзи)", "За нас! (емодзі)",
        "乾杯（スタンプ）", "Cin cin (Emote)", "Na zdrowie (emotka)", "Saúde (Emote)", "Şerefe (İfade)",
        "ชนแก้ว (อิโมต)",
    ]),
    ("TXT_Item_Name_15479", [
        "比心（表情）", "Heart Hands (Emote)", "Corazón con las Manos (Emoticono)",
        "Cœur avec les Mains (Émoticône)", "Hati dari Tangan (Emote)", "Herz mit den Händen (Emote)",
        "손하트(이모티콘)", "比心（表情）", "Сердечко руками (эмодзи)", "Сердечко руками (емодзі)",
        "ハートポーズ（スタンプ）", "Cuore con le Mani (Emote)", "Serce z Dłoni (emotka)",
        "Coração com as Mãos (Emote)", "Elle Kalp (İfade)", "ทำมือรูปหัวใจ (อิโมต)",
    ]),
    # ---- 表情道具描述（沿用 15476 句式；带引号的 cell 用表内 CSV 转义写法）----
    ("TXT_Item_Desc_15477", [
        "使用后可获得聊天表情-二周年快乐。",
        '"Use to unlock the chat emote ""Happy 2nd Anniversary""."',
        '"Úsalo para desbloquear el emoticono de chat ""¡Feliz 2.º Aniversario!""."',
        "Utilisez pour débloquer l'émoticône de discussion « Joyeux 2e Anniversaire ».",
        '"Gunakan untuk membuka emote obrolan ""Selamat Anniversary ke-2""."',
        '"Benutze es, um das Chat-Emote ""Alles Gute zum 2. Jubiläum"" freizuschalten."',
        '"사용 시 채팅 이모티콘 ""2주년 축하해요""를 획득합니다."',
        "使用後可獲得聊天表情-二週年快樂。",
        "Используйте, чтобы открыть эмодзи чата «С 2-й годовщиной».",
        "Використайте, щоб відкрити емодзі чату «З 2-ю річницею».",
        "使用するとチャットスタンプ「2周年おめでとう」を獲得。",
        '"Usalo per sbloccare l\'emote di chat ""Buon 2° Anniversario""."',
        '"Użyj, aby odblokować emotkę czatu ""Wszystkiego najlepszego w 2. rocznicę""."',
        '"Use para desbloquear o emote de chat ""Feliz 2º Aniversário""."',
        '"Sohbet ifadesi ""2. Yıl Dönümü Kutlu Olsun""u açmak için kullan."',
        '"ใช้เพื่อปลดล็อกอิโมตแชท ""สุขสันต์ครบรอบ 2 ปี"""',
    ]),
    ("TXT_Item_Desc_15478", [
        "使用后可获得聊天表情-干杯。",
        '"Use to unlock the chat emote ""Toast""."',
        '"Úsalo para desbloquear el emoticono de chat ""¡Salud!""."',
        "Utilisez pour débloquer l'émoticône de discussion « Santé ».",
        '"Gunakan untuk membuka emote obrolan ""Bersulang""."',
        '"Benutze es, um das Chat-Emote ""Prost"" freizuschalten."',
        '"사용 시 채팅 이모티콘 ""위하여""를 획득합니다."',
        "使用後可獲得聊天表情-乾杯。",
        "Используйте, чтобы открыть эмодзи чата «За нас!».",
        "Використайте, щоб відкрити емодзі чату «За нас!».",
        "使用するとチャットスタンプ「乾杯」を獲得。",
        '"Usalo per sbloccare l\'emote di chat ""Cin cin""."',
        '"Użyj, aby odblokować emotkę czatu ""Na zdrowie""."',
        '"Use para desbloquear o emote de chat ""Saúde""."',
        '"Sohbet ifadesi ""Şerefe""yi açmak için kullan."',
        '"ใช้เพื่อปลดล็อกอิโมตแชท ""ชนแก้ว"""',
    ]),
    ("TXT_Item_Desc_15479", [
        "使用后可获得聊天表情-比心。",
        '"Use to unlock the chat emote ""Heart Hands""."',
        '"Úsalo para desbloquear el emoticono de chat ""Corazón con las Manos""."',
        "Utilisez pour débloquer l'émoticône de discussion « Cœur avec les Mains ».",
        '"Gunakan untuk membuka emote obrolan ""Hati dari Tangan""."',
        '"Benutze es, um das Chat-Emote ""Herz mit den Händen"" freizuschalten."',
        '"사용 시 채팅 이모티콘 ""손하트""를 획득합니다."',
        "使用後可獲得聊天表情-比心。",
        "Используйте, чтобы открыть эмодзи чата «Сердечко руками».",
        "Використайте, щоб відкрити емодзі чату «Сердечко руками».",
        "使用するとチャットスタンプ「ハートポーズ」を獲得。",
        '"Usalo per sbloccare l\'emote di chat ""Cuore con le Mani""."',
        '"Użyj, aby odblokować emotkę czatu ""Serce z Dłoni""."',
        '"Use para desbloquear o emote de chat ""Coração com as Mãos""."',
        '"Sohbet ifadesi ""Elle Kalp""i açmak için kullan."',
        '"ใช้เพื่อปลดล็อกอิโมตแชท ""ทำมือรูปหัวใจ"""',
    ]),
    # ---- Emoticons 面板名（带方括号，沿用 TXT_Emoticons_Name_110 格式）----
    ("TXT_Emoticons_Name_260", [
        "[二周年快乐]", "[Happy 2nd Anniversary]", "[¡Feliz 2.º Aniversario!]", "[Joyeux 2e Anniversaire]",
        "[Selamat Anniversary ke-2]", "[Alles Gute zum 2. Jubiläum]", "[2주년 축하해요]", "[二週年快樂]",
        "[С 2-й годовщиной]", "[З 2-ю річницею]", "[2周年おめでとう]", "[Buon 2° Anniversario]",
        "[Wszystkiego najlepszego w 2. rocznicę]", "[Feliz 2º Aniversário]", "[2. Yıl Dönümü Kutlu Olsun]",
        "[สุขสันต์ครบรอบ 2 ปี]",
    ]),
    ("TXT_Emoticons_Name_261", [
        "[干杯]", "[Toast]", "[¡Salud!]", "[Santé]", "[Bersulang]", "[Prost]", "[위하여]", "[乾杯]",
        "[За нас!]", "[За нас!]", "[乾杯]", "[Cin cin]", "[Na zdrowie]", "[Saúde]", "[Şerefe]", "[ชนแก้ว]",
    ]),
    ("TXT_Emoticons_Name_262", [
        "[比心]", "[Heart Hands]", "[Corazón con las Manos]", "[Cœur avec les Mains]", "[Hati dari Tangan]",
        "[Herz mit den Händen]", "[손하트]", "[比心]", "[Сердечко руками]", "[Сердечко руками]",
        "[ハートポーズ]", "[Cuore con le Mani]", "[Serce z Dłoni]", "[Coração com as Mãos]", "[Elle Kalp]",
        "[ทำมือรูปหัวใจ]",
    ]),
]

# ---------------------------------------------------------------- 写入
with io.open(TSV, encoding="utf-8", newline="") as f:
    raw = f.read()
nl = "\r\n" if "\r\n" in raw else "\n"
lines = raw.split(nl)
trailing = lines and lines[-1] == ""
if trailing:
    lines = lines[:-1]

existing = set()
for l in lines:
    existing.update(l.split("\t", 1)[0].split("|"))

new_lines = []
for keys, vals in ROWS:
    assert len(vals) == 16, "%s 语言数 %d != 16" % (keys, len(vals))
    for k in keys.split("|"):
        assert k not in existing, "key 已存在: " + k
    for i, v in enumerate(vals):
        assert v and v.strip(), "%s 第 %s 列空" % (keys, L[i])
    cells = [keys, "AI", ""] + vals
    cells += [""] * (NCOL - len(cells))
    assert len(cells) == NCOL
    new_lines.append("\t".join(cells))

lines.extend(new_lines)
out = nl.join(lines) + (nl if trailing else "")
tmp = TSV + ".tmp"
with io.open(tmp, "w", encoding="utf-8", newline="") as f:
    f.write(out)
os.replace(tmp, TSV)
print("追加 %d 行 / 覆盖 %d 个 key" % (len(new_lines), sum(len(k.split('|')) for k, _ in ROWS)))
for k, _ in ROWS:
    print("  ", k)
