# -*- coding: utf-8 -*-
"""周年庆 块A 批次13：i18n 43 个 key（16 语）

## 落法遵守 Text 表两条惯例
1. **同中文挂同一行**：`Text__Text.tsv` 把中文相同的 key 打包成一行、用 `|` 分隔（全表 4359 行是这种）。
   所以 43 个 key 里，中文已存在的 **3 个直接挂进现有行**（102809 的名/描述与 102805-07 同文、
   103104「寻宝门票特惠」与马戏同名），只有 **20 句新中文**需要出译文。
2. **判 key 存在必须按 `|` 拆分**（见 memory `reference_x3_i18n_workflow`）——
   用行首 grep 会漏掉多键行，得出"全缺"的假结论。

## 列格式（27 列）
`key | 校对结果 | 中文修改备份 | cn en sp fr id de kr zh ru ua jp it pl po tr th | 8 空列`
"""
import io, os, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)
NCOL = 27

# 20 句新中文 → 16 语（cn en sp fr id de kr zh ru ua jp it pl po tr th）
TR = {
"周年巡航": ["周年巡航","Anniversary Voyage","Travesía de Aniversario","Traversée d'Anniversaire","Pelayaran Anniversary","Jubiläumsreise","주년 항해","週年巡航","Юбилейное плавание","Ювілейне плавання","アニバーサリー航海","Traversata dell'Anniversario","Rocznicowy Rejs","Travessia de Aniversário","Yıl Dönümü Seferi","การเดินเรือครบรอบ"],
"周年福箱": ["周年福箱","Anniversary Fortune Chest","Cofre de la Fortuna de Aniversario","Coffre de Fortune d'Anniversaire","Peti Keberuntungan Anniversary","Jubiläums-Glückstruhe","주년 행운 상자","週年福箱","Юбилейный сундук удачи","Ювілейна скриня удачі","アニバーサリー福袋箱","Cassa della Fortuna dell'Anniversario","Rocznicowa Skrzynia Fortuny","Baú da Fortuna de Aniversário","Yıl Dönümü Şans Sandığı","หีบโชคลาภครบรอบ"],
"周年扭蛋机": ["周年扭蛋机","Anniversary Gacha Machine","Máquina Gacha de Aniversario","Machine Gacha d'Anniversaire","Mesin Gacha Anniversary","Jubiläums-Gacha-Automat","주년 가챠 머신","週年扭蛋機","Юбилейный гача-автомат","Ювілейний гача-автомат","アニバーサリーガチャマシン","Macchina Gacha dell'Anniversario","Rocznicowy Automat Gacha","Máquina Gacha de Aniversário","Yıl Dönümü Gacha Makinesi","เครื่องกาชาครบรอบ"],
"周年庆功宴": ["周年庆功宴","Anniversary Feast","Banquete de Aniversario","Banquet d'Anniversaire","Perayaan Anniversary","Jubiläumsbankett","주년 축하연","週年慶功宴","Юбилейный пир","Ювілейний бенкет","アニバーサリー祝宴","Banchetto dell'Anniversario","Rocznicowa Uczta","Banquete de Aniversário","Yıl Dönümü Ziyafeti","งานเลี้ยงฉลองครบรอบ"],
"周年珍宝集市": ["周年珍宝集市","Anniversary Treasure Market","Mercado del Tesoro de Aniversario","Marché au Trésor d'Anniversaire","Pasar Harta Anniversary","Jubiläums-Schatzmarkt","주년 보물 시장","週年珍寶集市","Юбилейный рынок сокровищ","Ювілейний ринок скарбів","アニバーサリー宝市","Mercato del Tesoro dell'Anniversario","Rocznicowy Targ Skarbów","Mercado do Tesouro de Aniversário","Yıl Dönümü Hazine Pazarı","ตลาดสมบัติครบรอบ"],
"巡航珍宝集市": ["巡航珍宝集市","Voyage Treasure Market","Mercado del Tesoro de la Travesía","Marché au Trésor de la Traversée","Pasar Harta Pelayaran","Reise-Schatzmarkt","항해 보물 시장","巡航珍寶集市","Рынок сокровищ плавания","Ринок скарбів плавання","航海宝市","Mercato del Tesoro della Traversata","Targ Skarbów Rejsu","Mercado do Tesouro da Travessia","Sefer Hazine Pazarı","ตลาดสมบัติการเดินเรือ"],
"周年签到": ["周年签到","Anniversary Check-In","Registro de Aniversario","Connexion d'Anniversaire","Absen Anniversary","Jubiläums-Anmeldung","주년 출석 체크","週年簽到","Юбилейная отметка","Ювілейна відмітка","アニバーサリーログインボーナス","Accesso dell'Anniversario","Rocznicowe Logowanie","Registro de Aniversário","Yıl Dönümü Girişi","เช็คอินครบรอบ"],
"星海拼图": ["星海拼图","Starlit Puzzle","Rompecabezas Estelar","Puzzle Étoilé","Puzzle Bintang","Sternenmeer-Puzzle","별바다 퍼즐","星海拼圖","Звёздная мозаика","Зоряна мозаїка","星海パズル","Puzzle Stellare","Gwiezdne Puzzle","Quebra-Cabeça Estelar","Yıldız Denizi Yapbozu","จิ๊กซอว์ทะเลดาว"],
"巡航通行证": ["巡航通行证","Voyage Pass","Pase de Travesía","Passe de Traversée","Pass Pelayaran","Reisepass","항해 패스","巡航通行證","Пропуск плавания","Пропуск плавання","航海パス","Pass della Traversata","Przepustka Rejsu","Passe da Travessia","Sefer Bileti","บัตรผ่านการเดินเรือ"],
"周年寻宝": ["周年寻宝","Anniversary Treasure Hunt","Búsqueda del Tesoro de Aniversario","Chasse au Trésor d'Anniversaire","Pencarian Harta Anniversary","Jubiläums-Schatzsuche","주년 보물찾기","週年尋寶","Юбилейный поиск сокровищ","Ювілейний пошук скарбів","アニバーサリー宝探し","Caccia al Tesoro dell'Anniversario","Rocznicowe Poszukiwanie Skarbów","Caça ao Tesouro de Aniversário","Yıl Dönümü Hazine Avı","ล่าสมบัติครบรอบ"],
"开启周年福箱，有机会赢取周年庆典珍稀外显！": ["开启周年福箱，有机会赢取周年庆典珍稀外显！","Open Anniversary Fortune Chests for a chance to win rare Anniversary cosmetics!","¡Abre Cofres de la Fortuna de Aniversario para ganar aspectos raros del Aniversario!","Ouvrez des Coffres de Fortune d'Anniversaire pour tenter de gagner de rares apparences d'Anniversaire !","Buka Peti Keberuntungan Anniversary untuk berkesempatan memenangkan kosmetik Anniversary langka!","Öffne Jubiläums-Glückstruhen und gewinne mit Glück seltene Jubiläums-Skins!","주년 행운 상자를 열어 희귀 주년 기념 치장 아이템을 획득할 기회를 잡으세요!","開啟週年福箱，有機會贏取週年慶典珍稀外顯！","Открывайте юбилейные сундуки удачи за шанс получить редкие юбилейные украшения!","Відкривайте ювілейні скрині удачі за шанс отримати рідкісні ювілейні прикраси!","アニバーサリー福袋箱を開けて、レアな周年記念外装を手に入れよう！","Apri le Casse della Fortuna dell'Anniversario per vincere rari ornamenti dell'Anniversario!","Otwieraj Rocznicowe Skrzynie Fortuny, aby zdobyć rzadkie rocznicowe ozdoby!","Abra Baús da Fortuna de Aniversário para ter a chance de ganhar visuais raros de Aniversário!","Yıl Dönümü Şans Sandıklarını açarak nadir yıl dönümü kozmetiklerini kazanma şansı yakala!","เปิดหีบโชคลาภครบรอบเพื่อลุ้นรับไอเทมตกแต่งครบรอบหายาก!"],
"投入扭蛋币，转动周年扭蛋机赢取豪华奖励！": ["投入扭蛋币，转动周年扭蛋机赢取豪华奖励！","Insert Gacha Coins and spin the Anniversary Gacha Machine for lavish rewards!","¡Inserta Monedas Gacha y gira la Máquina Gacha de Aniversario para obtener recompensas fabulosas!","Insérez des Pièces Gacha et actionnez la Machine Gacha d'Anniversaire pour de somptueuses récompenses !","Masukkan Koin Gacha dan putar Mesin Gacha Anniversary untuk hadiah mewah!","Wirf Gacha-Münzen ein und drehe am Jubiläums-Gacha-Automaten für prächtige Belohnungen!","가챠 코인을 넣고 주년 가챠 머신을 돌려 호화 보상을 획득하세요!","投入扭蛋幣，轉動週年扭蛋機贏取豪華獎勵！","Вставляйте гача-монеты и крутите юбилейный гача-автомат за роскошные награды!","Вставляйте гача-монети й крутіть ювілейний гача-автомат за розкішні нагороди!","ガチャコインを投入してアニバーサリーガチャマシンを回し、豪華報酬を手に入れよう！","Inserisci Monete Gacha e gira la Macchina Gacha dell'Anniversario per ricompense lussuose!","Wrzuć Monety Gacha i zakręć Rocznicowym Automatem Gacha po wystawne nagrody!","Insira Moedas Gacha e gire a Máquina Gacha de Aniversário para recompensas luxuosas!","Gacha Parası atarak Yıl Dönümü Gacha Makinesini çevir ve görkemli ödüller kazan!","ใส่เหรียญกาชาแล้วหมุนเครื่องกาชาครบรอบเพื่อรับรางวัลสุดหรู!"],
"全情投入周年庆典，赢取扭蛋币尽情抽奖！": ["全情投入周年庆典，赢取扭蛋币尽情抽奖！","Dive into the Anniversary Celebration and earn Gacha Coins to spin to your heart's content!","¡Súmate a la Celebración de Aniversario y consigue Monedas Gacha para girar sin límites!","Plongez dans la Célébration d'Anniversaire et gagnez des Pièces Gacha pour tourner à volonté !","Ikuti Perayaan Anniversary dan dapatkan Koin Gacha untuk berputar sepuasnya!","Stürze dich in die Jubiläumsfeier und verdiene Gacha-Münzen für unbegrenztes Drehen!","주년 축제에 참여해 가챠 코인을 모아 마음껏 뽑아보세요!","全情投入週年慶典，贏取扭蛋幣盡情抽獎！","Участвуйте в юбилейном празднике и получайте гача-монеты для бесконечных вращений!","Беріть участь у ювілейному святі та отримуйте гача-монети для нескінченних обертань!","アニバーサリー祭典に参加してガチャコインを集め、思いのままに回そう！","Immergiti nella Celebrazione dell'Anniversario e guadagna Monete Gacha per girare a volontà!","Weź udział w Rocznicowym Święcie i zdobywaj Monety Gacha, by kręcić bez ograniczeń!","Participe da Celebração de Aniversário e ganhe Moedas Gacha para girar à vontade!","Yıl Dönümü Kutlamasına katıl, Gacha Parası kazan ve doyasıya çevir!","ร่วมงานฉลองครบรอบและรับเหรียญกาชาเพื่อหมุนได้เต็มที่!"],
"消耗周年纪念勋章，兑换珍稀道具与外显！": ["消耗周年纪念勋章，兑换珍稀道具与外显！","Spend Anniversary Medals to exchange for rare items and cosmetics!","¡Gasta Medallas de Aniversario para canjear objetos y aspectos raros!","Dépensez des Médailles d'Anniversaire pour échanger contre des objets et apparences rares !","Gunakan Medali Anniversary untuk menukar item dan kosmetik langka!","Gib Jubiläumsmedaillen aus und tausche sie gegen seltene Gegenstände und Skins!","주년 기념 메달을 사용해 희귀 아이템과 치장 아이템으로 교환하세요!","消耗週年紀念勳章，兌換珍稀道具與外顯！","Тратьте юбилейные медали на редкие предметы и украшения!","Витрачайте ювілейні медалі на рідкісні предмети та прикраси!","アニバーサリーメダルを使って、レアアイテムや外装と交換しよう！","Spendi Medaglie dell'Anniversario per scambiarle con oggetti e ornamenti rari!","Wydawaj Rocznicowe Medale, by wymieniać je na rzadkie przedmioty i ozdoby!","Gaste Medalhas de Aniversário para trocar por itens e visuais raros!","Yıl Dönümü Madalyalarını harcayarak nadir eşya ve kozmetiklerle değiştir!","ใช้เหรียญที่ระลึกครบรอบแลกไอเทมและของตกแต่งหายาก!"],
"消耗航海代币，兑换珍稀道具与外显！": ["消耗航海代币，兑换珍稀道具与外显！","Spend Voyage Tokens to exchange for rare items and cosmetics!","¡Gasta Fichas de Travesía para canjear objetos y aspectos raros!","Dépensez des Jetons de Traversée pour échanger contre des objets et apparences rares !","Gunakan Token Pelayaran untuk menukar item dan kosmetik langka!","Gib Reise-Marken aus und tausche sie gegen seltene Gegenstände und Skins!","항해 토큰을 사용해 희귀 아이템과 치장 아이템으로 교환하세요!","消耗航海代幣，兌換珍稀道具與外顯！","Тратьте жетоны плавания на редкие предметы и украшения!","Витрачайте жетони плавання на рідкісні предмети та прикраси!","航海トークンを使って、レアアイテムや外装と交換しよう！","Spendi Gettoni della Traversata per scambiarli con oggetti e ornamenti rari!","Wydawaj Żetony Rejsu, by wymieniać je na rzadkie przedmioty i ozdoby!","Gaste Fichas de Travessia para trocar por itens e visuais raros!","Sefer Jetonlarını harcayarak nadir eşya ve kozmetiklerle değiştir!","ใช้โทเคนการเดินเรือแลกไอเทมและของตกแต่งหายาก!"],
"活动期间每日登录，连续签到 7 天赢取周年纪念卡！": ["活动期间每日登录，连续签到 7 天赢取周年纪念卡！","Log in daily during the event and check in 7 days in a row to win an Anniversary Memorial Card!","¡Inicia sesión a diario durante el evento y regístrate 7 días seguidos para ganar una Tarjeta Conmemorativa de Aniversario!","Connectez-vous chaque jour pendant l'événement et validez 7 jours d'affilée pour gagner une Carte Commémorative d'Anniversaire !","Masuk setiap hari selama event dan absen 7 hari berturut-turut untuk memenangkan Kartu Kenang-kenangan Anniversary!","Melde dich während des Events täglich an und logge dich 7 Tage in Folge ein, um eine Jubiläums-Gedenkkarte zu erhalten!","이벤트 기간 매일 접속하고 7일 연속 출석하여 주년 기념 카드를 획득하세요!","活動期間每日登入，連續簽到 7 天贏取週年紀念卡！","Заходите в игру каждый день во время события и отмечайтесь 7 дней подряд, чтобы получить юбилейную памятную карту!","Заходьте у гру щодня під час події та відмічайтеся 7 днів підряд, щоб отримати ювілейну пам'ятну картку!","イベント期間中は毎日ログインし、7日連続でログインするとアニバーサリー記念カードが手に入る！","Accedi ogni giorno durante l'evento e registrati per 7 giorni consecutivi per vincere una Carta Commemorativa dell'Anniversario!","Loguj się codziennie w trakcie wydarzenia i odbierz nagrody 7 dni z rzędu, aby zdobyć Rocznicową Kartę Pamiątkową!","Entre diariamente durante o evento e registre-se por 7 dias seguidos para ganhar uma Carta Comemorativa de Aniversário!","Etkinlik boyunca her gün giriş yap ve 7 gün üst üste giriş yaparak Yıl Dönümü Hatıra Kartı kazan!","เข้าเกมทุกวันในช่วงกิจกรรมและเช็คอินต่อเนื่อง 7 วันเพื่อรับการ์ดที่ระลึกครบรอบ!"],
"点亮星海拼图，集齐星图赢取珍稀奖励！": ["点亮星海拼图，集齐星图赢取珍稀奖励！","Light up the Starlit Puzzle and complete the star chart to win rare rewards!","¡Ilumina el Rompecabezas Estelar y completa la carta estelar para ganar recompensas raras!","Illuminez le Puzzle Étoilé et complétez la carte du ciel pour gagner de rares récompenses !","Nyalakan Puzzle Bintang dan lengkapi peta bintang untuk memenangkan hadiah langka!","Erleuchte das Sternenmeer-Puzzle und vervollständige die Sternenkarte für seltene Belohnungen!","별바다 퍼즐을 밝히고 성도를 완성하여 희귀 보상을 획득하세요!","點亮星海拼圖，集齊星圖贏取珍稀獎勵！","Зажигайте звёздную мозаику и соберите карту звёзд, чтобы получить редкие награды!","Запалюйте зоряну мозаїку та зберіть карту зір, щоб отримати рідкісні нагороди!","星海パズルを点灯させ、星図を完成させてレア報酬を手に入れよう！","Illumina il Puzzle Stellare e completa la mappa stellare per vincere ricompense rare!","Rozświetl Gwiezdne Puzzle i ukończ mapę nieba, aby zdobyć rzadkie nagrody!","Ilumine o Quebra-Cabeça Estelar e complete o mapa estelar para ganhar recompensas raras!","Yıldız Denizi Yapbozunu aydınlat ve yıldız haritasını tamamlayarak nadir ödüller kazan!","จุดจิ๊กซอว์ทะเลดาวและเก็บแผนที่ดาวให้ครบเพื่อรับรางวัลหายาก!"],
"参与周年巡航，解锁通行证豪华奖励！": ["参与周年巡航，解锁通行证豪华奖励！","Join the Anniversary Voyage to unlock lavish Pass rewards!","¡Únete a la Travesía de Aniversario para desbloquear recompensas fabulosas del Pase!","Participez à la Traversée d'Anniversaire pour débloquer de somptueuses récompenses du Passe !","Ikuti Pelayaran Anniversary untuk membuka hadiah Pass yang mewah!","Nimm an der Jubiläumsreise teil und schalte prächtige Pass-Belohnungen frei!","주년 항해에 참여해 패스의 호화 보상을 해금하세요!","參與週年巡航，解鎖通行證豪華獎勵！","Участвуйте в юбилейном плавании и открывайте роскошные награды пропуска!","Беріть участь у ювілейному плаванні та відкривайте розкішні нагороди пропуску!","アニバーサリー航海に参加して、パスの豪華報酬を解放しよう！","Partecipa alla Traversata dell'Anniversario per sbloccare ricompense lussuose del Pass!","Weź udział w Rocznicowym Rejsie, aby odblokować wystawne nagrody Przepustki!","Participe da Travessia de Aniversário para desbloquear recompensas luxuosas do Passe!","Yıl Dönümü Seferine katıl ve Biletin görkemli ödüllerini aç!","ร่วมการเดินเรือครบรอบเพื่อปลดล็อกรางวัลสุดหรูของบัตรผ่าน!"],
"转动外圈赢钻石，抽中彩虹星开启内圈，直抽终极大奖！": ["转动外圈赢钻石，抽中彩虹星开启内圈，直抽终极大奖！","Spin the outer ring for Diamonds; draw a Rainbow Star to open the inner ring and go for the ultimate grand prize!","¡Gira el anillo exterior por Diamantes; consigue una Estrella Arcoíris para abrir el anillo interior y optar al gran premio!","Faites tourner l'anneau extérieur pour des Diamants ; obtenez une Étoile Arc-en-ciel pour ouvrir l'anneau intérieur et viser le grand prix !","Putar lingkaran luar untuk Diamond; dapatkan Bintang Pelangi untuk membuka lingkaran dalam dan raih hadiah utama!","Dreh den äußeren Ring für Diamanten; ziehe einen Regenbogenstern, um den inneren Ring zu öffnen und den Hauptgewinn zu holen!","외곽을 돌려 다이아를 얻고, 무지개 별을 뽑아 내부 원을 열어 최종 대상을 노리세요!","轉動外圈贏鑽石，抽中彩虹星開啟內圈，直抽終極大獎！","Крутите внешнее кольцо ради алмазов; выпадет Радужная звезда — откроется внутреннее кольцо с главным призом!","Крутіть зовнішнє кільце заради алмазів; випаде Веселкова зірка — відкриється внутрішнє кільце з головним призом!","外周を回してダイヤを獲得。レインボースターを引くと内周が開き、最終大賞を狙える！","Gira l'anello esterno per Diamanti; pesca una Stella Arcobaleno per aprire l'anello interno e puntare al premio finale!","Kręć zewnętrznym pierścieniem po Diamenty; wylosuj Tęczową Gwiazdę, by otworzyć wewnętrzny pierścień i zdobyć główną nagrodę!","Gire o anel externo por Diamantes; obtenha uma Estrela Arco-Íris para abrir o anel interno e buscar o grande prêmio!","Elmas için dış çarkı çevir; Gökkuşağı Yıldızı çekerek iç çarkı aç ve büyük ödülü hedefle!","หมุนวงนอกเพื่อรับเพชร สุ่มได้ดาวสีรุ้งจะเปิดวงในเพื่อลุ้นรางวัลใหญ่สุด!"],
"限时阶梯礼包，逐档解锁周年寻宝券，超值入手！": ["限时阶梯礼包，逐档解锁周年寻宝券，超值入手！","Limited-time tiered packs — unlock Anniversary Hunt Tickets tier by tier at great value!","¡Packs escalonados por tiempo limitado: desbloquea Boletos de Búsqueda de Aniversario nivel a nivel a gran precio!","Packs progressifs à durée limitée : débloquez des Tickets de Chasse d'Anniversaire palier par palier à prix avantageux !","Paket bertingkat waktu terbatas — buka Tiket Pencarian Anniversary tahap demi tahap dengan harga hemat!","Zeitlich begrenzte Stufenpakete – schalte Jubiläums-Suchtickets Stufe für Stufe zum Top-Preis frei!","기간 한정 단계 패키지 — 주년 탐색 티켓을 단계별로 저렴하게 해금하세요!","限時階梯禮包，逐檔解鎖週年尋寶券，超值入手！","Ступенчатые наборы на ограниченное время — открывайте юбилейные билеты поиска уровень за уровнем по выгодной цене!","Ступеневі набори на обмежений час — відкривайте ювілейні квитки пошуку рівень за рівнем за вигідною ціною!","期間限定の段階パック — アニバーサリー宝探し券を段階ごとにお得に解放！","Pacchetti a livelli a tempo limitato: sblocca i Biglietti Caccia dell'Anniversario livello per livello a un prezzo vantaggioso!","Pakiety progowe na czas ograniczony — odblokowuj Rocznicowe Bilety Poszukiwań stopień po stopniu w super cenie!","Pacotes em níveis por tempo limitado — desbloqueie Bilhetes de Caça de Aniversário nível a nível com ótimo custo!","Sınırlı süreli kademeli paketler — Yıl Dönümü Av Biletlerini kademe kademe avantajlı fiyatla aç!","แพ็กเกจขั้นบันไดจำกัดเวลา — ปลดล็อกตั๋วล่าสมบัติครบรอบทีละขั้นในราคาสุดคุ้ม!"],
}
for k, v in TR.items():
    assert len(v) == 16, "%s 语言数 %d≠16" % (k[:12], len(v))


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))


