# -*- coding: utf-8 -*-
"""公会远航赛 活动说明（RuleTips 15101，ActvOnline 109401 的 ActvRule）：写 RuleTips 行 + 16 语文案 + 挂到 109401。
用法：python gen_rule_tips_15101.py <x3仓根目录>   幂等（先删本 ID 再写）。规则依据：ActvGuildRegatta / League 配置 + 08 策划案。
标题复用现役「活动说明」行（并 key），正文新建一行。
"""
import io
import sys

W = sys.argv[1].rstrip('/\\') + '/'
RID = '15101'
LANGS = ['cn', 'en', 'sp', 'fr', 'id', 'de', 'kr', 'zh', 'ru', 'ua', 'jp', 'it', 'pl', 'po', 'tr', 'th']
N = r'\n'

TXT = {
    'cn': [
        "1.主城10级以上、成员不少于15人的联盟在预告期自动报名；比赛开始后按段位与其他服务器的联盟分组，每组最多12个联盟。",
        "2.完成个人任务和公会任务获得公会积分与个人功勋：公会积分决定联盟在组内的排名，个人功勋用于领取通行证和称号奖励。",
        "3.公会积分达到奖励档要求、且个人功勋达到该档下限，即可领取该档公会奖励。",
        "4.活动结束时按组内排名结算段位：排名靠前且积分达标的联盟升段，排名靠后且积分过低的联盟降段，积分为0的联盟必定降段；白银及以上段位的组内联盟不足6个时，本期不升降段。",
        "5.段位由低到高为青铜、白银、黄金、史诗、传说，下一期按新段位分组。",
        "6.活动结束后按个人榜和公会榜的名次发放邮件奖励。",
        "7.购买远航通行证或船长通行证可解锁更多通行证奖励；购买船长通行证的成员还会助力联盟船只升级。"],
    'zh': [
        "1.主城10級以上、成員不少於15人的聯盟在預告期自動報名；比賽開始後按段位與其他伺服器的聯盟分組，每組最多12個聯盟。",
        "2.完成個人任務和公會任務獲得公會積分與個人功勳：公會積分決定聯盟在組內的排名，個人功勳用於領取通行證和稱號獎勵。",
        "3.公會積分達到獎勵檔要求、且個人功勳達到該檔下限，即可領取該檔公會獎勵。",
        "4.活動結束時按組內排名結算段位：排名靠前且積分達標的聯盟升段，排名靠後且積分過低的聯盟降段，積分為0的聯盟必定降段；白銀及以上段位的組內聯盟不足6個時，本期不升降段。",
        "5.段位由低到高為青銅、白銀、黃金、史詩、傳說，下一期按新段位分組。",
        "6.活動結束後按個人榜和公會榜的名次發放郵件獎勵。",
        "7.購買遠航通行證或船長通行證可解鎖更多通行證獎勵；購買船長通行證的成員還會助力聯盟船隻升級。"],
    'en': [
        "1. Guilds with HQ Lv.10+ and at least 15 members sign up automatically during the preview. When the race starts, guilds are grouped with guilds from other servers by league, up to 12 guilds per group.",
        "2. Complete personal and guild tasks to earn Guild Points and Merit. Guild Points decide your guild's rank in the group; Merit unlocks Pass and title rewards.",
        "3. A guild reward tier can be claimed once Guild Points reach the tier and your Merit meets its minimum.",
        "4. Leagues are settled by group rank when the event ends: top guilds that meet the score requirement are promoted, bottom guilds with too few points are relegated, and guilds with 0 points are always relegated. In Silver or higher, groups with fewer than 6 guilds are not promoted or relegated this round.",
        "5. Leagues from low to high: Bronze, Silver, Gold, Epic, Legend. The next round groups guilds by their new league.",
        "6. Rewards are mailed after the event based on Personal and Guild rankings.",
        "7. Buy the Voyage Pass or Captain Pass to unlock more Pass rewards. Captain Pass owners also help upgrade the guild ship."],
    'sp': [
        "1. Los gremios con Cuartel Nv.10+ y al menos 15 miembros se inscriben automáticamente en la fase previa. Al empezar la regata, se agrupan con gremios de otros servidores según su liga, hasta 12 gremios por grupo.",
        "2. Completa tareas personales y de gremio para ganar Puntos de Gremio y Mérito. Los Puntos de Gremio deciden el puesto del gremio en el grupo; el Mérito desbloquea recompensas del Pase y títulos.",
        "3. Un nivel de recompensa de gremio se puede reclamar cuando los Puntos de Gremio alcanzan el nivel y tu Mérito llega al mínimo.",
        "4. Al terminar, las ligas se liquidan por puesto en el grupo: los primeros que cumplen la puntuación ascienden, los últimos con pocos puntos descienden y los gremios con 0 puntos siempre descienden. Desde Plata, los grupos con menos de 6 gremios no ascienden ni descienden en esta ronda.",
        "5. Ligas de menor a mayor: Bronce, Plata, Oro, Épica, Leyenda. La siguiente ronda agrupa según la nueva liga.",
        "6. Las recompensas se envían por correo tras el evento según la clasificación personal y de gremio.",
        "7. Compra el Pase de Travesía o el Pase de Capitán para desbloquear más recompensas. Los dueños del Pase de Capitán también ayudan a mejorar el barco del gremio."],
    'fr': [
        "1. Les guildes avec QG Nv.10+ et au moins 15 membres s'inscrivent automatiquement pendant l'avant-première. Au départ de la course, elles sont regroupées avec des guildes d'autres serveurs selon leur ligue, 12 guildes max par groupe.",
        "2. Accomplis des tâches personnelles et de guilde pour gagner des Points de guilde et du Mérite. Les Points de guilde déterminent le rang de la guilde dans le groupe ; le Mérite débloque les récompenses du Pass et les titres.",
        "3. Un palier de récompense de guilde se réclame quand les Points de guilde atteignent le palier et que ton Mérite atteint son minimum.",
        "4. À la fin, les ligues sont réglées selon le rang : les premières guildes atteignant le score montent, les dernières avec trop peu de points descendent, et les guildes à 0 point descendent toujours. À partir d'Argent, les groupes de moins de 6 guildes ne montent ni ne descendent cette manche.",
        "5. Ligues de la plus basse à la plus haute : Bronze, Argent, Or, Épique, Légende. La manche suivante regroupe selon la nouvelle ligue.",
        "6. Les récompenses sont envoyées par courrier après l'événement selon les classements personnel et de guilde.",
        "7. Achète le Pass Voyage ou le Pass Capitaine pour débloquer plus de récompenses. Les détenteurs du Pass Capitaine aident aussi à améliorer le navire de guilde."],
    'id': [
        "1. Guild dengan Markas Lv.10+ dan minimal 15 anggota otomatis terdaftar saat pratinjau. Saat lomba dimulai, guild dikelompokkan dengan guild dari server lain sesuai liga, maksimal 12 guild per grup.",
        "2. Selesaikan tugas pribadi dan guild untuk mendapat Poin Guild dan Jasa. Poin Guild menentukan peringkat guild di grup; Jasa membuka hadiah Pass dan gelar.",
        "3. Tingkat hadiah guild dapat diklaim saat Poin Guild mencapai tingkat tersebut dan Jasa kamu memenuhi batas minimum.",
        "4. Saat event berakhir, liga dihitung berdasarkan peringkat grup: guild teratas yang memenuhi skor naik, guild terbawah dengan poin terlalu sedikit turun, dan guild dengan 0 poin selalu turun. Mulai Perak, grup dengan kurang dari 6 guild tidak naik atau turun di putaran ini.",
        "5. Liga dari rendah ke tinggi: Perunggu, Perak, Emas, Epik, Legenda. Putaran berikutnya dikelompokkan berdasarkan liga baru.",
        "6. Hadiah dikirim lewat surat setelah event berdasarkan peringkat pribadi dan guild.",
        "7. Beli Pass Pelayaran atau Pass Kapten untuk membuka lebih banyak hadiah. Pemilik Pass Kapten juga membantu meningkatkan kapal guild."],
    'de': [
        "1. Gilden mit HQ Stufe 10+ und mindestens 15 Mitgliedern melden sich in der Vorschau automatisch an. Zum Rennstart werden sie nach Liga mit Gilden anderer Server gruppiert, bis zu 12 Gilden pro Gruppe.",
        "2. Erledige persönliche und Gildenaufgaben für Gildenpunkte und Verdienst. Gildenpunkte bestimmen den Rang der Gilde in der Gruppe; Verdienst schaltet Pass- und Titelbelohnungen frei.",
        "3. Eine Gildenbelohnungsstufe kann abgeholt werden, sobald die Gildenpunkte die Stufe erreichen und dein Verdienst das Minimum erfüllt.",
        "4. Am Ende wird die Liga nach Gruppenrang abgerechnet: Spitzengilden mit genug Punkten steigen auf, Schlusslichter mit zu wenig Punkten steigen ab, Gilden mit 0 Punkten steigen immer ab. Ab Silber gibt es in Gruppen mit weniger als 6 Gilden in dieser Runde keinen Auf- oder Abstieg.",
        "5. Ligen von niedrig nach hoch: Bronze, Silber, Gold, Episch, Legende. Die nächste Runde gruppiert nach der neuen Liga.",
        "6. Belohnungen werden nach dem Event per Post gemäß persönlicher und Gildenrangliste verschickt.",
        "7. Kaufe den Reise-Pass oder Kapitäns-Pass für mehr Belohnungen. Besitzer des Kapitäns-Passes helfen außerdem beim Ausbau des Gildenschiffs."],
    'kr': [
        "1. 본부 Lv.10 이상, 멤버 15명 이상인 길드는 예고 기간에 자동 신청됩니다. 경기가 시작되면 리그별로 다른 서버의 길드와 그룹이 편성되며, 그룹당 최대 12개 길드입니다.",
        "2. 개인 임무와 길드 임무를 완료하면 길드 포인트와 공훈을 획득합니다. 길드 포인트는 그룹 내 길드 순위를 결정하고, 공훈으로 패스와 칭호 보상을 받을 수 있습니다.",
        "3. 길드 포인트가 보상 단계 조건에 도달하고 개인 공훈이 해당 단계의 최소치를 충족하면 길드 보상을 수령할 수 있습니다.",
        "4. 이벤트 종료 시 그룹 순위로 리그가 정산됩니다. 상위권이면서 점수를 충족한 길드는 승급, 하위권이면서 점수가 낮은 길드는 강등되며, 0점인 길드는 반드시 강등됩니다. 실버 이상에서 그룹 내 길드가 6개 미만이면 이번 회차에는 승강급이 없습니다.",
        "5. 리그는 낮은 순서부터 브론즈, 실버, 골드, 에픽, 레전드이며, 다음 회차는 새 리그로 그룹이 편성됩니다.",
        "6. 이벤트 종료 후 개인 순위와 길드 순위에 따라 우편으로 보상이 발송됩니다.",
        "7. 원항 패스 또는 선장 패스를 구매하면 더 많은 패스 보상이 해제됩니다. 선장 패스 구매자는 길드 선박 업그레이드에도 기여합니다."],
    'ru': [
        "1. Гильдии со штабом ур. 10+ и не менее 15 участниками регистрируются автоматически в период анонса. С началом гонки они объединяются в группы с гильдиями других серверов по лиге, до 12 гильдий в группе.",
        "2. Выполняйте личные и гильдейские задания, чтобы получать очки гильдии и заслуги. Очки гильдии определяют место гильдии в группе; заслуги открывают награды пропуска и титулы.",
        "3. Ступень гильдейской награды можно забрать, когда очки гильдии достигли ступени, а ваши заслуги — её минимума.",
        "4. По окончании лиги подводятся по месту в группе: лидеры, набравшие нужные очки, повышаются, отстающие с малым числом очков понижаются, гильдии с 0 очков понижаются всегда. Начиная с серебра, в группах меньше 6 гильдий в этом раунде нет повышения и понижения.",
        "5. Лиги от низшей к высшей: бронза, серебро, золото, эпик, легенда. Следующий раунд группирует по новой лиге.",
        "6. После события награды приходят по почте по личному и гильдейскому рейтингу.",
        "7. Купите Пропуск плавания или Пропуск капитана, чтобы открыть больше наград. Владельцы Пропуска капитана также помогают улучшать корабль гильдии."],
    'ua': [
        "1. Гільдії зі штабом рів. 10+ і щонайменше 15 учасниками реєструються автоматично в період анонсу. З початком перегонів їх об'єднують у групи з гільдіями інших серверів за лігою, до 12 гільдій у групі.",
        "2. Виконуйте особисті та гільдійні завдання, щоб отримувати очки гільдії та заслуги. Очки гільдії визначають місце гільдії в групі; заслуги відкривають нагороди перепустки та титули.",
        "3. Щабель гільдійної нагороди можна забрати, коли очки гільдії досягли щабля, а ваші заслуги — його мінімуму.",
        "4. Після завершення ліги визначаються за місцем у групі: лідери, що набрали потрібні очки, підвищуються, відстаючі з малою кількістю очок понижуються, гільдії з 0 очок понижуються завжди. Починаючи зі срібла, у групах менше 6 гільдій у цьому раунді немає підвищення та пониження.",
        "5. Ліги від нижчої до вищої: бронза, срібло, золото, епік, легенда. Наступний раунд групує за новою лігою.",
        "6. Після події нагороди надходять поштою за особистим і гільдійним рейтингом.",
        "7. Придбайте Перепустку плавання або Перепустку капітана, щоб відкрити більше нагород. Власники Перепустки капітана також допомагають покращувати корабель гільдії."],
    'jp': [
        "1. 本部Lv.10以上・メンバー15人以上のギルドは予告期間に自動でエントリーされます。レース開始後、リーグごとに他サーバーのギルドとグループ分けされ、1グループ最大12ギルドです。",
        "2. 個人任務とギルド任務を達成するとギルドポイントと功勲を獲得します。ギルドポイントはグループ内のギルド順位を決め、功勲でパスと称号の報酬を受け取れます。",
        "3. ギルドポイントが報酬段階に達し、かつ個人の功勲がその段階の下限を満たすと、ギルド報酬を受け取れます。",
        "4. イベント終了時、グループ内順位でリーグを精算します。上位でポイント条件を満たしたギルドは昇格、下位でポイントが低すぎるギルドは降格、ポイント0のギルドは必ず降格します。シルバー以上でグループ内のギルドが6未満の場合、今回は昇降格しません。",
        "5. リーグは低い順にブロンズ、シルバー、ゴールド、エピック、レジェンドで、次回は新しいリーグでグループ分けされます。",
        "6. イベント終了後、個人ランキングとギルドランキングの順位に応じてメールで報酬が届きます。",
        "7. 遠航パスまたは船長パスを購入すると、さらに多くのパス報酬が解放されます。船長パスの購入者はギルド船のアップグレードにも貢献します。"],
    'it': [
        "1. Le gilde con QG Lv.10+ e almeno 15 membri si iscrivono automaticamente durante l'anteprima. All'avvio della regata vengono raggruppate con gilde di altri server in base alla lega, fino a 12 gilde per gruppo.",
        "2. Completa missioni personali e di gilda per ottenere Punti Gilda e Merito. I Punti Gilda decidono la posizione della gilda nel gruppo; il Merito sblocca le ricompense del Pass e i titoli.",
        "3. Un livello di ricompensa di gilda si può riscattare quando i Punti Gilda raggiungono il livello e il tuo Merito arriva al minimo.",
        "4. Alla fine, le leghe si assegnano in base alla posizione nel gruppo: le prime gilde che raggiungono il punteggio salgono, le ultime con pochi punti scendono e le gilde con 0 punti scendono sempre. Da Argento in su, i gruppi con meno di 6 gilde non salgono né scendono in questo turno.",
        "5. Leghe dalla più bassa alla più alta: Bronzo, Argento, Oro, Epica, Leggenda. Il turno successivo raggruppa in base alla nuova lega.",
        "6. Le ricompense arrivano per posta dopo l'evento in base alle classifiche personali e di gilda.",
        "7. Acquista il Pass Traversata o il Pass Capitano per sbloccare più ricompense. I possessori del Pass Capitano aiutano anche a potenziare la nave della gilda."],
    'pl': [
        "1. Gildie z kwaterą poz. 10+ i co najmniej 15 członkami zapisują się automatycznie w okresie zapowiedzi. Po starcie regat są grupowane z gildiami z innych serwerów według ligi, maks. 12 gildii w grupie.",
        "2. Wykonuj zadania osobiste i gildyjne, aby zdobywać Punkty Gildii i Zasługi. Punkty Gildii decydują o miejscu gildii w grupie; Zasługi odblokowują nagrody przepustki i tytuły.",
        "3. Próg nagrody gildyjnej można odebrać, gdy Punkty Gildii osiągną próg, a twoje Zasługi jego minimum.",
        "4. Po zakończeniu ligi są rozliczane według miejsca w grupie: czołowe gildie z wymaganym wynikiem awansują, ostatnie ze zbyt małą liczbą punktów spadają, a gildie z 0 punktów zawsze spadają. Od Srebra w grupach z mniej niż 6 gildiami w tej rundzie nie ma awansów ani spadków.",
        "5. Ligi od najniższej: Brąz, Srebro, Złoto, Epicka, Legenda. Kolejna runda grupuje według nowej ligi.",
        "6. Nagrody przychodzą pocztą po wydarzeniu według rankingu osobistego i gildii.",
        "7. Kup Przepustkę Rejsu lub Przepustkę Kapitana, aby odblokować więcej nagród. Posiadacze Przepustki Kapitana pomagają też ulepszać statek gildii."],
    'po': [
        "1. Guildas com QG Nv.10+ e pelo menos 15 membros se inscrevem automaticamente na pré-estreia. Quando a regata começa, são agrupadas com guildas de outros servidores conforme a liga, até 12 guildas por grupo.",
        "2. Conclua tarefas pessoais e da guilda para ganhar Pontos da Guilda e Mérito. Os Pontos da Guilda definem a posição da guilda no grupo; o Mérito libera recompensas do Passe e títulos.",
        "3. Um nível de recompensa da guilda pode ser resgatado quando os Pontos da Guilda alcançam o nível e seu Mérito atinge o mínimo.",
        "4. No fim, as ligas são definidas pela posição no grupo: as primeiras guildas que atingem a pontuação sobem, as últimas com poucos pontos descem e guildas com 0 pontos sempre descem. A partir da Prata, grupos com menos de 6 guildas não sobem nem descem nesta rodada.",
        "5. Ligas da mais baixa à mais alta: Bronze, Prata, Ouro, Épica, Lenda. A próxima rodada agrupa pela nova liga.",
        "6. As recompensas chegam por correio após o evento conforme as classificações pessoal e da guilda.",
        "7. Compre o Passe de Viagem ou o Passe de Capitão para liberar mais recompensas. Donos do Passe de Capitão também ajudam a melhorar o navio da guilda."],
    'tr': [
        "1. Karargâhı Sv.10+ ve en az 15 üyesi olan loncalar ön izleme sırasında otomatik kaydolur. Yarış başladığında ligine göre diğer sunuculardaki loncalarla gruplanır, grup başına en fazla 12 lonca.",
        "2. Lonca Puanı ve Liyakat kazanmak için kişisel ve lonca görevlerini tamamla. Lonca Puanı loncanın gruptaki sırasını belirler; Liyakat, Bilet ve unvan ödüllerini açar.",
        "3. Lonca Puanı ödül kademesine ulaştığında ve Liyakatin kademenin alt sınırını karşıladığında lonca ödülü alınabilir.",
        "4. Etkinlik bitince ligler grup sırasına göre belirlenir: puan şartını karşılayan üst loncalar yükselir, puanı çok düşük alt loncalar düşer ve 0 puanlı loncalar her zaman düşer. Gümüş ve üzerinde 6'dan az lonca olan gruplarda bu turda yükselme veya düşme olmaz.",
        "5. Ligler düşükten yükseğe: Bronz, Gümüş, Altın, Destansı, Efsane. Sonraki tur yeni lige göre gruplanır.",
        "6. Ödüller etkinlikten sonra kişisel ve lonca sıralamasına göre posta ile gönderilir.",
        "7. Daha fazla ödül için Sefer Bileti veya Kaptan Bileti satın al. Kaptan Bileti sahipleri lonca gemisinin geliştirilmesine de katkı sağlar."],
    'th': [
        "1. กิลด์ที่มีกองบัญชาการ Lv.10 ขึ้นไปและสมาชิกอย่างน้อย 15 คนจะลงทะเบียนอัตโนมัติในช่วงประกาศ เมื่อการแข่งขันเริ่ม กิลด์จะถูกจัดกลุ่มกับกิลด์จากเซิร์ฟเวอร์อื่นตามลีก กลุ่มละไม่เกิน 12 กิลด์",
        "2. ทำภารกิจส่วนตัวและภารกิจกิลด์เพื่อรับแต้มกิลด์และผลงาน แต้มกิลด์ใช้จัดอันดับกิลด์ในกลุ่ม ส่วนผลงานใช้รับรางวัลพาสและฉายา",
        "3. รับรางวัลกิลด์ขั้นนั้นได้เมื่อแต้มกิลด์ถึงเงื่อนไขของขั้นและผลงานส่วนตัวถึงขั้นต่ำของขั้นนั้น",
        "4. เมื่อกิจกรรมจบ จะสรุปลีกตามอันดับในกลุ่ม: กิลด์อันดับต้นที่แต้มถึงเกณฑ์จะเลื่อนขึ้น กิลด์อันดับท้ายที่แต้มต่ำเกินไปจะตกชั้น และกิลด์ที่มี 0 แต้มจะตกชั้นเสมอ ตั้งแต่ลีกเงินขึ้นไป หากกลุ่มมีไม่ถึง 6 กิลด์ รอบนี้จะไม่มีการเลื่อนหรือตกชั้น",
        "5. ลีกจากต่ำไปสูง: ทองแดง เงิน ทอง มหากาพย์ ตำนาน รอบถัดไปจะจัดกลุ่มตามลีกใหม่",
        "6. หลังกิจกรรมจบ จะส่งรางวัลทางจดหมายตามอันดับส่วนตัวและอันดับกิลด์",
        "7. ซื้อพาสเดินเรือหรือพาสกัปตันเพื่อปลดล็อกรางวัลพาสเพิ่ม ผู้ที่ซื้อพาสกัปตันยังช่วยอัปเกรดเรือของกิลด์ด้วย"],
}
assert set(TXT) == set(LANGS)
TXT = {k: N.join(v) for k, v in TXT.items()}


