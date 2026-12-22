# -*- coding: utf-8 -*-
"""猜酒杯赛米拉纪念卡配置落表（卡 / 道具 / 曲线组 / 对白 / 关卡奖励替换 / 16 语文案）。
照卡 93（万圣夜玫瑰）逐列克隆。usage: python cfg_card.py <gdconfig/tsv 目录>
卡号改了：改 CID / ITEM / GROUP / DLG 四个常量，在干净分支上重跑。
"""
import io
import sys

T = sys.argv[1].rstrip('/\\') + '/'
CID, ITEM, GROUP, DLG = 110, 180110, 1040, 1100000   # 对白 = DLG + 0101..0106 / 0201..0206
SRC_CID, SRC_ITEM, SRC_GROUP = 93, 180093, 1025
REPLACE = {92349: 1, 92361: 1, 92379: 2, 92384: 3, 92400: 1}   # 关卡奖励组 → 张数（原 4800020 缚饰自选匣-紫 同量）
PROP, PROP_TXT = 220012, '射手防御 <color=#00B309>{0}</color>'
LEVELS = [(1, 1, 500, 2000, ''), (2, 1, 1200, 4800, '1'), (3, 2, 2200, 8800, '2'), (4, 4, 3400, 13600, '3|5')]
# 解锁：Lv2 回忆一 / Lv3 二阶卡面 / Lv4 回忆二 + 二阶动态（本期大奖入口与预览窗要二阶动态）
NAME, DESC = '窖藏盛宴', '千盏烛火点亮酒窖深处的宴会厅，她高举醒酒器为你斟满第一杯；今夜最醇的那一瓶，她一直替你留着。'
M1T, M2T = '第一杯', '为你留的那瓶'
TIPS = '猜酒杯活动获取'
M1 = ['宴会正热闹，她把你从人群里拉到角落的品酒桶旁。', '别急着喝。先看颜色，再闻香气，最后才交给舌尖。', '这么多讲究？我还以为酒就是用来喝的。',
      '喝是给客人的。品——是给懂它的人。', '那我现在算哪一种？', '你嘛……喝完这一杯，我再告诉你。']
M2 = ['宾客散尽，她换下侍酒服，领你走进酒窖最深处那间只点三支蜡烛的小窖。', '这瓶酒窖藏了很多年，我一直没舍得开。', '那今晚为什么开了？',
      '酒要等对的人，也要等对的夜晚。今晚两样都到了。', '你确定是我？', '瓶塞已经拔了，侍酒师不会反悔。——陪我喝完它。']

L = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
TR = {
 NAME: ['窖藏盛宴', 'Cellar Banquet', 'Banquete en la bodega', 'Banquet de la cave', 'Pesta Gudang Anggur', 'Kellerbankett', '와인 저장고의 연회', '窖藏盛宴', 'Пир в погребе', 'Бенкет у льоху', '酒蔵の晩餐会', 'Banchetto in cantina', 'Bankiet w piwnicy', 'Banquete na adega', 'Mahzen Ziyafeti', 'งานเลี้ยงในห้องเก็บไวน์'],
 DESC: [DESC,
        'A thousand candles light the banquet hall deep in the cellar. She raises the decanter to pour your first glass—and the finest bottle of the night, she has kept for you all along.',
        'Mil velas iluminan el salón de banquetes en lo hondo de la bodega. Ella alza el decantador para servirte la primera copa; la mejor botella de la noche siempre la guardó para ti.',
        'Mille bougies illuminent la salle de banquet au fond de la cave. Elle lève la carafe pour te servir le premier verre ; la meilleure bouteille de la nuit, elle te l’a toujours réservée.',
        'Ribuan lilin menerangi aula pesta di dasar gudang anggur. Dia mengangkat dekanter dan menuangkan gelas pertamamu; botol terbaik malam ini selalu dia simpan untukmu.',
        'Tausend Kerzen erhellen den Bankettsaal tief im Weinkeller. Sie hebt die Karaffe und schenkt dir das erste Glas ein – die beste Flasche des Abends hat sie die ganze Zeit für dich aufbewahrt.',
        '수천 개의 촛불이 저장고 깊은 곳의 연회장을 밝힌다. 그녀는 디캔터를 높이 들어 첫 잔을 따라 준다. 오늘 밤 가장 좋은 한 병은 처음부터 당신을 위해 남겨 두었다.',
        '千盞燭火點亮酒窖深處的宴會廳，她高舉醒酒器為你斟滿第一杯；今夜最醇的那一瓶，她一直替你留著。',
        'Тысяча свечей освещает банкетный зал в глубине погреба. Она поднимает графин и наливает тебе первый бокал, а лучшую бутылку этой ночи она всё это время берегла для тебя.',
        'Тисяча свічок освітлює бенкетну залу в глибині льоху. Вона підносить графин і наливає тобі перший келих, а найкращу пляшку цієї ночі вона весь час берегла для тебе.',
        '酒蔵の奥の晩餐会場を千の灯火が照らす。彼女はデキャンタを高く掲げ、最初の一杯を注いでくれる。今夜いちばんの一本は、ずっとあなたのために取っておいたもの。',
        'Mille candele illuminano la sala del banchetto in fondo alla cantina. Lei solleva il decanter per versarti il primo calice; la bottiglia migliore della notte l’ha sempre tenuta da parte per te.',
        'Tysiąc świec rozświetla salę bankietową w głębi piwnicy. Unosi karafkę, by nalać ci pierwszy kieliszek; najlepszą butelkę tej nocy od początku trzymała dla ciebie.',
        'Mil velas iluminam o salão de banquetes no fundo da adega. Ela ergue o decantador para servir a tua primeira taça; a melhor garrafa da noite, ela sempre guardou para ti.',
        'Bin mum mahzenin derinlerindeki ziyafet salonunu aydınlatıyor. Sürahiyi kaldırıp ilk kadehini dolduruyor; gecenin en iyi şişesini en başından beri senin için saklıyordu.',
        'เทียนนับพันส่องสว่างห้องจัดเลี้ยงลึกในห้องเก็บไวน์ เธอยกเหยือกไวน์ขึ้นรินแก้วแรกให้คุณ ส่วนไวน์ที่ดีที่สุดของคืนนี้ เธอเก็บไว้ให้คุณมาตลอด'],
 M1T: ['第一杯', 'The First Glass', 'La primera copa', 'Le premier verre', 'Gelas Pertama', 'Das erste Glas', '첫 잔', '第一杯', 'Первый бокал', 'Перший келих', '最初の一杯', 'Il primo calice', 'Pierwszy kieliszek', 'A primeira taça', 'İlk Kadeh', 'แก้วแรก'],
 M2T: ['为你留的那瓶', 'The Bottle Kept for You', 'La botella guardada para ti', 'La bouteille gardée pour toi', 'Botol yang Disimpan Untukmu', 'Die Flasche für dich', '당신을 위해 남긴 한 병', '為你留的那瓶', 'Бутылка для тебя', 'Пляшка для тебе', 'あなたのための一本', 'La bottiglia tenuta per te', 'Butelka zachowana dla ciebie', 'A garrafa guardada para ti', 'Senin İçin Saklanan Şişe', 'ขวดที่เก็บไว้ให้คุณ'],
 TIPS: ['猜酒杯活动获取', 'Available from the Captain’s Cellar event', 'Disponible en el evento La bodega de la capitana', 'Disponible via l’événement La cave de la capitaine', 'Didapat dari event Gudang Anggur Kapten', 'Erhältlich im Event „Der Keller der Kapitänin“', '선장의 와인 저장고 이벤트에서 획득', '猜酒杯活動獲取', 'Можно получить в событии «Погреб капитанши»', 'Можна отримати в події «Льох капітанки»', '船長の酒蔵イベントで入手', 'Disponibile nell’evento La cantina della capitana', 'Do zdobycia w wydarzeniu Piwnica kapitan', 'Disponível no evento A adega da capitã', 'Kaptanın Mahzeni etkinliğinden elde edilir', 'รับได้จากกิจกรรมห้องเก็บไวน์ของกัปตัน'],
 NAME + '（纪念卡）': ['窖藏盛宴（纪念卡）', 'Cellar Banquet (Memorial Card)', 'Banquete en la bodega (Carta conmemorativa)', 'Banquet de la cave (Carte souvenir)', 'Pesta Gudang Anggur (Kartu Kenangan)', 'Kellerbankett (Erinnerungskarte)', '와인 저장고의 연회 (기념 카드)', '窖藏盛宴（紀念卡）', 'Пир в погребе (памятная карта)', 'Бенкет у льоху (пам’ятна картка)', '酒蔵の晩餐会（メモリアルカード）', 'Banchetto in cantina (Carta ricordo)', 'Bankiet w piwnicy (Karta pamiątkowa)', 'Banquete na adega (Carta comemorativa)', 'Mahzen Ziyafeti (Hatıra Kartı)', 'งานเลี้ยงในห้องเก็บไวน์ (การ์ดความทรงจำ)'],
 '赛米拉猜酒杯纪念卡，收录「窖藏盛宴」的那一夜。': ['赛米拉猜酒杯纪念卡，收录「窖藏盛宴」的那一夜。', 'Samira’s Captain’s Cellar memorial card, keeping the night of the "Cellar Banquet".', 'Carta conmemorativa de Samira del evento La bodega de la capitana; guarda la noche del «Banquete en la bodega».', 'Carte souvenir de Samira de La cave de la capitaine, gardant la nuit du « Banquet de la cave ».', 'Kartu kenangan Samira dari Gudang Anggur Kapten, menyimpan malam "Pesta Gudang Anggur".', 'Samiras Erinnerungskarte aus dem Keller der Kapitänin – sie bewahrt die Nacht des „Kellerbanketts“.', '선장의 와인 저장고 사밀라 기념 카드. 「와인 저장고의 연회」의 밤을 담았다.', '賽米拉猜酒杯紀念卡，收錄「窖藏盛宴」的那一夜。', 'Памятная карта Самиры из «Погреба капитанши», хранящая ночь «Пира в погребе».', 'Пам’ятна картка Саміри з «Льоху капітанки», що зберігає ніч «Бенкету у льоху».', 'サミラの船長の酒蔵メモリアルカード。「酒蔵の晩餐会」の一夜を収めている。', 'Carta ricordo di Samira della Cantina della capitana, custodisce la notte del «Banchetto in cantina».', 'Karta pamiątkowa Samiry z Piwnicy kapitan, zachowująca noc „Bankietu w piwnicy”.', 'Carta comemorativa de Samira da Adega da capitã, guardando a noite do «Banquete na adega».', 'Samira’nın Kaptanın Mahzeni hatıra kartı; "Mahzen Ziyafeti" gecesini saklar.', 'การ์ดความทรงจำของซามิราจากห้องเก็บไวน์ของกัปตัน บันทึกค่ำคืน "งานเลี้ยงในห้องเก็บไวน์"'],
}
M1TR = [
 ['As the banquet roars on, she pulls you out of the crowd to a tasting barrel in the corner.', 'En plena fiesta, te saca de entre la gente hacia un barril de cata en un rincón.', 'En plein banquet, elle t’entraîne hors de la foule jusqu’à un tonneau de dégustation dans un coin.', 'Di tengah pesta yang ramai, dia menarikmu dari kerumunan ke tong cicip di sudut.', 'Mitten im Trubel zieht sie dich aus der Menge zu einem Probierfass in der Ecke.', '연회가 한창일 때, 그녀가 당신을 사람들 틈에서 구석의 시음 통 옆으로 데려간다.', '宴會正熱鬧，她把你從人群裡拉到角落的品酒桶旁。', 'В разгар пира она уводит тебя из толпы к дегустационной бочке в углу.', 'У розпал бенкету вона виводить тебе з натовпу до дегустаційної бочки в кутку.', '宴が盛り上がる中、彼女はあなたを人混みから隅の試飲樽へと連れ出す。', 'Nel pieno del banchetto ti trascina fuori dalla folla, verso una botte da degustazione in un angolo.', 'W samym środku bankietu wyciąga cię z tłumu do beczki degustacyjnej w kącie.', 'No auge do banquete, ela puxa-te da multidão até um barril de prova num canto.', 'Ziyafet tüm hızıyla sürerken seni kalabalıktan çekip köşedeki tadım fıçısına götürüyor.', 'ขณะงานเลี้ยงกำลังคึกคัก เธอดึงคุณออกจากฝูงชนไปยังถังชิมไวน์ที่มุมห้อง'],
 ['Don’t rush it. Look at the color first, then the scent, and only then the tongue.', 'No tengas prisa. Primero el color, luego el aroma, y solo al final la lengua.', 'Ne te presse pas. D’abord la couleur, puis le parfum, et seulement ensuite la langue.', 'Jangan buru-buru. Lihat warnanya dulu, lalu cium aromanya, baru terakhir lidah.', 'Nicht so hastig. Erst die Farbe, dann der Duft, und erst zum Schluss die Zunge.', '서두르지 마. 먼저 색을 보고, 향을 맡고, 혀는 마지막이야.', '別急著喝。先看顏色，再聞香氣，最後才交給舌尖。', 'Не торопись. Сначала цвет, потом аромат, и лишь в конце — язык.', 'Не поспішай. Спершу колір, потім аромат, і лише наостанок — язик.', '急がないで。まず色、それから香り、舌は最後よ。', 'Non avere fretta. Prima il colore, poi il profumo, e solo alla fine la lingua.', 'Nie spiesz się. Najpierw kolor, potem zapach, a dopiero na końcu język.', 'Não te apresses. Primeiro a cor, depois o aroma, e só no fim a língua.', 'Acele etme. Önce rengine bak, sonra kokla, dile en son bırak.', 'อย่าเพิ่งรีบดื่ม ดูสีก่อน แล้วดมกลิ่น ค่อยให้ลิ้นสัมผัสเป็นอย่างสุดท้าย'],
 ['So many rules? I thought wine was just for drinking.', '¿Tantas reglas? Pensaba que el vino era solo para beber.', 'Autant de règles ? Je croyais que le vin, ça se buvait, c’est tout.', 'Banyak sekali aturannya? Kukira anggur cuma untuk diminum.', 'So viele Regeln? Ich dachte, Wein ist zum Trinken da.', '이렇게 따질 게 많아? 술은 그냥 마시는 건 줄 알았는데.', '這麼多講究？我還以為酒就是用來喝的。', 'Столько правил? Я думал, вино просто пьют.', 'Стільки правил? Я думав, вино просто п’ють.', 'そんなに作法があるの？ワインは飲むだけのものかと思ってた。', 'Così tante regole? Pensavo che il vino si bevesse e basta.', 'Tyle zasad? Myślałem, że wino po prostu się pije.', 'Tantas regras? Pensava que o vinho era só para beber.', 'Bu kadar kural mı? Şarabın sadece içmek için olduğunu sanıyordum.', 'มีพิธีเยอะขนาดนี้เลย? นึกว่าไวน์มีไว้แค่ดื่ม'],
 ['Drinking is for guests. Tasting is for those who understand it.', 'Beber es para los invitados. Catar es para quien lo entiende.', 'Boire, c’est pour les invités. Déguster, c’est pour ceux qui comprennent.', 'Minum itu untuk tamu. Mencicipi itu untuk yang memahaminya.', 'Trinken ist für Gäste. Verkosten ist für die, die ihn verstehen.', '마시는 건 손님의 몫. 음미하는 건 와인을 아는 사람의 몫이야.', '喝是給客人的。品——是給懂它的人。', 'Пить — для гостей. Пробовать — для тех, кто понимает.', 'Пити — для гостей. Куштувати — для тих, хто розуміє.', '飲むのはお客様。味わうのは、ワインを分かる人だけ。', 'Bere è per gli ospiti. Degustare è per chi lo capisce.', 'Picie jest dla gości. Degustacja — dla tych, którzy je rozumieją.', 'Beber é para os convidados. Provar é para quem o entende.', 'İçmek misafirler içindir. Tatmak ise onu anlayanlar için.', 'การดื่มมีไว้ให้แขก ส่วนการชิมมีไว้ให้คนที่เข้าใจมัน'],
 ['And which one am I now?', '¿Y yo cuál de los dos soy?', 'Et moi, je suis lequel ?', 'Lalu aku yang mana sekarang?', 'Und was bin ich jetzt?', '그럼 난 지금 어느 쪽이야?', '那我現在算哪一種？', 'И кто же тогда я?', 'І хто ж тоді я?', 'じゃあ、今の僕はどっち？', 'E io adesso cosa sarei?', 'A ja teraz jestem kim?', 'E eu agora sou qual?', 'Peki ben şimdi hangisiyim?', 'แล้วตอนนี้ผมเป็นแบบไหนล่ะ?'],
 ['You…? Finish this glass, and then I’ll tell you.', '¿Tú…? Termina esta copa y luego te lo digo.', 'Toi… ? Finis ce verre, et je te le dirai.', 'Kamu…? Habiskan gelas ini dulu, nanti kuberi tahu.', 'Du …? Trink dieses Glas aus, dann sag ich’s dir.', '너는……이 잔을 다 마시면 알려 줄게.', '你嘛……喝完這一杯，我再告訴你。', 'Ты…? Допей этот бокал — тогда скажу.', 'Ти…? Допий цей келих — тоді скажу.', 'あなたは……この一杯を飲み終えたら教えてあげる。', 'Tu…? Finisci questo calice, poi te lo dico.', 'Ty…? Dopij ten kieliszek, wtedy ci powiem.', 'Tu…? Acaba esta taça e depois digo-te.', 'Sen mi…? Bu kadehi bitir, sonra söylerim.', 'คุณน่ะเหรอ……ดื่มแก้วนี้ให้หมดก่อน แล้วฉันจะบอก'],
]
M2TR = [
 ['The guests are gone. Out of her sommelier attire, she leads you to the deepest vault of the cellar, lit by only three candles.', 'Los invitados se han ido. Sin su atuendo de sumiller, te lleva a la cava más honda, iluminada solo por tres velas.', 'Les invités sont partis. Sans sa tenue de sommelière, elle te mène au caveau le plus profond, éclairé de trois bougies seulement.', 'Para tamu telah pulang. Tanpa seragam sommeliernya, dia membawamu ke ruang terdalam gudang yang hanya diterangi tiga lilin.', 'Die Gäste sind fort. Ohne ihre Sommelier-Kleidung führt sie dich in das tiefste Gewölbe des Kellers, erhellt von nur drei Kerzen.', '손님들이 모두 떠났다. 소믈리에 복장을 벗은 그녀가 촛불 세 개만 켜진 저장고 가장 깊은 방으로 당신을 이끈다.', '賓客散盡，她換下侍酒服，領你走進酒窖最深處那間只點三支蠟燭的小窖。', 'Гости разошлись. Сменив наряд сомелье, она ведёт тебя в самую глубокую часть погреба, где горят лишь три свечи.', 'Гості розійшлися. Знявши вбрання сомельє, вона веде тебе в найглибший куток льоху, де горять лише три свічки.', '客が去ったあと、ソムリエの装いを解いた彼女は、蝋燭が三本だけ灯る酒蔵の最奥へとあなたを導く。', 'Gli ospiti se ne sono andati. Senza la divisa da sommelier, ti porta nella cripta più profonda della cantina, rischiarata da tre sole candele.', 'Goście się rozeszli. Bez stroju sommelierki prowadzi cię do najgłębszej części piwnicy, oświetlonej tylko trzema świecami.', 'Os convidados partiram. Sem o traje de sommelier, ela leva-te à cave mais funda da adega, iluminada só por três velas.', 'Misafirler dağıldı. Sommelier kıyafetini çıkaran kadın seni mahzenin yalnızca üç mumla aydınlanan en derin köşesine götürüyor.', 'แขกกลับกันหมดแล้ว เธอถอดชุดซอมเมลิเย่ออก แล้วพาคุณเข้าไปในห้องเก็บไวน์ที่ลึกที่สุดซึ่งมีเทียนเพียงสามเล่ม'],
 ['This bottle has been aging here for years. I could never bring myself to open it.', 'Esta botella lleva años guardada aquí. Nunca me atreví a abrirla.', 'Cette bouteille vieillit ici depuis des années. Je n’ai jamais eu le cœur de l’ouvrir.', 'Botol ini sudah disimpan di sini bertahun-tahun. Aku tak pernah tega membukanya.', 'Diese Flasche lagert hier seit Jahren. Ich habe es nie übers Herz gebracht, sie zu öffnen.', '이 병은 여기서 오랜 세월 숙성됐어. 차마 열 수가 없었지.', '這瓶酒窖藏了很多年，我一直沒捨得開。', 'Эта бутылка хранилась здесь много лет. Я так и не решилась её открыть.', 'Ця пляшка зберігалася тут багато років. Я так і не наважилася її відкрити.', 'このボトルは何年もここで眠ってたの。ずっと開けられなかった。', 'Questa bottiglia invecchia qui da anni. Non ho mai avuto il cuore di aprirla.', 'Ta butelka leżakowała tu latami. Nigdy nie potrafiłam jej otworzyć.', 'Esta garrafa envelhece aqui há anos. Nunca tive coragem de a abrir.', 'Bu şişe yıllardır burada bekliyor. Açmaya hiç kıyamadım.', 'ไวน์ขวดนี้เก็บบ่มไว้ที่นี่มาหลายปี ฉันไม่เคยกล้าเปิดเลย'],
 ['Then why open it tonight?', '¿Y por qué abrirla esta noche?', 'Alors pourquoi l’ouvrir ce soir ?', 'Lalu kenapa dibuka malam ini?', 'Und warum öffnest du sie heute Nacht?', '그런데 왜 오늘 밤 열었어?', '那今晚為什麼開了？', 'Тогда почему ты открыла её сегодня?', 'Тоді чому ти відкрила її сьогодні?', 'じゃあ、どうして今夜開けたの？', 'E allora perché aprirla stanotte?', 'To dlaczego otworzyłaś ją dziś?', 'Então porque a abriste esta noite?', 'Peki neden bu gece açtın?', 'แล้วทำไมคืนนี้ถึงเปิดล่ะ?'],
 ['Wine waits for the right person, and the right night. Tonight, both have arrived.', 'El vino espera a la persona adecuada y a la noche adecuada. Esta noche han llegado las dos.', 'Le vin attend la bonne personne, et la bonne nuit. Ce soir, les deux sont là.', 'Anggur menunggu orang yang tepat dan malam yang tepat. Malam ini, keduanya datang.', 'Wein wartet auf den richtigen Menschen und die richtige Nacht. Heute ist beides da.', '와인은 맞는 사람과 맞는 밤을 기다려. 오늘 밤엔 둘 다 왔어.', '酒要等對的人，也要等對的夜晚。今晚兩樣都到了。', 'Вино ждёт нужного человека и нужную ночь. Сегодня пришло и то, и другое.', 'Вино чекає на потрібну людину й потрібну ніч. Сьогодні прийшло і те, і те.', 'ワインは相応しい人と相応しい夜を待つの。今夜は、その両方が揃った。', 'Il vino aspetta la persona giusta e la notte giusta. Stanotte sono arrivate entrambe.', 'Wino czeka na właściwą osobę i właściwą noc. Dziś przyszło jedno i drugie.', 'O vinho espera pela pessoa certa e pela noite certa. Esta noite, chegaram ambas.', 'Şarap doğru kişiyi ve doğru geceyi bekler. Bu gece ikisi de geldi.', 'ไวน์ต้องรอคนที่ใช่ และคืนที่ใช่ คืนนี้มาครบทั้งสองอย่างแล้ว'],
 ['Are you sure it’s me?', '¿Estás segura de que soy yo?', 'Tu es sûre que c’est moi ?', 'Kamu yakin itu aku?', 'Bist du sicher, dass ich es bin?', '정말 나라고 확신해?', '你確定是我？', 'Ты уверена, что это я?', 'Ти впевнена, що це я?', '本当に僕でいいの？', 'Sei sicura che sia io?', 'Jesteś pewna, że to ja?', 'Tens a certeza de que sou eu?', 'Benim olduğuma emin misin?', 'แน่ใจเหรอว่าเป็นผม?'],
 ['The cork is already out. A sommelier doesn’t take it back. —Stay and finish it with me.', 'El corcho ya está fuera. Una sumiller no se echa atrás. —Quédate y termínala conmigo.', 'Le bouchon est déjà retiré. Une sommelière ne revient pas en arrière. — Reste la finir avec moi.', 'Gabusnya sudah dicabut. Sommelier tak menarik kembali ucapannya. —Temani aku menghabiskannya.', 'Der Korken ist schon raus. Eine Sommelière nimmt nichts zurück. – Bleib und trink sie mit mir aus.', '코르크는 이미 뽑았어. 소믈리에는 번복하지 않아. ——나랑 끝까지 마셔 줘.', '瓶塞已經拔了，侍酒師不會反悔。——陪我喝完它。', 'Пробка уже вынута. Сомелье не отступает. — Останься и допей её со мной.', 'Корок уже вийнято. Сомельє не відступає. — Залишся й допий її зі мною.', 'コルクはもう抜いたわ。ソムリエは撤回しないの。——最後まで付き合って。', 'Il tappo è già tolto. Una sommelier non torna indietro. — Resta e finiscila con me.', 'Korek już wyjęty. Sommelierka nie zmienia zdania. — Zostań i dopij ją ze mną.', 'A rolha já saiu. Uma sommelier não volta atrás. — Fica e acaba-a comigo.', 'Mantar çoktan çıktı. Bir sommelier geri adım atmaz. —Kal ve onu benimle bitir.', 'จุกขวดถูกดึงออกแล้ว ซอมเมลิเย่ไม่เปลี่ยนใจหรอก ——อยู่ดื่มให้หมดกับฉันนะ'],
]
for i, s in enumerate(M1):
    TR[s] = [s] + M1TR[i]