ao, grp = {}, {}
for ln in read(T("ActvOnline__ActvOnline.tsv")):
    f = ln.split("\t")
    if f and f[0].strip().isdigit():
        ao[f[0]] = f
for ln in read(T("ActvOnline__ActvGroup.tsv")):
    f = ln.split("\t")
    if f and f[0].strip().isdigit():
        grp[f[0]] = f

KEYS = [l.strip() for l in io.open(
    os.path.join(os.environ.get("TEMP", "."), "missing_keys.txt"), encoding="utf-8") if l.strip()] \
    if os.path.isfile(os.path.join(os.environ.get("TEMP", "."), "missing_keys.txt")) else None
if KEYS is None:      # 自己算：哪些 key 缺
    KEYS = []
    txt_keys = set()
    for ln in read(T("i18n/Text__Text.tsv")):
        f = ln.split("\t")
        if len(f) > 4:
            txt_keys.update(f[0].split("|"))
    TARGET_AO = ["101031", "101032", "101033", "101034", "101035", "101036",
                 "101346", "101347", "101348", "101349", "101350", "101351",
                 "101408", "101409", "101833", "101834", "102257", "102258",
                 "102809", "103103", "103104"]
    for aid in TARGET_AO:
        for kind in ("ActvName", "ActvDesc"):
            k = "TXT_ActvOnline_%s_%s" % (kind, aid)
            if k not in txt_keys:
                KEYS.append(k)
    k = "TXT_ActvGroup_MainEntranceName_147"
    if k not in txt_keys:
        KEYS.append(k)

