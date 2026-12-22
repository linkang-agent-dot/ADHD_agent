"""Prepare only this numeric revision's 16-language strings; no WT writes."""
import csv
import json
from pathlib import Path

E = Path(__file__).resolve().parents[1]
LANGS = ['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th']
TEXT = {}

def add(keys, values):
    assert len(values) == 16, (keys, len(values))
    for key in keys.split('|'):
        assert key not in TEXT, key
        TEXT[key] = dict(zip(LANGS, values))

add('TXT_Item_Name_3791001', [
 '星璃老虎机币','Celeste Slot Token','Ficha de tragamonedas de Celeste','Jeton de machine à sous de Céleste','Token Slot Xingli','Celeste-Spielautomat-Marke','성리 슬롯 코인','星璃老虎機幣','Жетон игрового автомата Селесты','Жетон грального автомата Селести','セレステのスロットコイン','Gettone Slot di Celeste','Żeton automatu Celeste','Ficha de Caça-níqueis da Celeste','Celeste Slot Jetonu','เหรียญสล็อตเซเลสต์'])
add('TXT_Item_Desc_3791001', [
 '星璃老虎机专用入场币，每枚转动一次。活动结束后每枚回收为1钻石。',
 'An entry token for Celeste Slots. Each token grants one spin. Each remaining token converts to 1 Diamond when the event ends.',
 'Ficha de entrada para las tragamonedas de Celeste. Cada ficha permite un giro. Al terminar el evento, cada ficha restante se convierte en 1 diamante.',
 'Jeton d’entrée pour la machine à sous de Céleste. Chaque jeton permet un tour. À la fin de l’événement, chaque jeton restant est converti en 1 diamant.',
 'Token masuk untuk Slot Xingli. Setiap token memberi satu putaran. Saat event berakhir, setiap token tersisa ditukar menjadi 1 Berlian.',
 'Eine Eintrittsmarke für Celestes Spielautomaten. Jede Marke ermöglicht eine Drehung. Nach Eventende wird jede übrige Marke in 1 Diamanten umgewandelt.',
 '성리 슬롯 전용 입장 코인입니다. 코인 1개로 1회 돌릴 수 있습니다. 이벤트 종료 후 남은 코인은 1개당 다이아몬드 1개로 전환됩니다.',
 '星璃老虎機專用入場幣，每枚轉動一次。活動結束後每枚回收為1鑽石。',
 'Входной жетон для игрового автомата Селесты. Каждый жетон даёт одно вращение. После окончания события каждый оставшийся жетон обменивается на 1 алмаз.',
 'Вхідний жетон для грального автомата Селести. Кожен жетон дає одне обертання. Після завершення події кожен жетон, що залишився, обмінюється на 1 діамант.',
 'セレステのスロット専用コイン。1枚で1回回せます。イベント終了後、残ったコインは1枚につきダイヤ1個に交換されます。',
 'Gettone di accesso alle Slot di Celeste. Ogni gettone consente un giro. Al termine dell’evento, ogni gettone rimasto viene convertito in 1 diamante.',
 'Żeton wstępu do automatu Celeste. Każdy żeton zapewnia jeden obrót. Po zakończeniu wydarzenia każdy pozostały żeton zostanie wymieniony na 1 diament.',
 'Ficha de entrada para os caça-níqueis da Celeste. Cada ficha permite um giro. Ao fim do evento, cada ficha restante será convertida em 1 diamante.',
 'Celeste Slotları için giriş jetonu. Her jeton bir çevirme sağlar. Etkinlik sonunda kalan her jeton 1 Elmasa dönüştürülür.',
 'เหรียญสำหรับเข้าสล็อตเซเลสต์โดยเฉพาะ ใช้ 1 เหรียญเพื่อหมุน 1 ครั้ง เมื่อกิจกรรมสิ้นสุด เหรียญที่เหลือจะถูกเปลี่ยนเป็นเพชรเหรียญละ 1 เม็ด'])