for i, s in enumerate(M2):
    TR[s] = [s] + M2TR[i]
TR['赛米拉'] = ['赛米拉', 'Samira', 'Samira', 'Samira', 'Semira', 'Samira', '세밀라', '賽米拉', 'Самира', 'Саміра', 'サミラ', 'Samira', 'Samira', 'Samira', 'Samira', 'ซามิรา']


def load(name):
    raw = io.open(T + name, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(name, lines, nl):
    io.open(T + name, 'wb').write(nl.join(lines).encode('utf-8'))


def find(lines, key, col=0):
    hits = [i for i, l in enumerate(lines) if l.split('\t')[col:col + 1] == [str(key)]]
    return hits


def insert_after(lines, anchor_idx, new_rows):
    lines[anchor_idx + 1:anchor_idx + 1] = new_rows


# ---- MemorialCard
lines, nl = load('MemorialCard__MemorialCard.tsv')
assert not find(lines, CID)
i = find(lines, SRC_CID)[0]
c = lines[i].split('\t')
c[0] = str(CID); c[1] = PROP_TXT; c[2] = NAME; c[3] = DESC
c[4] = c[5] = 'DK_img_memorial_card_%d_face1' % CID
c[7] = c[8] = TIPS; c[9] = str(GROUP)
c[11] = 'MemorialCardUpgrade/Samira/samira_t3_face2'
c[12] = 'Assets/Res/Video/Memory/samira_t3_face2_dynamic.mp4'
c[13] = 'DK_img_memorial_card_%d_face2' % CID
c[14] = ''                                   # 一阶动态不做
c[15] = 'DK_video_memorial_card_%d_face2' % CID
c[16] = str(DLG + 101); c[17] = str(DLG + 201); c[18] = M1T; c[19] = M2T
last = max(j for j, l in enumerate(lines) if l.split('\t')[0].isdigit() and int(l.split('\t')[0]) < 1000)
insert_after(lines, last, ['\t'.join(c)])
save('MemorialCard__MemorialCard.tsv', lines, nl)

# ---- MemorialCardLevel
lines, nl = load('MemorialCard__MemorialCardLevel.tsv')
assert not find(lines, GROUP, 2)
tpl = lines[find(lines, SRC_GROUP * 1000 + 1)[0]].split('\t')
rows = []
for lv, need, val, fame, unlock in LEVELS:
    c = tpl[:]
    c[0] = str(GROUP * 1000 + lv); c[1] = NAME; c[2] = str(GROUP); c[3] = str(lv); c[4] = str(need)
    c[5] = str(PROP); c[6] = PROP_TXT; c[7] = str(val); c[8] = str(fame); c[11] = unlock
    rows.append('\t'.join(c))
last = max(find(lines, 1028, 2) or find(lines, SRC_GROUP, 2))
insert_after(lines, last, rows)
save('MemorialCard__MemorialCardLevel.tsv', lines, nl)

# ---- Item
lines, nl = load('Item__Item.tsv')
assert not find(lines, ITEM)
i = find(lines, SRC_ITEM)[0]
c = lines[i].split('\t')
c[0] = str(ITEM); c[1] = NAME + '（纪念卡）'; c[3] = '赛米拉猜酒杯纪念卡，收录「窖藏盛宴」的那一夜。'
c[8] = str(CID); c[11] = TIPS; c[20] = 'DK_icon_card_image_%d' % CID
last = max(j for j, l in enumerate(lines) if l.split('\t')[0].isdigit() and 180090 <= int(l.split('\t')[0]) < 180200)
insert_after(lines, last, ['\t'.join(c)])
save('Item__Item.tsv', lines, nl)

# ---- Dialogue
lines, nl = load('Dialogue__Dialogue.tsv')
assert not find(lines, DLG + 101)
tpl_n = lines[find(lines, 930101)[0]].split('\t')
tpl_r = lines[find(lines, 930102)[0]].split('\t')
rows = []
for seg, texts, title in ((1, M1, M1T), (2, M2, M2T)):
    for k, txt in enumerate(texts, 1):
        did = DLG + seg * 100 + k
        c = (tpl_n if k in (1, 3, 5) else tpl_r)[:]
        c[0] = str(did); c[1] = str(did + 1) if k < 6 else '0'
        c[3] = '纪念卡%d-%s-%d' % (CID, title, k); c[4] = txt
        c[6] = '赛米拉' if k in (2, 4, 6) else ''
        c[10] = 'DK_img_memorial_card_%d_memory%d' % (CID, seg)
        rows.append('\t'.join(c))
last = find(lines, 960206)[0] if find(lines, 960206) else len(lines) - 1
insert_after(lines, last, rows)
save('Dialogue__Dialogue.tsv', lines, nl)

# ---- Reward：缚饰自选匣（紫）→ 新卡
lines, nl = load('Reward__Reward.tsv')
for rid, n in REPLACE.items():
    hits = find(lines, rid, 1)
    assert len(hits) == 1, (rid, len(hits))
    c = lines[hits[0]].split('\t')
    assert c[3] == '4800020' and c[5] == str(n), (rid, c[3], c[5])
    c[3] = str(ITEM)
    c[11] = c[11].split('：')[0] + '：窖藏蜕变赛米拉纪念卡「%s」%d ×%d（10-19 替换原缚饰自选匣-紫 4800020 ×%d）' % (NAME, ITEM, n, n)
    lines[hits[0]] = '\t'.join(c)
save('Reward__Reward.tsv', lines, nl)

# ---- i18n
lines, nl = load('i18n/Text__Text.tsv')
keys = {
 NAME: ['TXT_MemorialCard_Name_%d' % CID],
 DESC: ['TXT_MemorialCard_Desc_%d' % CID],
 M1T: ['TXT_MemorialCard_Memory1Title_%d' % CID],
 M2T: ['TXT_MemorialCard_Memory2Title_%d' % CID],
 TIPS: ['TXT_Item_ObtainTips_%d' % ITEM, 'TXT_MemorialCard_GetTips_%d' % CID, 'TXT_MemorialCard_GetMoreTips_%d' % CID],
 NAME + '（纪念卡）': ['TXT_Item_Name_%d' % ITEM],
 '赛米拉猜酒杯纪念卡，收录「窖藏盛宴」的那一夜。': ['TXT_Item_Desc_%d' % ITEM],
 '赛米拉': ['TXT_Dialogue_RoleName_%d' % (DLG + s * 100 + k) for s in (1, 2) for k in (2, 4, 6)],
}
for seg, texts in ((1, M1), (2, M2)):
    for k, t in enumerate(texts, 1):
        keys.setdefault(t, []).append('TXT_Dialogue_DialogueTxt_%d' % (DLG + seg * 100 + k))
allkeys = set(k for l in lines for k in l.split('\t')[0].split('|'))
anchor = find(lines, 'TXT_ActvWineCup_RevealClaim')
anchor = anchor[0] if anchor else len(lines) - 1
width = len(lines[anchor].split('\t'))
rows = []
for text, ks in keys.items():
    assert not (set(ks) & allkeys), set(ks) & allkeys
    tr = TR[text]
    assert len(tr) == 16, (text, len(tr))
    k = '|'.join(ks)
    c = [k, '', k] + tr
    c += [''] * (width - len(c))
    rows.append('\t'.join(c))
insert_after(lines, anchor, rows)
save('i18n/Text__Text.tsv', lines, nl)
print('ok: card', CID, 'item', ITEM, 'group', GROUP, 'dialogue rows 12, text rows', len(rows))