p = T("i18n/Text__Text.tsv")
lines = read(p)
tail = [""] if lines and lines[-1] == "" else []
if tail:
    lines = lines[:-1]
# cn -> 行号（第一处）
cn2row = {}
for i, ln in enumerate(lines):
    f = ln.split("\t")
    if len(f) > 4 and f[3].strip():
        cn2row.setdefault(f[3], i)

reused, created, byline = 0, 0, defaultdict(list)
for k in KEYS:
    if k.startswith("TXT_ActvGroup_MainEntranceName_"):
        cn = grp[k.rsplit("_", 1)[1]][2]
    else:
        aid = k.rsplit("_", 1)[1]
        cn = ao[aid][2 if "ActvName" in k else 3]
    if cn in cn2row:                       # 挂进现有同中文行
        i = cn2row[cn]
        f = lines[i].split("\t")
        if k not in f[0].split("|"):
            f[0] = f[0] + "|" + k
            lines[i] = "\t".join(f)
            reused += 1
    else:
        assert cn in TR, "缺译文: %r" % cn
        byline[cn].append(k)

for cn, ks in byline.items():
    row = [""] * NCOL
    row[0] = "|".join(ks)
    row[1] = "AI"
    for j, v in enumerate(TR[cn]):
        row[3 + j] = v
    lines.append("\t".join(row))
    created += len(ks)
    cn2row[cn] = len(lines) - 1
write(p, lines + tail)

print("== 周年庆 批次13（i18n）完成 ==")
print("  + 待补 key 总数: %d" % len(KEYS))
print("  + 挂进现有同中文多键行（复用译文）: %d 个" % reused)
print("  + 新建多键行: %d 行 / 覆盖 %d 个 key（每行 16 语）" % (len(byline), created))
print("  + 列数一律 %d，格式 = key|校对|备份|cn..th(16语)|8空列" % NCOL)