add('TXT_Item_Name_3791002', [
 '星璃纪念勋章','Celeste Commemorative Medal','Medalla conmemorativa de Celeste','Médaille commémorative de Céleste','Medali Peringatan Xingli','Celeste-Gedenkmedaille','성리 기념 메달','星璃紀念勳章','Памятная медаль Селесты','Пам’ятна медаль Селести','セレステの記念メダル','Medaglia Commemorativa di Celeste','Pamiątkowy Medal Celeste','Medalha Comemorativa da Celeste','Celeste Hatıra Madalyası','เหรียญที่ระลึกเซเลสต์'])
add('TXT_Item_Desc_3791002', [
 '转动星璃老虎机获得，可在星璃兑换商店兑换道具。活动结束后每枚回收为1钻石。',
 'Earned by spinning Celeste Slots. Exchange for items in the Celeste Exchange Shop. Each remaining medal converts to 1 Diamond when the event ends.',
 'Se obtiene al girar las tragamonedas de Celeste. Cámbiala por objetos en la tienda de canje de Celeste. Al terminar el evento, cada medalla restante se convierte en 1 diamante.',
 'Obtenue en jouant à la machine à sous de Céleste. Échangez-la contre des objets dans la boutique d’échange de Céleste. À la fin de l’événement, chaque médaille restante est convertie en 1 diamant.',
 'Diperoleh dengan memutar Slot Xingli. Tukarkan dengan item di Toko Penukaran Xingli. Saat event berakhir, setiap medali tersisa ditukar menjadi 1 Berlian.',
 'Durch Drehungen an Celestes Spielautomaten erhältlich. Im Celeste-Tauschladen gegen Gegenstände eintauschbar. Nach Eventende wird jede übrige Medaille in 1 Diamanten umgewandelt.',
 '성리 슬롯을 돌려 획득하며 성리 교환 상점에서 아이템으로 교환할 수 있습니다. 이벤트 종료 후 남은 메달은 1개당 다이아몬드 1개로 전환됩니다.',
 '轉動星璃老虎機獲得，可在星璃兌換商店兌換道具。活動結束後每枚回收為1鑽石。',
 'Выдаётся за вращения игрового автомата Селесты. Обменивается на предметы в обменном магазине Селесты. После окончания события каждая оставшаяся медаль обменивается на 1 алмаз.',
 'Надається за обертання грального автомата Селести. Обмінюється на предмети в обмінній крамниці Селести. Після завершення події кожна медаль, що залишилася, обмінюється на 1 діамант.',
 'セレステのスロットを回すと獲得でき、セレステの交換ショップでアイテムと交換できます。イベント終了後、残ったメダルは1枚につきダイヤ1個に交換されます。',
 'Si ottiene giocando alle Slot di Celeste e si scambia con oggetti nel Negozio Scambi di Celeste. Al termine dell’evento, ogni medaglia rimasta viene convertita in 1 diamante.',
 'Zdobywany za obroty automatu Celeste. Można go wymienić na przedmioty w sklepie wymiany Celeste. Po zakończeniu wydarzenia każdy pozostały medal zostanie wymieniony na 1 diament.',
 'Obtida ao girar os caça-níqueis da Celeste. Troque por itens na Loja de Trocas da Celeste. Ao fim do evento, cada medalha restante será convertida em 1 diamante.',
 'Celeste Slotlarını çevirerek kazanılır. Celeste Takas Mağazasında eşya almak için kullanılır. Etkinlik sonunda kalan her madalya 1 Elmasa dönüştürülür.',
 'ได้รับจากการหมุนสล็อตเซเลสต์ ใช้แลกไอเทมในร้านแลกเปลี่ยนเซเลสต์ เมื่อกิจกรรมสิ้นสุด เหรียญที่ระลึกที่เหลือจะถูกเปลี่ยนเป็นเพชรเหรียญละ 1 เม็ด'])
add('TXT_Item_Name_3791003', [
 '星璃勋章宝箱','Celeste Medal Chest','Cofre de medallas de Celeste','Coffre de médailles de Céleste','Peti Medali Xingli','Celeste-Medaillentruhe','성리 메달 상자','星璃勳章寶箱','Сундук медалей Селесты','Скриня медалей Селести','セレステのメダル宝箱','Forziere di Medaglie di Celeste','Skrzynia Medali Celeste','Baú de Medalhas da Celeste','Celeste Madalya Sandığı','หีบเหรียญที่ระลึกเซเลสต์'])
