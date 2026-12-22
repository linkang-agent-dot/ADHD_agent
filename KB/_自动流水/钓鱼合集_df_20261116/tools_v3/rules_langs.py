# -*- coding: utf-8 -*-
"""Build langs.json for rules_rows_v3.py. Markup: *x* = yellow, section title via SEC wrapper."""
import json, re, sys, io
BS_N = chr(92) + 'n'
G = '<color=#18962D>'; Y = '<color=#FFF500>'; E = '</color>'
def mk(s):
    return re.sub(r'\*([^*]+)\*', lambda m: Y + m.group(1) + E, s)
BR = {'zh': '【{}】', 'jp': '【{}】', 'id': '【{}】', 'kr': '[{}]'}
def sec(lang, t): return G + BR.get(lang, '{}').format(t) + E
def page(lang, blocks):
    out = []
    for i, (title, items) in enumerate(blocks):
        if i: out.append('')
        out.append(sec(lang, title))
        out += [mk(x) for x in items]
    return BS_N.join(out)

L = {}
# ---------- zh (Traditional) ----------
L['zh'] = dict(
 how='怎麼釣', coin='魚幣與積分', rank='排行', rule='規則', table='升級經驗與新魚',
 p1=[['1.點擊「開始釣魚」拋竿，每釣到1條魚消耗*1個魚餌*。',
      '2.指針進入*綠色區域*時點擊搖柄，收線進度增加；點偏了進度減少。',
      '3.進度填滿即釣到魚；進度降到底，魚會脫鉤。',
      '4.裝備高級魚竿後，可選擇*{7}*一次釣多條；最高級魚竿可*跳過動畫*，獎勵不變。'],
     ['1.每釣到1條魚獲得魚幣，數量由魚的品質決定：普通*{0}魚幣*、稀有*{1}魚幣*、史詩*{2}魚幣*、傳說*{3}魚幣*。',
      '2.升級魚竿後，釣魚所得魚幣提升至*{4}倍*、*{5}倍*、*{6}倍*。',
      '3.獲得多少魚幣，就增加多少*排行積分*。',
      '4.魚幣可以兌換道具，兌換*不會扣除排行積分*。'],
     ['1.每日榜：當日積分達到*{8}*即可上榜，每日*0點（伺服器時間）*重新開始。',
      '2.總榜：本期累計積分達到*{9}*即可上榜。',
      '3.榜單結束後，按名次發放獎勵。']],
 p2=['1.每釣到1條魚獲得*1點釣魚經驗*，累計經驗達到要求即升級。',
     '2.每升1級都會解鎖*新魚種*，可釣的魚越來越多。',
     '3.等級越高，額外收集目標的*獎勵越高*。'],
 p3=['1.每輪隨機出*3種目標魚*。每種第一次釣到，額外獲得一筆魚幣（*命中獎勵*）。3種都釣到後，再獲得一筆*集齊獎勵*，並自動開始下一輪。',
     '2.這些獎勵在普通魚幣之外另算，*不享受魚竿加成*。',
     '3.每輪隨機為*基礎輪*、*進階輪*或*高階輪*：輪次越高，目標魚越稀有，獎勵也越多。',
     '4.獎勵隨釣魚等級提高。'],
 row='{0}：命中 *+{1}魚幣*｜集齊 *+{2}魚幣*', lrow='{0}：經驗*{1}*｜{2}', fc='{0}×{1}', sep='、')