def rd(p):
    s = io.open(W + p, encoding='utf-8', newline='').read()
    return s, ('\r\n' if '\r\n' in s else '\n')


def wr(p, s):
    io.open(W + p, 'w', encoding='utf-8', newline='').write(s)


s, nl = rd('gdconfig/tsv/RuleTips__RuleTips.tsv')
L = [l for l in s.split(nl) if not l.startswith(RID + '\t')]
row = next(l for l in L if l.startswith('15035\t')).split('\t')
row[0], row[1], row[2], row[3] = RID, '', '活动说明', TXT['cn']
last = max(i for i, l in enumerate(L) if l.split('\t')[0].isdigit())
L.insert(last + 1, '\t'.join(row))
wr('gdconfig/tsv/RuleTips__RuleTips.tsv', nl.join(L))

s, nl = rd('gdconfig/tsv/ActvOnline__ActvOnline.tsv')
L = s.split(nl)
for i, l in enumerate(L):
    f = l.split('\t')
    if f[0] == '109401':
        f[13] = RID
        L[i] = '\t'.join(f)
wr('gdconfig/tsv/ActvOnline__ActvOnline.tsv', nl.join(L))

s, nl = rd('gdconfig/tsv/i18n/Text__Text.tsv')
L = s.split(nl)
kt, kc = 'TXT_RuleTips_Title_' + RID, 'TXT_RuleTips_Content_' + RID
for i, l in enumerate(L):
    f = l.split('\t', 1)
    if 'TXT_RuleTips_Title_15035' in f[0].split('|') and kt not in f[0].split('|'):
        L[i] = f[0] + '|' + kt + '\t' + f[1]
L = [l for l in L if not l.startswith(kc + '\t')]
tpl = next(l for l in L if l.startswith('TXT_RuleTips_Content_15035')).split('\t')
at = next(i for i, l in enumerate(L) if l.startswith('TXT_RuleTips_Content_15035'))
L.insert(at + 1, '\t'.join([kc, 'AI', ''] + [TXT[k] for k in LANGS] + tpl[19:]))
wr('gdconfig/tsv/i18n/Text__Text.tsv', nl.join(L))
print('ok')