add('TXT_Item_Desc_3791003', [
 '使用后随机获得5、10或20枚星璃纪念勋章，概率分别为70%、25%、5%。活动结束后未开启的宝箱每个回收为1钻石。',
 'Open to receive 5, 10 or 20 Celeste Commemorative Medals, with respective chances of 70%, 25% and 5%. Each unopened chest converts to 1 Diamond when the event ends.',
 'Ábrelo para recibir 5, 10 o 20 medallas conmemorativas de Celeste, con probabilidades del 70%, 25% y 5%, respectivamente. Al terminar el evento, cada cofre sin abrir se convierte en 1 diamante.',
 'Ouvrez-le pour recevoir 5, 10 ou 20 médailles commémoratives de Céleste, avec des chances respectives de 70%, 25% et 5%. À la fin de l’événement, chaque coffre non ouvert est converti en 1 diamant.',
 'Buka untuk mendapat 5, 10, atau 20 Medali Peringatan Xingli, dengan peluang masing-masing 70%, 25%, dan 5%. Saat event berakhir, setiap peti yang belum dibuka ditukar menjadi 1 Berlian.',
 'Öffnen, um 5, 10 oder 20 Celeste-Gedenkmedaillen zu erhalten. Die Chancen betragen jeweils 70%, 25% und 5%. Nach Eventende wird jede ungeöffnete Truhe in 1 Diamanten umgewandelt.',
 '사용 시 성리 기념 메달 5개, 10개 또는 20개를 각각 70%, 25%, 5%의 확률로 획득합니다. 이벤트 종료 후 열지 않은 상자는 1개당 다이아몬드 1개로 전환됩니다.',
 '使用後隨機獲得5、10或20枚星璃紀念勳章，機率分別為70%、25%、5%。活動結束後未開啟的寶箱每個回收為1鑽石。',
 'Откройте, чтобы получить 5, 10 или 20 памятных медалей Селесты с вероятностью 70%, 25% и 5% соответственно. После окончания события каждый неоткрытый сундук обменивается на 1 алмаз.',
 'Відкрийте, щоб отримати 5, 10 або 20 пам’ятних медалей Селести з імовірністю 70%, 25% і 5% відповідно. Після завершення події кожна невідкрита скриня обмінюється на 1 діамант.',
 '使用するとセレステの記念メダルを5枚、10枚、20枚のいずれか獲得します。確率はそれぞれ70%、25%、5%です。イベント終了後、未開封の宝箱は1個につきダイヤ1個に交換されます。',
 'Aprilo per ricevere 5, 10 o 20 Medaglie Commemorative di Celeste, con probabilità rispettive del 70%, 25% e 5%. Al termine dell’evento, ogni forziere non aperto viene convertito in 1 diamante.',
 'Otwórz, aby zdobyć 5, 10 lub 20 Pamiątkowych Medali Celeste z szansą odpowiednio 70%, 25% i 5%. Po zakończeniu wydarzenia każda nieotwarta skrzynia zostanie wymieniona na 1 diament.',
 'Abra para receber 5, 10 ou 20 Medalhas Comemorativas da Celeste, com chances de 70%, 25% e 5%, respectivamente. Ao fim do evento, cada baú fechado será convertido em 1 diamante.',
 'Açarak sırasıyla %70, %25 ve %5 olasılıkla 5, 10 veya 20 Celeste Hatıra Madalyası kazanırsın. Etkinlik sonunda açılmamış her sandık 1 Elmasa dönüştürülür.',
 'เปิดเพื่อสุ่มรับเหรียญที่ระลึกเซเลสต์ 5, 10 หรือ 20 เหรียญ โดยมีโอกาส 70%, 25% และ 5% ตามลำดับ เมื่อกิจกรรมสิ้นสุด หีบที่ยังไม่เปิดจะถูกเปลี่ยนเป็นเพชรหีบละ 1 เม็ด'])