# ---------- en ----------
L['en'] = dict(
 how='How to Fish', coin='Fish Coins & Points', rank='Rankings', rule='Rules', table='Level EXP & New Fish',
 p1=[['1. Tap "Start Fishing" to cast. Each fish caught uses *1 Bait*.',
      '2. Tap the reel when the pointer is in the *green zone* to increase reeling progress; a miss lowers it.',
      '3. Fill the progress bar to land the fish; if it drops to zero, the fish gets away.',
      '4. With an advanced rod you can choose *{7}* to catch several fish at once; the top rod can *skip the animation* with the same rewards.'],
     ['1. Each fish caught gives Fish Coins based on its quality: Common *{0} Fish Coins*, Rare *{1} Fish Coins*, Epic *{2} Fish Coins*, Legendary *{3} Fish Coins*.',
      '2. Upgraded rods raise Fish Coins from fishing to *x{4}*, *x{5}* and *x{6}*.',
      '3. Every Fish Coin you earn adds the same amount of *ranking points*.',
      '4. Fish Coins can be exchanged for items; exchanging *does not reduce ranking points*.'],
     ['1. Daily Ranking: reach *{8}* points in a day to be ranked. Resets daily at *00:00 (server time)*.',
      '2. Overall Ranking: reach *{9}* total points this event to be ranked.',
      '3. Rewards are sent by rank when the ranking ends.']],
 p2=['1. Each fish caught gives *1 Fishing EXP*. Level up when your total EXP reaches the requirement.',
     '2. Every level unlocks *new fish*, so more kinds of fish can be caught.',
     '3. The higher your level, the *bigger the Bonus Target rewards*.'],
 p3=['1. Each round picks *3 target fish* at random. The first catch of each gives extra Fish Coins (*Hit Reward*). Catch all 3 for a *Set Reward*, then a new round starts automatically.',
     '2. These rewards are on top of normal Fish Coins and *do not get rod bonuses*.',
     '3. Each round is randomly a *Basic Round*, *Advanced Round* or *Elite Round*: the higher the round, the rarer the target fish and the bigger the rewards.',
     '4. Rewards increase with your Fishing Level.'],
 row='{0}: Hit *+{1} Fish Coins* | Set *+{2} Fish Coins*', lrow='{0}: EXP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- sp ----------
L['sp'] = dict(
 how='Cómo pescar', coin='Monedas de Pescado y puntos', rank='Clasificación', rule='Reglas', table='EXP de nivel y peces nuevos',
 p1=[['1. Toca "Empezar a pescar" para lanzar. Cada pez capturado consume *1 Cebo*.',
      '2. Toca el carrete cuando el indicador esté en la *zona verde* para aumentar el progreso; si fallas, baja.',
      '3. Llena la barra de progreso para capturar el pez; si llega a cero, el pez se escapa.',
      '4. Con una caña avanzada puedes elegir *{7}* para pescar varios peces a la vez; la mejor caña puede *saltar la animación* con las mismas recompensas.'],
     ['1. Cada pez capturado da Monedas de Pescado según su calidad: Común *{0} Monedas de Pescado*, Raro *{1} Monedas de Pescado*, Épico *{2} Monedas de Pescado*, Legendario *{3} Monedas de Pescado*.',
      '2. Mejorar la caña aumenta las Monedas de Pescado obtenidas a *x{4}*, *x{5}* y *x{6}*.',
      '3. Cada Moneda de Pescado obtenida suma la misma cantidad de *puntos de clasificación*.',
      '4. Las Monedas de Pescado se canjean por objetos; canjear *no resta puntos de clasificación*.'],
     ['1. Clasificación diaria: consigue *{8}* puntos en el día para entrar. Se reinicia cada día a las *00:00 (hora del servidor)*.',
      '2. Clasificación general: consigue *{9}* puntos acumulados en este evento para entrar.',
      '3. Al terminar la clasificación, las recompensas se envían según el puesto.']],
 p2=['1. Cada pez capturado da *1 EXP de pesca*. Subes de nivel al alcanzar la EXP total requerida.',
     '2. Cada nivel desbloquea *peces nuevos*, así puedes pescar más tipos.',
     '3. Cuanto mayor sea el nivel, *mayores las recompensas* de los objetivos extra.'],
 p3=['1. Cada ronda elige *3 peces objetivo* al azar. La primera captura de cada uno da Monedas de Pescado extra (*recompensa de acierto*). Al capturar los 3 obtienes una *recompensa de colección* y empieza otra ronda automáticamente.',
     '2. Estas recompensas se suman a las Monedas de Pescado normales y *no reciben bonus de caña*.',
     '3. Cada ronda es al azar *Ronda básica*, *Ronda avanzada* o *Ronda superior*: cuanto más alta, más raros los peces objetivo y mayores las recompensas.',
     '4. Las recompensas aumentan con el nivel de pesca.'],
 row='{0}: Acierto *+{1} Monedas de Pescado* | Colección *+{2} Monedas de Pescado*', lrow='{0}: EXP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- fr ----------
L['fr'] = dict(
 how='Comment pêcher', coin='Pièces de poisson et points', rank='Classements', rule='Règles', table='EXP de niveau et nouveaux poissons',
 p1=[['1. Touchez « Commencer la pêche » pour lancer. Chaque poisson attrapé consomme *1 Appât*.',
      '2. Touchez le moulinet quand l\'aiguille est dans la *zone verte* pour faire avancer la progression ; un raté la fait reculer.',
      '3. Remplissez la barre pour attraper le poisson ; si elle tombe à zéro, le poisson s\'échappe.',
      '4. Avec une canne avancée, vous pouvez choisir *{7}* pour pêcher plusieurs poissons d\'un coup ; la meilleure canne peut *passer l\'animation*, récompenses identiques.'],
     ['1. Chaque poisson attrapé donne des Pièces de poisson selon sa qualité : Commun *{0} Pièces de poisson*, Rare *{1} Pièces de poisson*, Épique *{2} Pièces de poisson*, Légendaire *{3} Pièces de poisson*.',
      '2. Améliorer la canne porte les Pièces de poisson gagnées à *x{4}*, *x{5}* et *x{6}*.',
      '3. Chaque Pièce de poisson gagnée ajoute autant de *points de classement*.',
      '4. Les Pièces de poisson s\'échangent contre des objets ; l\'échange *ne retire pas de points de classement*.'],
     ['1. Classement quotidien : atteignez *{8}* points dans la journée pour être classé. Réinitialisation chaque jour à *00h00 (heure du serveur)*.',
      '2. Classement général : atteignez *{9}* points cumulés pendant l\'événement pour être classé.',
      '3. À la fin du classement, les récompenses sont envoyées selon le rang.']],
 p2=['1. Chaque poisson attrapé donne *1 EXP de pêche*. Vous montez de niveau quand l\'EXP totale atteint le seuil.',
     '2. Chaque niveau débloque de *nouveaux poissons* : vous pouvez en pêcher toujours plus.',
     '3. Plus votre niveau est élevé, plus les *récompenses des objectifs bonus* sont grandes.'],
 p3=['1. Chaque manche tire *3 poissons cibles* au hasard. La première prise de chacun donne des Pièces de poisson en plus (*récompense de prise*). Attrapez les 3 pour une *récompense de collection*, puis une nouvelle manche commence automatiquement.',
     '2. Ces récompenses s\'ajoutent aux Pièces de poisson normales et *ne bénéficient pas du bonus de canne*.',
     '3. Chaque manche est au hasard une *Manche de base*, *Manche avancée* ou *Manche supérieure* : plus elle est haute, plus les poissons cibles sont rares et les récompenses grandes.',
     '4. Les récompenses augmentent avec le niveau de pêche.'],
 row='{0} : Prise *+{1} Pièces de poisson* | Collection *+{2} Pièces de poisson*', lrow='{0} : EXP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- id ----------
L['id'] = dict(
 how='Cara Memancing', coin='Koin Ikan & Poin', rank='Peringkat', rule='Aturan', table='EXP Level & Ikan Baru',
 p1=[['1. Ketuk "Mulai Memancing" untuk melempar kail. Setiap ikan yang ditangkap memakai *1 Umpan*.',
      '2. Ketuk gulungan saat penunjuk berada di *area hijau* untuk menambah progres; jika meleset, progres berkurang.',
      '3. Penuhi progres untuk menangkap ikan; jika progres habis, ikan lepas.',
      '4. Dengan joran tingkat tinggi kamu bisa memilih *{7}* untuk menangkap beberapa ikan sekaligus; joran tertinggi bisa *melewati animasi* dengan hadiah yang sama.'],
     ['1. Setiap ikan yang ditangkap memberi Koin Ikan sesuai kualitasnya: Biasa *{0} Koin Ikan*, Langka *{1} Koin Ikan*, Epik *{2} Koin Ikan*, Legenda *{3} Koin Ikan*.',
      '2. Meningkatkan joran menaikkan Koin Ikan dari memancing menjadi *x{4}*, *x{5}*, dan *x{6}*.',
      '3. Setiap Koin Ikan yang didapat menambah *poin peringkat* dengan jumlah yang sama.',
      '4. Koin Ikan bisa ditukar dengan item; penukaran *tidak mengurangi poin peringkat*.'],
     ['1. Peringkat Harian: capai *{8}* poin dalam sehari untuk masuk peringkat. Direset setiap hari pukul *00:00 (waktu server)*.',
      '2. Peringkat Total: capai *{9}* poin kumulatif di event ini untuk masuk peringkat.',
      '3. Saat peringkat berakhir, hadiah dikirim sesuai peringkat.']],
 p2=['1. Setiap ikan yang ditangkap memberi *1 EXP Memancing*. Naik level saat total EXP mencapai syarat.',
     '2. Setiap naik level membuka *ikan baru*, jadi semakin banyak jenis ikan yang bisa ditangkap.',
     '3. Semakin tinggi level, semakin *besar hadiah Target Bonus*.'],
 p3=['1. Setiap putaran memilih *3 ikan target* secara acak. Tangkapan pertama tiap jenis memberi Koin Ikan tambahan (*Hadiah Kena*). Tangkap ketiganya untuk *Hadiah Lengkap*, lalu putaran baru dimulai otomatis.',
     '2. Hadiah ini dihitung di luar Koin Ikan biasa dan *tidak mendapat bonus joran*.',
     '3. Setiap putaran acak menjadi *Putaran Dasar*, *Putaran Lanjutan*, atau *Putaran Elite*: semakin tinggi putaran, semakin langka ikan target dan semakin besar hadiahnya.',
     '4. Hadiah meningkat seiring Level Memancing.'],
 row='{0}: Kena *+{1} Koin Ikan* | Lengkap *+{2} Koin Ikan*', lrow='{0}: EXP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- de ----------
L['de'] = dict(
 how='So wird geangelt', coin='Fischmünzen & Punkte', rank='Ranglisten', rule='Regeln', table='Stufen-EP & neue Fische',
 p1=[['1. Tippe auf „Angeln starten", um auszuwerfen. Jeder gefangene Fisch verbraucht *1 Köder*.',
      '2. Tippe auf die Rolle, wenn der Zeiger im *grünen Bereich* ist, um den Fortschritt zu erhöhen; ein Fehlversuch senkt ihn.',
      '3. Ist der Balken voll, ist der Fisch gefangen; fällt er auf null, entkommt der Fisch.',
      '4. Mit einer besseren Angel kannst du *{7}* wählen und mehrere Fische auf einmal fangen; die beste Angel kann die *Animation überspringen*, die Belohnungen bleiben gleich.'],
     ['1. Jeder gefangene Fisch gibt Fischmünzen je nach Qualität: Gewöhnlich *{0} Fischmünzen*, Selten *{1} Fischmünzen*, Episch *{2} Fischmünzen*, Legendär *{3} Fischmünzen*.',
      '2. Verbesserte Angeln erhöhen die Fischmünzen aus dem Angeln auf *x{4}*, *x{5}* und *x{6}*.',
      '3. Jede verdiente Fischmünze bringt genauso viele *Ranglistenpunkte*.',
      '4. Fischmünzen können gegen Gegenstände getauscht werden; Tauschen *zieht keine Ranglistenpunkte ab*.'],
     ['1. Tagesrangliste: Erreiche an einem Tag *{8}* Punkte, um gelistet zu werden. Neustart täglich um *0:00 Uhr (Serverzeit)*.',
      '2. Gesamtrangliste: Erreiche in diesem Event insgesamt *{9}* Punkte, um gelistet zu werden.',
      '3. Nach Ende der Rangliste werden Belohnungen nach Platzierung verschickt.']],
 p2=['1. Jeder gefangene Fisch gibt *1 Angel-EP*. Du steigst auf, sobald deine Gesamt-EP die Anforderung erreichen.',
     '2. Jede Stufe schaltet *neue Fische* frei, so kannst du immer mehr Arten fangen.',
     '3. Je höher die Stufe, desto *höher die Belohnungen der Bonusziele*.'],
 p3=['1. Jede Runde werden *3 Zielfische* zufällig gewählt. Der erste Fang jeder Art gibt zusätzliche Fischmünzen (*Trefferbelohnung*). Fange alle 3 für eine *Sammelbelohnung*, dann beginnt automatisch eine neue Runde.',
     '2. Diese Belohnungen kommen zu den normalen Fischmünzen hinzu und *erhalten keinen Angelbonus*.',
     '3. Jede Runde ist zufällig eine *Basisrunde*, *Fortgeschrittene Runde* oder *Eliterunde*: Je höher die Runde, desto seltener die Zielfische und desto größer die Belohnungen.',
     '4. Die Belohnungen steigen mit deiner Angelstufe.'],
 row='{0}: Treffer *+{1} Fischmünzen* | Sammeln *+{2} Fischmünzen*', lrow='{0}: EP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- kr ----------
L['kr'] = dict(
 how='낚시 방법', coin='물고기 코인 & 포인트', rank='랭킹', rule='규칙', table='레벨 경험치 & 새 물고기',
 p1=[['1. "낚시 시작"을 눌러 낚싯대를 던지세요. 물고기 1마리를 낚을 때마다 *미끼 1개*를 소모합니다.',
      '2. 포인터가 *초록색 구역*에 있을 때 릴을 누르면 진행도가 오르고, 빗나가면 내려갑니다.',
      '3. 진행도를 가득 채우면 물고기를 낚고, 0이 되면 물고기가 도망갑니다.',
      '4. 상급 낚싯대를 장착하면 *{7}*를 선택해 한 번에 여러 마리를 낚을 수 있고, 최고급 낚싯대는 *연출을 건너뛸* 수 있으며 보상은 같습니다.'],
     ['1. 물고기를 낚을 때마다 등급에 따라 물고기 코인을 획득합니다: 일반 *{0} 물고기 코인*, 희귀 *{1} 물고기 코인*, 에픽 *{2} 물고기 코인*, 전설 *{3} 물고기 코인*.',
      '2. 낚싯대를 업그레이드하면 낚시로 얻는 물고기 코인이 *{4}배*, *{5}배*, *{6}배*로 늘어납니다.',
      '3. 획득한 물고기 코인만큼 *랭킹 포인트*가 증가합니다.',
      '4. 물고기 코인은 아이템으로 교환할 수 있으며, 교환해도 *랭킹 포인트는 차감되지 않습니다*.'],
     ['1. 일일 랭킹: 당일 포인트 *{8}* 이상이면 랭킹에 오르며, 매일 *0시(서버 시간)*에 초기화됩니다.',
      '2. 종합 랭킹: 이번 이벤트 누적 포인트 *{9}* 이상이면 랭킹에 오릅니다.',
      '3. 랭킹 종료 후 순위에 따라 보상이 지급됩니다.']],
 p2=['1. 물고기 1마리를 낚을 때마다 *낚시 경험치 1*을 얻으며, 누적 경험치가 조건에 도달하면 레벨업합니다.',
     '2. 레벨이 오를 때마다 *새 물고기*가 해금되어 낚을 수 있는 물고기가 늘어납니다.',
     '3. 레벨이 높을수록 추가 수집 목표의 *보상이 커집니다*.'],
 p3=['1. 매 회차 *목표 물고기 3종*이 무작위로 정해집니다. 종류별로 처음 낚으면 물고기 코인을 추가로 받고(*적중 보상*), 3종을 모두 낚으면 *수집 완료 보상*을 받은 뒤 자동으로 다음 회차가 시작됩니다.',
     '2. 이 보상은 일반 물고기 코인과 별도로 계산되며 *낚싯대 보너스가 적용되지 않습니다*.',
     '3. 매 회차는 *기본 회차*, *상급 회차*, *최상급 회차* 중 무작위입니다. 회차가 높을수록 목표 물고기가 희귀하고 보상도 많습니다.',
     '4. 보상은 낚시 레벨에 따라 증가합니다.'],
 row='{0}: 적중 *+{1} 물고기 코인* | 수집 *+{2} 물고기 코인*', lrow='{0}: 경험치 *{1}* | {2}', fc='{0}×{1}', sep=', ')
# ---------- ru ----------
L['ru'] = dict(
 how='Как ловить', coin='Рыбьи монеты и очки', rank='Рейтинги', rule='Правила', table='Опыт уровней и новые рыбы',
 p1=[['1. Нажмите «Начать рыбалку», чтобы закинуть удочку. Каждая пойманная рыба расходует *1 Приманку*.',
      '2. Нажимайте на катушку, когда стрелка в *зелёной зоне*, — прогресс растёт; при промахе он падает.',
      '3. Заполните шкалу, чтобы поймать рыбу; если она опустеет, рыба сорвётся.',
      '4. С улучшенной удочкой можно выбрать *{7}* и ловить несколько рыб сразу; лучшая удочка может *пропустить анимацию*, награды те же.'],
     ['1. За каждую пойманную рыбу даются Рыбьи монеты в зависимости от качества: Общее *{0} Рыбьих монет*, Редкий *{1} Рыбьих монет*, Эпический *{2} Рыбьих монет*, Легендарный *{3} Рыбьих монет*.',
      '2. Улучшенная удочка увеличивает Рыбьи монеты за рыбалку до *x{4}*, *x{5}* и *x{6}*.',
      '3. Сколько Рыбьих монет получено, столько же добавляется *очков рейтинга*.',
      '4. Рыбьи монеты можно обменять на предметы; обмен *не уменьшает очки рейтинга*.'],
     ['1. Дневной рейтинг: наберите за день *{8}* очков, чтобы попасть в рейтинг. Сброс ежедневно в *00:00 (время сервера)*.',
      '2. Общий рейтинг: наберите за событие *{9}* очков, чтобы попасть в рейтинг.',
      '3. После окончания рейтинга награды выдаются по местам.']],
 p2=['1. За каждую пойманную рыбу даётся *1 опыт рыбалки*. Уровень повышается, когда общий опыт достигает порога.',
     '2. Каждый уровень открывает *новых рыб* — видов для ловли становится больше.',
     '3. Чем выше уровень, тем *больше награды доп. целей*.'],
 p3=['1. В каждом раунде случайно выбираются *3 целевые рыбы*. За первый улов каждой — дополнительные Рыбьи монеты (*награда за попадание*). Поймав все 3, получите *награду за сбор*, и автоматически начнётся новый раунд.',
     '2. Эти награды начисляются сверх обычных Рыбьих монет и *не получают бонус удочки*.',
     '3. Каждый раунд случайно становится *Базовым раундом*, *Продвинутым раундом* или *Высшим раундом*: чем выше раунд, тем реже целевые рыбы и тем больше награды.',
     '4. Награды растут с уровнем рыбалки.'],
 row='{0}: попадание *+{1} Рыбьих монет* | сбор *+{2} Рыбьих монет*', lrow='{0}: опыт *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- ua ----------
L['ua'] = dict(
 how='Як ловити', coin='Рибні монети та очки', rank='Рейтинги', rule='Правила', table='Досвід рівнів і нові риби',
 p1=[['1. Натисніть «Почати риболовлю», щоб закинути вудку. Кожна спіймана риба витрачає *1 Наживку*.',
      '2. Натискайте на котушку, коли стрілка в *зеленій зоні*, — прогрес зростає; при промаху він падає.',
      '3. Заповніть шкалу, щоб спіймати рибу; якщо вона спорожніє, риба зірветься.',
      '4. З покращеною вудкою можна вибрати *{7}* і ловити кілька риб одразу; найкраща вудка може *пропустити анімацію*, нагороди ті самі.'],
     ['1. За кожну спіймана рибу даються Рибні монети залежно від якості: Загальне *{0} Рибних монет*, Рідкісний *{1} Рибних монет*, Епік *{2} Рибних монет*, Легендарний *{3} Рибних монет*.',
      '2. Покращена вудка збільшує Рибні монети за риболовлю до *x{4}*, *x{5}* і *x{6}*.',
      '3. Скільки Рибних монет отримано, стільки ж додається *очок рейтингу*.',
      '4. Рибні монети можна обміняти на предмети; обмін *не зменшує очки рейтингу*.'],
     ['1. Денний рейтинг: наберіть за день *{8}* очок, щоб потрапити в рейтинг. Скидання щодня о *00:00 (час сервера)*.',
      '2. Загальний рейтинг: наберіть за подію *{9}* очок, щоб потрапити в рейтинг.',
      '3. Після завершення рейтингу нагороди видаються за місцями.']],
 p2=['1. За кожну спіймана рибу дається *1 досвід риболовлі*. Рівень підвищується, коли загальний досвід досягає порогу.',
     '2. Кожен рівень відкриває *нових риб* — видів для лову стає більше.',
     '3. Що вищий рівень, то *більші нагороди дод. цілей*.'],
 p3=['1. У кожному раунді випадково обираються *3 цільові риби*. За перший улов кожної — додаткові Рибні монети (*нагорода за влучання*). Спіймавши всі 3, отримаєте *нагороду за збір*, і автоматично почнеться новий раунд.',
     '2. Ці нагороди нараховуються понад звичайні Рибні монети і *не отримують бонус вудки*.',
     '3. Кожен раунд випадково стає *Базовим раундом*, *Просунутим раундом* або *Вищим раундом*: що вищий раунд, то рідші цільові риби і більші нагороди.',
     '4. Нагороди зростають із рівнем риболовлі.'],
 row='{0}: влучання *+{1} Рибних монет* | збір *+{2} Рибних монет*', lrow='{0}: досвід *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- jp ----------
L['jp'] = dict(
 how='釣り方', coin='フィッシュコインとポイント', rank='ランキング', rule='ルール', table='レベル経験値と新しい魚',
 p1=[['1.「釣り開始」をタップして投げます。魚を1匹釣るごとに*餌を1個*消費します。',
      '2.針が*緑のエリア*に入ったらリールをタップすると進行度が上がり、外すと下がります。',
      '3.進行度が満タンになると魚を釣り上げ、ゼロになると魚に逃げられます。',
      '4.上級の釣り竿を装備すると*{7}*を選んで一度に複数匹釣れます。最上級の釣り竿は*演出をスキップ*でき、報酬は変わりません。'],
     ['1.魚を1匹釣るごとに品質に応じたフィッシュコインを獲得：コモン*{0}フィッシュコイン*、レア*{1}フィッシュコイン*、エピック*{2}フィッシュコイン*、伝説*{3}フィッシュコイン*。',
      '2.釣り竿を強化すると、釣りで得るフィッシュコインが*{4}倍*、*{5}倍*、*{6}倍*になります。',
      '3.獲得したフィッシュコインと同じだけ*ランキングポイント*が増えます。',
      '4.フィッシュコインはアイテムと交換でき、交換しても*ランキングポイントは減りません*。'],
     ['1.デイリーランキング：当日のポイントが*{8}*に達するとランクイン。毎日*0時（サーバー時間）*にリセットされます。',
      '2.総合ランキング：今回の累計ポイントが*{9}*に達するとランクイン。',
      '3.ランキング終了後、順位に応じて報酬が送られます。']],
 p2=['1.魚を1匹釣るごとに*釣り経験値1*を獲得し、累計経験値が条件に達するとレベルアップします。',
     '2.レベルが上がるたびに*新しい魚*が解放され、釣れる魚が増えていきます。',
     '3.レベルが高いほど、追加収集目標の*報酬が多くなります*。'],
 p3=['1.毎ラウンド*目標の魚3種*がランダムに決まります。各種を初めて釣るとフィッシュコインを追加獲得（*ヒット報酬*）。3種すべて釣ると*コンプリート報酬*を獲得し、自動で次のラウンドが始まります。',
     '2.これらの報酬は通常のフィッシュコインとは別に計算され、*釣り竿ボーナスは適用されません*。',
     '3.各ラウンドは*基本ラウンド*、*上級ラウンド*、*最上級ラウンド*のいずれかがランダムで選ばれます。ラウンドが高いほど目標の魚が珍しく、報酬も多くなります。',
     '4.報酬は釣りレベルに応じて上がります。'],
 row='{0}：ヒット *+{1}フィッシュコイン*｜コンプ *+{2}フィッシュコイン*', lrow='{0}：経験値*{1}*｜{2}', fc='{0}×{1}', sep='、')
# ---------- it ----------
L['it'] = dict(
 how='Come pescare', coin='Monete di Pesce e punti', rank='Classifiche', rule='Regole', table='EXP di livello e nuovi pesci',
 p1=[['1. Tocca "Inizia a pescare" per lanciare. Ogni pesce catturato consuma *1 Esca*.',
      '2. Tocca il mulinello quando l\'indicatore è nella *zona verde* per aumentare il progresso; se sbagli, diminuisce.',
      '3. Riempi la barra per catturare il pesce; se scende a zero, il pesce scappa.',
      '4. Con una canna avanzata puoi scegliere *{7}* per pescare più pesci alla volta; la canna migliore può *saltare l\'animazione* con le stesse ricompense.'],
     ['1. Ogni pesce catturato dà Monete di Pesce in base alla qualità: Comune *{0} Monete di Pesce*, Raro *{1} Monete di Pesce*, Epico *{2} Monete di Pesce*, Leggendario *{3} Monete di Pesce*.',
      '2. Potenziare la canna porta le Monete di Pesce ottenute a *x{4}*, *x{5}* e *x{6}*.',
      '3. Ogni Moneta di Pesce ottenuta aggiunge altrettanti *punti classifica*.',
      '4. Le Monete di Pesce si scambiano con oggetti; lo scambio *non riduce i punti classifica*.'],
     ['1. Classifica giornaliera: raggiungi *{8}* punti in un giorno per entrare. Si azzera ogni giorno alle *00:00 (ora del server)*.',
      '2. Classifica generale: raggiungi *{9}* punti totali in questo evento per entrare.',
      '3. Al termine della classifica, le ricompense vengono inviate in base alla posizione.']],
 p2=['1. Ogni pesce catturato dà *1 EXP di pesca*. Sali di livello quando l\'EXP totale raggiunge la soglia.',
     '2. Ogni livello sblocca *nuovi pesci*, così puoi pescarne sempre più tipi.',
     '3. Più alto è il livello, *maggiori sono le ricompense* degli obiettivi bonus.'],
 p3=['1. Ogni turno sceglie *3 pesci obiettivo* a caso. La prima cattura di ciascuno dà Monete di Pesce extra (*ricompensa colpo*). Catturali tutti e 3 per una *ricompensa collezione*, poi inizia automaticamente un nuovo turno.',
     '2. Queste ricompense si aggiungono alle normali Monete di Pesce e *non ricevono il bonus canna*.',
     '3. Ogni turno è a caso un *Turno base*, *Turno avanzato* o *Turno élite*: più è alto, più rari sono i pesci obiettivo e maggiori le ricompense.',
     '4. Le ricompense aumentano con il livello di pesca.'],
 row='{0}: Colpo *+{1} Monete di Pesce* | Collezione *+{2} Monete di Pesce*', lrow='{0}: EXP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- pl ----------
L['pl'] = dict(
 how='Jak łowić', coin='Monety Ryby i punkty', rank='Rankingi', rule='Zasady', table='PD poziomów i nowe ryby',
 p1=[['1. Dotknij „Zacznij łowić", aby zarzucić. Każda złowiona ryba zużywa *1 Przynętę*.',
      '2. Dotknij kołowrotka, gdy wskazówka jest w *zielonej strefie*, aby zwiększyć postęp; pudło go zmniejsza.',
      '3. Wypełnij pasek, aby złowić rybę; jeśli spadnie do zera, ryba ucieknie.',
      '4. Z lepszą wędką możesz wybrać *{7}*, aby złowić kilka ryb naraz; najlepsza wędka może *pominąć animację*, nagrody bez zmian.'],
     ['1. Każda złowiona ryba daje Monety Ryby zależnie od jakości: Zwykły *{0} Monet Ryby*, Rzadki *{1} Monet Ryby*, Epicka *{2} Monet Ryby*, Legendarny *{3} Monet Ryby*.',
      '2. Ulepszona wędka zwiększa Monety Ryby z łowienia do *x{4}*, *x{5}* i *x{6}*.',
      '3. Ile Monet Ryby zdobędziesz, tyle samo dostaniesz *punktów rankingu*.',
      '4. Monety Ryby można wymienić na przedmioty; wymiana *nie odejmuje punktów rankingu*.'],
     ['1. Ranking dzienny: zdobądź *{8}* pkt w ciągu dnia, aby trafić do rankingu. Reset codziennie o *00:00 (czas serwera)*.',
      '2. Ranking ogólny: zdobądź łącznie *{9}* pkt w tym wydarzeniu, aby trafić do rankingu.',
      '3. Po zakończeniu rankingu nagrody są wysyłane według miejsca.']],
 p2=['1. Każda złowiona ryba daje *1 PD wędkarstwa*. Awansujesz, gdy łączne PD osiągną próg.',
     '2. Każdy poziom odblokowuje *nowe ryby* — możesz łowić coraz więcej gatunków.',
     '3. Im wyższy poziom, tym *większe nagrody za cele dodatkowe*.'],
 p3=['1. W każdej rundzie losowane są *3 ryby docelowe*. Pierwsze złowienie każdej daje dodatkowe Monety Ryby (*nagroda za trafienie*). Złów wszystkie 3, aby dostać *nagrodę za komplet*, a nowa runda zacznie się automatycznie.',
     '2. Te nagrody liczą się oprócz zwykłych Monet Ryby i *nie dostają bonusu wędki*.',
     '3. Każda runda to losowo *Runda podstawowa*, *Runda zaawansowana* lub *Runda elitarna*: im wyższa runda, tym rzadsze ryby docelowe i większe nagrody.',
     '4. Nagrody rosną wraz z poziomem wędkarstwa.'],
 row='{0}: trafienie *+{1} Monet Ryby* | komplet *+{2} Monet Ryby*', lrow='{0}: PD *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- po ----------
L['po'] = dict(
 how='Como pescar', coin='Moedas de Peixe e pontos', rank='Rankings', rule='Regras', table='EXP de nível e novos peixes',
 p1=[['1. Toque em "Começar a pescar" para lançar. Cada peixe pescado gasta *1 Isca*.',
      '2. Toque no molinete quando o ponteiro estiver na *zona verde* para aumentar o progresso; errar diminui.',
      '3. Encha a barra para pegar o peixe; se ela zerar, o peixe escapa.',
      '4. Com uma vara avançada você pode escolher *{7}* para pescar vários peixes de uma vez; a melhor vara pode *pular a animação*, com as mesmas recompensas.'],
     ['1. Cada peixe pescado dá Moedas de Peixe conforme a qualidade: Comum *{0} Moedas de Peixe*, Raro *{1} Moedas de Peixe*, Épico *{2} Moedas de Peixe*, Lendário *{3} Moedas de Peixe*.',
      '2. Melhorar a vara aumenta as Moedas de Peixe da pesca para *x{4}*, *x{5}* e *x{6}*.',
      '3. Cada Moeda de Peixe obtida soma a mesma quantidade de *pontos de ranking*.',
      '4. As Moedas de Peixe podem ser trocadas por itens; trocar *não reduz os pontos de ranking*.'],
     ['1. Ranking diário: alcance *{8}* pontos no dia para entrar. Reinicia todo dia às *00:00 (horário do servidor)*.',
      '2. Ranking geral: alcance *{9}* pontos acumulados neste evento para entrar.',
      '3. Ao fim do ranking, as recompensas são enviadas conforme a posição.']],
 p2=['1. Cada peixe pescado dá *1 EXP de pesca*. Você sobe de nível quando o EXP total atinge o requisito.',
     '2. Cada nível desbloqueia *novos peixes*, então há cada vez mais tipos para pescar.',
     '3. Quanto maior o nível, *maiores as recompensas* dos alvos extras.'],
 p3=['1. Cada rodada sorteia *3 peixes-alvo*. A primeira captura de cada um dá Moedas de Peixe extras (*recompensa de acerto*). Pegue os 3 para uma *recompensa de coleção*, e uma nova rodada começa automaticamente.',
     '2. Essas recompensas são somadas às Moedas de Peixe normais e *não recebem bônus da vara*.',
     '3. Cada rodada é sorteada como *Rodada básica*, *Rodada avançada* ou *Rodada de elite*: quanto mais alta, mais raros os peixes-alvo e maiores as recompensas.',
     '4. As recompensas aumentam com o nível de pesca.'],
 row='{0}: Acerto *+{1} Moedas de Peixe* | Coleção *+{2} Moedas de Peixe*', lrow='{0}: EXP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- tr ----------
L['tr'] = dict(
 how='Nasıl Balık Tutulur', coin='Balık Parası ve Puanlar', rank='Sıralamalar', rule='Kurallar', table='Seviye TP ve Yeni Balıklar',
 p1=[['1. Oltayı atmak için "Balık Tutmaya Başla"ya dokun. Tutulan her balık *1 Yem* harcar.',
      '2. İbre *yeşil alandayken* makaraya dokunarak ilerlemeyi artır; ıskalarsan ilerleme düşer.',
      '3. Çubuk dolunca balık tutulur; sıfıra düşerse balık kaçar.',
      '4. Gelişmiş oltayla *{7}* seçerek aynı anda birden fazla balık tutabilirsin; en iyi olta *animasyonu atlayabilir*, ödüller aynı kalır.'],
     ['1. Tutulan her balık kalitesine göre Balık Parası verir: Sıradan *{0} Balık Parası*, Nadir *{1} Balık Parası*, Epik *{2} Balık Parası*, Efsanevi *{3} Balık Parası*.',
      '2. Oltayı yükseltmek, balık tutmaktan gelen Balık Parasını *x{4}*, *x{5}* ve *x{6}* yapar.',
      '3. Kazandığın her Balık Parası kadar *sıralama puanı* eklenir.',
      '4. Balık Parası eşyalarla takas edilebilir; takas *sıralama puanını düşürmez*.'],
     ['1. Günlük Sıralama: sıralamaya girmek için bir günde *{8}* puana ulaş. Her gün *00:00\'da (sunucu saati)* sıfırlanır.',
      '2. Genel Sıralama: sıralamaya girmek için bu etkinlikte toplam *{9}* puana ulaş.',
      '3. Sıralama bitince ödüller dereceye göre gönderilir.']],
 p2=['1. Tutulan her balık *1 Balıkçılık TP* verir. Toplam TP gereksinime ulaşınca seviye atlarsın.',
     '2. Her seviye *yeni balıkların* kilidini açar; tutabileceğin balık türü artar.',
     '3. Seviye ne kadar yüksekse Ek Hedef *ödülleri o kadar büyük* olur.'],
 p3=['1. Her turda rastgele *3 hedef balık* seçilir. Her birinin ilk avı ek Balık Parası verir (*isabet ödülü*). Üçünü de tutunca *tamamlama ödülü* alırsın ve yeni tur otomatik başlar.',
     '2. Bu ödüller normal Balık Parasına ek olarak hesaplanır ve *olta bonusu almaz*.',
     '3. Her tur rastgele *Temel Tur*, *Gelişmiş Tur* veya *Üst Kademe Tur* olur: tur ne kadar yüksekse hedef balıklar o kadar nadir, ödüller o kadar büyük olur.',
     '4. Ödüller balıkçılık seviyesiyle artar.'],
 row='{0}: İsabet *+{1} Balık Parası* | Tamamlama *+{2} Balık Parası*', lrow='{0}: TP *{1}* | {2}', fc='{0} x{1}', sep=', ')
# ---------- th ----------
L['th'] = dict(
 how='วิธีตกปลา', coin='เหรียญปลาและคะแนน', rank='อันดับ', rule='กฎ', table='EXP เลเวลและปลาใหม่',
 p1=[['1. แตะ "เริ่มตกปลา" เพื่อเหวี่ยงเบ็ด ตกปลาได้ 1 ตัวใช้ *เหยื่อ 1 ชิ้น*',
      '2. แตะรอกเมื่อเข็มอยู่ใน *โซนสีเขียว* เพื่อเพิ่มความคืบหน้า ถ้าพลาดความคืบหน้าจะลดลง',
      '3. เติมแถบให้เต็มเพื่อจับปลา ถ้าแถบลดถึงศูนย์ ปลาจะหลุด',
      '4. เมื่อติดตั้งคันเบ็ดขั้นสูง เลือก *{7}* เพื่อตกปลาหลายตัวในครั้งเดียวได้ คันเบ็ดขั้นสูงสุด *ข้ามแอนิเมชันได้* โดยรางวัลเท่าเดิม'],
     ['1. ตกปลาได้แต่ละตัวจะได้เหรียญปลาตามคุณภาพ: ธรรมดา *{0} เหรียญปลา* หายาก *{1} เหรียญปลา* อีพิค *{2} เหรียญปลา* ตำนาน *{3} เหรียญปลา*',
      '2. อัปเกรดคันเบ็ดเพื่อเพิ่มเหรียญปลาจากการตกปลาเป็น *x{4}* *x{5}* และ *x{6}*',
      '3. ได้เหรียญปลาเท่าไร จะได้ *คะแนนอันดับ* เท่านั้น',
      '4. เหรียญปลาแลกไอเทมได้ และการแลก *ไม่หักคะแนนอันดับ*'],
     ['1. อันดับรายวัน: ทำคะแนนในวันนั้นถึง *{8}* เพื่อติดอันดับ รีเซ็ตทุกวันเวลา *00:00 (เวลาเซิร์ฟเวอร์)*',
      '2. อันดับรวม: ทำคะแนนสะสมในกิจกรรมนี้ถึง *{9}* เพื่อติดอันดับ',
      '3. เมื่ออันดับสิ้นสุด จะส่งรางวัลตามลำดับ']],
 p2=['1. ตกปลาได้แต่ละตัวได้ *EXP ตกปลา 1* เลเวลอัปเมื่อ EXP สะสมถึงเกณฑ์',
     '2. ทุกเลเวลจะปลดล็อก *ปลาชนิดใหม่* ทำให้ตกปลาได้หลากหลายขึ้น',
     '3. เลเวลยิ่งสูง *รางวัลเป้าหมายพิเศษยิ่งมาก*'],
 p3=['1. แต่ละรอบจะสุ่ม *ปลาเป้าหมาย 3 ชนิด* จับแต่ละชนิดได้ครั้งแรกจะได้เหรียญปลาเพิ่ม (*รางวัลเข้าเป้า*) จับครบทั้ง 3 ชนิดจะได้ *รางวัลสะสมครบ* และเริ่มรอบใหม่อัตโนมัติ',
     '2. รางวัลเหล่านี้คิดแยกจากเหรียญปลาปกติ และ *ไม่ได้รับโบนัสคันเบ็ด*',
     '3. แต่ละรอบจะสุ่มเป็น *รอบพื้นฐาน* *รอบขั้นสูง* หรือ *รอบสูงสุด* รอบยิ่งสูง ปลาเป้าหมายยิ่งหายากและรางวัลยิ่งมาก',
     '4. รางวัลเพิ่มขึ้นตามเลเวลตกปลา'],
 row='{0}: เข้าเป้า *+{1} เหรียญปลา* | ครบ *+{2} เหรียญปลา*', lrow='{0}: EXP *{1}* | {2}', fc='{0} x{1}', sep=' ')

out = {}
for lang, d in L.items():
    def put(k, v): out.setdefault(k, {})[lang] = v
    put('TXT_FishingRules_Page1', page(lang, [(d['how'], d['p1'][0]), (d['coin'], d['p1'][1]), (d['rank'], d['p1'][2])]))
    put('TXT_FishingRules_Page2', page(lang, [(d['rule'], d['p2'])]))
    put('TXT_FishingRules_Page3', page(lang, [(d['rule'], d['p3'])]))
    put('TXT_FishingRules_Section', sec(lang, '{0}'))
    put('TXT_FishingRules_Row', mk(d['row']))
    put('TXT_FishingRules_LevelTable', d['table'])
    put('TXT_FishingRules_LevelRow', mk(d['lrow']))
    put('TXT_FishingRules_FishCount', d['fc'])
    put('TXT_FishingRules_Sep', d['sep'])
# sanity: placeholders match cn
import importlib.util
for k, m in out.items():
    for lang, v in m.items():
        assert '*' not in v, (k, lang)
        assert v.count('<color') == v.count('</color>'), (k, lang)
json.dump(out, io.open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('langs', len(L), 'keys', len(out))