add('TXT_Item_Name_3791004', [
 '星璃美酒双倍券','Celeste Wine Double Voucher','Cupón de vino doble de Celeste','Bon de vin doublé de Céleste','Kupon Anggur Ganda Xingli','Celeste-Weinverdopplungs-Gutschein','성리 와인 2배 쿠폰','星璃美酒雙倍券','Купон удвоения вина Селесты','Купон подвоєння вина Селести','セレステの美酒2倍券','Buono Vino Doppio di Celeste','Kupon Podwojenia Wina Celeste','Cupom de Vinho em Dobro da Celeste','Celeste Çift Şarap Kuponu','คูปองไวน์สองเท่าเซเลสต์'])
add('TXT_Item_Desc_3791004', [
 '活动期间购买指定19.99美元美酒礼包时使用，异国美酒由10瓶增至20瓶，不加倍钻石、VIP点数或老虎机币。活动结束后失效。',
 'Use when purchasing the specified $19.99 Wine Pack during the event to increase Exotic Wine from 10 to 20 bottles. Diamonds, VIP Points and Slot Tokens are not doubled. Expires when the event ends.',
 'Úsalo al comprar el paquete de vino indicado de 19.99 USD durante el evento para aumentar el vino exótico de 10 a 20 botellas. No duplica diamantes, puntos VIP ni fichas de tragamonedas. Caduca al terminar el evento.',
 'Utilisez-le lors de l’achat du pack de vin désigné à 19.99 USD pendant l’événement pour faire passer le vin exotique de 10 à 20 bouteilles. Les diamants, points VIP et jetons de machine à sous ne sont pas doublés. Expire à la fin de l’événement.',
 'Gunakan saat membeli Paket Anggur tertentu seharga 19.99 USD selama event untuk menambah Anggur Eksotis dari 10 menjadi 20 botol. Berlian, Poin VIP, dan Token Slot tidak digandakan. Kedaluwarsa saat event berakhir.',
 'Beim Kauf des angegebenen Weinpakets für 19.99 USD während des Events verwendbar: Erhöht Exotischen Wein von 10 auf 20 Flaschen. Diamanten, VIP-Punkte und Spielautomat-Marken werden nicht verdoppelt. Verfällt nach Eventende.',
 '이벤트 기간 중 지정된 19.99달러 와인 패키지 구매 시 사용하면 이국의 맛있는 술이 10병에서 20병으로 증가합니다. 다이아몬드, VIP 포인트, 슬롯 코인은 2배가 되지 않습니다. 이벤트 종료 후 만료됩니다.',
 '活動期間購買指定19.99美元美酒禮包時使用，異國美酒由10瓶增至20瓶，不加倍鑽石、VIP點數或老虎機幣。活動結束後失效。',
 'Используйте при покупке указанного набора вина за 19.99 доллара США во время события, чтобы увеличить количество экзотического вина с 10 до 20 бутылок. Алмазы, очки VIP и жетоны игрового автомата не удваиваются. Истекает после окончания события.',
 'Використайте під час купівлі вказаного набору вина за 19.99 долара США протягом події, щоб збільшити кількість екзотичного вина з 10 до 20 пляшок. Діаманти, очки VIP і жетони грального автомата не подвоюються. Термін дії закінчується після завершення події.',
 'イベント期間中、指定の19.99米ドルの美酒パックを購入する際に使用すると、異国の美酒が10本から20本になります。ダイヤ、VIPポイント、スロットコインは2倍になりません。イベント終了後は無効になります。',
 'Usalo acquistando il pacchetto vino indicato da 19.99 USD durante l’evento per aumentare il Vino Esotico da 10 a 20 bottiglie. Diamanti, punti VIP e gettoni slot non vengono raddoppiati. Scade al termine dell’evento.',
 'Użyj podczas zakupu wskazanego pakietu wina za 19.99 USD w trakcie wydarzenia, aby zwiększyć liczbę butelek Egzotycznego Wina z 10 do 20. Diamenty, punkty VIP i żetony automatu nie zostaną podwojone. Wygasa po zakończeniu wydarzenia.',
 'Use ao comprar o pacote de vinho indicado de 19.99 USD durante o evento para aumentar o Vinho Exótico de 10 para 20 garrafas. Diamantes, pontos VIP e fichas de caça-níqueis não são dobrados. Expira ao fim do evento.',
 'Etkinlik sırasında belirtilen 19.99 USD fiyatlı Şarap Paketini satın alırken kullanarak Egzotik Şarabı 10 şişeden 20 şişeye çıkar. Elmaslar, VIP Puanları ve Slot Jetonları ikiye katlanmaz. Etkinlik sonunda geçersiz olur.',
 'ใช้เมื่อซื้อแพ็กไวน์ราคา 19.99 ดอลลาร์สหรัฐที่กำหนดในช่วงกิจกรรม เพื่อเพิ่มไวน์ต่างแดนจาก 10 ขวดเป็น 20 ขวด โดยไม่เพิ่มเพชร คะแนน VIP หรือเหรียญสล็อตเป็นสองเท่า คูปองหมดอายุเมื่อกิจกรรมสิ้นสุด'])
add('TXT_ActvOnline_ActvName_103791', [
 '星璃老虎机','Celeste Slots','Tragamonedas de Celeste','Machine à sous de Céleste','Slot Xingli','Celestes Spielautomat','성리 슬롯','星璃老虎機','Игровой автомат Селесты','Гральний автомат Селести','セレステのスロット','Slot di Celeste','Automat Celeste','Caça-níqueis da Celeste','Celeste Slotları','สล็อตเซเลสต์'])
add('TXT_ActvOnline_ActvDesc_103791', [
 '消耗老虎机币赢取奖励，累计2500/4000枚领取星璃普通/私密皮肤；至尊皮肤仅由积分榜前20名获得。',
 'Spend Slot Tokens to win rewards. Spend 2500/4000 in total to claim Celeste’s regular/intimate skin, respectively. The supreme skin is exclusive to the top 20 on the points leaderboard.',
 'Gasta fichas de tragamonedas para ganar recompensas. Gasta un total de 2500/4000 para reclamar la skin normal/íntima de Celeste, respectivamente. La skin suprema es exclusiva de los 20 primeros de la clasificación por puntos.',
 'Dépensez des jetons de machine à sous pour gagner des récompenses. Dépensez 2500/4000 jetons au total pour obtenir le skin standard/intime de Céleste, respectivement. Le skin suprême est réservé aux 20 premiers du classement par points.',
 'Habiskan Token Slot untuk memenangkan hadiah. Habiskan total 2500/4000 token untuk mengklaim skin biasa/intim Xingli, masing-masing. Skin tertinggi hanya untuk 20 besar di papan peringkat poin.',
 'Gib Spielautomat-Marken aus, um Belohnungen zu gewinnen. Gib insgesamt 2500/4000 aus, um Celestes normalen/intimen Skin zu erhalten. Der höchste Skin ist ausschließlich für die Top 20 der Punkte-Rangliste bestimmt.',
 '슬롯 코인을 소모해 보상을 획득하세요. 누적 2500개/4000개를 소모하면 각각 성리 일반/프라이빗 스킨을 받을 수 있습니다. 최고급 스킨은 포인트 랭킹 상위 20명만 획득할 수 있습니다.',
 '消耗老虎機幣贏取獎勵，累計2500/4000枚領取星璃普通/私密皮膚；至尊皮膚僅由積分榜前20名獲得。',
 'Тратьте жетоны игрового автомата и получайте награды. Потратьте суммарно 2500/4000 жетонов, чтобы получить обычный/интимный облик Селесты соответственно. Высший облик доступен только 20 лучшим игрокам рейтинга очков.',
 'Витрачайте жетони грального автомата й отримуйте нагороди. Витратьте загалом 2500/4000 жетонів, щоб отримати звичайний/інтимний вигляд Селести відповідно. Найвищий вигляд доступний лише 20 найкращим гравцям рейтингу очок.',
 'スロットコインを消費して報酬を獲得しましょう。累計2500枚/4000枚を消費すると、それぞれセレステの通常/プライベートスキンを受け取れます。至尊スキンはポイントランキング上位20名限定です。',
 'Spendi gettoni slot per vincere ricompense. Spendine 2500/4000 in totale per ottenere rispettivamente la skin normale/intima di Celeste. La skin suprema è riservata ai primi 20 della classifica punti.',
 'Wydawaj żetony automatu, aby zdobywać nagrody. Wydaj łącznie 2500/4000 żetonów, aby odebrać odpowiednio zwykłą/intymną skórkę Celeste. Najwyższa skórka jest dostępna wyłącznie dla 20 najlepszych graczy rankingu punktowego.',
 'Gaste fichas de caça-níqueis para ganhar recompensas. Gaste 2500/4000 no total para resgatar a skin normal/íntima da Celeste, respectivamente. A skin suprema é exclusiva dos 20 primeiros no ranking de pontos.',
 'Slot Jetonu harcayarak ödüller kazan. Toplam 2500/4000 jeton harcayarak sırasıyla Celeste’nin normal/özel kostümünü al. Yüce kostüm yalnızca puan sıralamasındaki ilk 20 oyuncuya verilir.',
 'ใช้เหรียญสล็อตเพื่อรับรางวัล ใช้สะสมครบ 2500/4000 เหรียญเพื่อรับสกินทั่วไป/สกินส่วนตัวของเซเลสต์ตามลำดับ สกินสูงสุดมอบให้เฉพาะ 20 อันดับแรกในกระดานคะแนนเท่านั้น'])
add('TXT_ActvOnline_ActvDesc_103793', [
 '使用星璃纪念勋章兑换奖励。','Exchange Celeste Commemorative Medals for rewards.','Canjea medallas conmemorativas de Celeste por recompensas.','Échangez des médailles commémoratives de Céleste contre des récompenses.','Tukarkan Medali Peringatan Xingli dengan hadiah.','Tausche Celeste-Gedenkmedaillen gegen Belohnungen.','성리 기념 메달을 보상으로 교환하세요.','使用星璃紀念勳章兌換獎勵。','Обменивайте памятные медали Селесты на награды.','Обмінюйте пам’ятні медалі Селести на нагороди.','セレステの記念メダルを報酬と交換しましょう。','Scambia le Medaglie Commemorative di Celeste con ricompense.','Wymieniaj Pamiątkowe Medale Celeste na nagrody.','Troque Medalhas Comemorativas da Celeste por recompensas.','Celeste Hatıra Madalyalarını ödüllerle takas et.','ใช้เหรียญที่ระลึกเซเลสต์แลกรางวัล'])
add('TXT_Item_ObtainTips_5304412', [
 '通过星璃老虎机兑换商店获取','Obtain from the Celeste Slots Exchange Shop','Se obtiene en la tienda de canje de las tragamonedas de Celeste','À obtenir dans la boutique d’échange de la machine à sous de Céleste','Dapatkan dari Toko Penukaran Slot Xingli','Im Tauschladen von Celestes Spielautomaten erhältlich','성리 슬롯 교환 상점에서 획득','通過星璃老虎機兌換商店獲取','Можно получить в обменном магазине игрового автомата Селесты','Можна отримати в обмінній крамниці грального автомата Селести','セレステのスロット交換ショップで獲得','Ottieni dal Negozio Scambi delle Slot di Celeste','Do zdobycia w sklepie wymiany automatu Celeste','Obtenha na Loja de Trocas dos Caça-níqueis da Celeste','Celeste Slotları Takas Mağazasından edin','รับได้จากร้านแลกเปลี่ยนสล็อตเซเลสต์'])
add('TXT_Pack_Name_3791100', [
 '星璃每日免费币','Celeste Daily Free Token','Ficha gratis diaria de Celeste','Jeton gratuit quotidien de Céleste','Token Gratis Harian Xingli','Celestes tägliche Gratismarke','성리 일일 무료 코인','星璃每日免費幣','Ежедневный бесплатный жетон Селесты','Щоденний безкоштовний жетон Селести','セレステの毎日無料コイン','Gettone Gratuito Giornaliero di Celeste','Codzienny Darmowy Żeton Celeste','Ficha Grátis Diária da Celeste','Celeste Günlük Ücretsiz Jeton','เหรียญฟรีประจำวันเซเลสต์'])
add('|'.join(f'TXT_Pack_Name_{i}' for i in range(3791101,3791106)), [
 '星璃老虎机币礼包','Celeste Slot Token Pack','Paquete de fichas de tragamonedas de Celeste','Pack de jetons de machine à sous de Céleste','Paket Token Slot Xingli','Celeste-Spielautomat-Markenpaket','성리 슬롯 코인 패키지','星璃老虎機幣禮包','Набор жетонов игрового автомата Селесты','Набір жетонів грального автомата Селести','セレステのスロットコインパック','Pacchetto Gettoni Slot di Celeste','Pakiet Żetonów Automatu Celeste','Pacote de Fichas de Caça-níqueis da Celeste','Celeste Slot Jetonu Paketi','แพ็กเหรียญสล็อตเซเลสต์'])
add('TXT_Pack_Name_3791106', [
 '星璃美酒礼包','Celeste Wine Pack','Paquete de vino de Celeste','Pack de vin de Céleste','Paket Anggur Xingli','Celeste-Weinpaket','성리 와인 패키지','星璃美酒禮包','Набор вина Селесты','Набір вина Селести','セレステの美酒パック','Pacchetto Vino di Celeste','Pakiet Wina Celeste','Pacote de Vinho da Celeste','Celeste Şarap Paketi','แพ็กไวน์เซเลสต์'])
add('|'.join(f'TXT_Pack_Name_{i}' for i in [211241,211242,211246,211248]), [
 '星璃老虎机币抢购礼包','Celeste Slot Token Flash Sale Pack','Paquete de oferta relámpago de fichas de tragamonedas de Celeste','Pack de vente flash de jetons de machine à sous de Céleste','Paket Flash Sale Token Slot Xingli','Celeste-Spielautomat-Marken-Blitzangebot','성리 슬롯 코인 타임 세일 패키지','星璃老虎機幣搶購禮包','Акционный набор жетонов игрового автомата Селесты','Акційний набір жетонів грального автомата Селести','セレステのスロットコインタイムセールパック','Pacchetto Offerta Lampo Gettoni Slot di Celeste','Błyskawiczna Oferta Żetonów Automatu Celeste','Pacote de Oferta Relâmpago de Fichas de Caça-níqueis da Celeste','Celeste Slot Jetonu Flaş İndirim Paketi','แพ็กแฟลชเซลเหรียญสล็อตเซเลสต์'])
add('TXT_ChainPack_Name_3791', [
 '星璃老虎机每日礼包','Celeste Slots Daily Packs','Paquetes diarios de las tragamonedas de Celeste','Packs quotidiens de la machine à sous de Céleste','Paket Harian Slot Xingli','Celestes tägliche Spielautomat-Pakete','성리 슬롯 일일 패키지','星璃老虎機每日禮包','Ежедневные наборы игрового автомата Селесты','Щоденні набори грального автомата Селести','セレステのスロットデイリーパック','Pacchetti Giornalieri delle Slot di Celeste','Codzienne Pakiety Automatu Celeste','Pacotes Diários dos Caça-níqueis da Celeste','Celeste Slotları Günlük Paketleri','แพ็กประจำวันสล็อตเซเลสต์'])
add('TXT_ActvExchange_Label_3791001', ['<size=40>50%</size>']*16)
add('TXT_ActvExchange_Label_3791002|TXT_ActvExchange_Label_3791003', [
 '专属','Exclusive','Exclusivo','Exclusif','Eksklusif','Exklusiv','전용','專屬','Эксклюзивный','Ексклюзивний','専属','Esclusivo','Ekskluzywny','Exclusivo','Özel','เฉพาะตัว'])
add('TXT_ActvExchange_Label_3791008', ['83%']*16)

(E / 'i18n_numeric_v1.json').write_text(json.dumps(TEXT,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
audit = E / 'client_offline' / 'i18n_numeric_v1_audit.tsv'
with audit.open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f,delimiter='\t',lineterminator='\n')
    writer.writerow(['optional']*3+LANGS)
    writer.writerow(['string']*19)
    writer.writerow(['键值','校对结果','中文修改备份']+LANGS)
    writer.writerow(['','Key','Value']+['Value']*16)
    for k,values in TEXT.items():writer.writerow([k,'AI','']+[values[l] for l in LANGS])
print(json.dumps({'keys':len(TEXT),'languages':LANGS,'json':str(E/'i18n_numeric_v1.json'),'audit_tsv':str(audit)},ensure_ascii=False))
