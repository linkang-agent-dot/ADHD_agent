# -*- coding: utf-8 -*-
"""万圣「星际穿越」主城套装投放落表（10-19 用户改判：关卡通行证 102280 不做）。
  - 套装底子：CitySuit 1001 / Skin 1019-1021·4001·5001·6001 / Item 81161-81178 从主工作区本地快照（10-11 恢复 zhangli 删掉的 25 行，从未推远端）原样搬；文案 key 节日分支上本来就在。
  - 猜酒杯关卡奖励（≈花费，券经济模拟 econ.py：35关≈$200 / 45关≈$400 / 60关≈$600~700）：L35 初级主城 81161 / L45 启航之翼 81167 / L60 巡航炮 81171（各加一行，原奖励保留）。
  - 累充 100662「星际挚礼」：克隆万圣节日总累充 1 期 100661（单档 $800=8000 充值积分），奖励 能量环流 81175；ContentID 652 / ActvTask 65005 / 奖励组 92810；规则沿用通用 16070；白名单同 100661。
  - 跨服充值榜 106030「星际争霸」：ActvType 6 跨服，计分=充值积分（任务 2352，事件 900，1 分/充值积分 = USD×10），RankCfg 2095 照弹弹乐至尊跨服榜 2032，RankCondition=8000（满 $800 才上榜）；
    名次奖励照 2032 结构去掉弹弹乐头衔：1/2/3/4-5/6-10/11-20 名 = 高级主城·至尊未来战舰 81164 + 3h 建造/招募/研究加速 30/25/20/15/11/7；21-50 / 51-100 = 加速 5/3。积分档沿用 10-11 的 726201-726205（奖励组 825006-825010）。
  - 两个活动都 TimeController=0（iGame 开窗，跟猜酒杯段同窗 10-26~10-30），活动组 149。
usage: python cfg_starship_suit.py <worktree 根>
"""
import io, subprocess, sys

WT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
SNAP = 'C:/x3-project'   # 本地快照所在（只读 git show HEAD）
TMP = 90000001           # 新 Reward 行临时 ID，跑完用 x3_reward_group_fix 挪号


def load(name):
    raw = io.open(WT + name, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(name, lines, nl):
    io.open(WT + name, 'wb').write(nl.join(lines).encode('utf-8'))


def snap_rows(name, keys, col=0):
    s = subprocess.run(['git', '-C', SNAP, 'show', 'HEAD:gdconfig/tsv/' + name], capture_output=True, check=True).stdout.decode('utf-8').replace('\r\n', '\n')
    got = {}
    for l in s.split('\n'):
        c = l.split('\t')
        if len(c) > col and c[col] in keys:
            got.setdefault(c[col], []).append(l)
    assert set(got) == set(keys), (name, set(keys) - set(got))
    return [r for k in keys for r in got[k]]


def header_same(name):
    s = subprocess.run(['git', '-C', SNAP, 'show', 'HEAD:gdconfig/tsv/' + name], capture_output=True, check=True).stdout.decode('utf-8').replace('\r\n', '\n').split('\n')
    lines, _ = load(name)
    hs = [l for l in s[:12] if l.startswith('ID\t')]
    hd = [l for l in lines[:12] if l.startswith('ID\t')]
    assert hs == hd, ('表头不同，别原样搬', name)


def keys_of(lines, col=0):
    return set(l.split('\t')[col] for l in lines if l.count('\t') >= col)


def append(name, rows, col=0):
    lines, nl = load(name)
    have = keys_of(lines, col)
    for r in rows:
        assert r.split('\t')[col] not in have or col != 0, ('撞号', name, r[:40])
    while lines and lines[-1] == '':
        lines.pop()
    lines += rows + ['']
    save(name, lines, nl)


def row_by(name, key, col=0):
    lines, _ = load(name)
    hit = [l for l in lines if l.split('\t')[col:col + 1] == [str(key)]]
    assert hit, (name, key)
    return hit


# ---- 1. 套装底子（原样搬）
for name, keys in [('Skin__CitySuit.tsv', ['1001']), ('Skin__Skin.tsv', ['1019', '1020', '1021', '4001', '5001', '6001']),
                   ('Item__Item.tsv', [str(i) for i in range(81161, 81179)])]:
    header_same(name)
    append(name, snap_rows(name, keys))

# ---- 2. Reward
tmp = [TMP]


def rw(group, item, n, note, order='', tpl=None):
    c = (tpl or row_by('Reward__Reward.tsv', 66058, 1)[0]).split('\t')
    c[0] = str(tmp[0]); tmp[0] += 1
    c[1], c[3], c[4], c[5], c[11], c[14] = str(group), str(item), '', str(n), note, str(order)
    return '\t'.join(c)


R = []
for lv, grp, item, nm in [(35, 92335, 81161, '初级主城·未来战舰（永久）'), (45, 92345, 81167, '启航之翼（永久）'), (60, 92360, 81171, '巡航炮（永久）')]:
    R.append(rw(grp, item, 1, '猜酒杯 Level %d 通关奖励：星际穿越主城套装 %s（10-19 用户：套装部件按约$%d放猜酒杯关卡）' % (lv, nm, {35: 200, 45: 400, 60: 600}[lv])))
R.append(rw(92810, 81175, 1, '26万圣-星际挚礼累充$800：星际穿越 能量环流（永久）', 1))
SPEED = [(11015, '3小时建造加速'), (11025, '3小时招募加速'), (11035, '3小时研究加速')]
SLOTS = [(1, 1, 30, True), (2, 2, 25, True), (3, 3, 20, True), (4, 5, 15, True), (6, 10, 11, True), (11, 20, 7, True), (21, 50, 5, False), (51, 100, 3, False)]
for i, (a, b, n, suit) in enumerate(SLOTS):
    g = 92811 + i
    note = '26万圣-星际争霸跨服充值榜 第%s名' % (a if a == b else '%d-%d' % (a, b))
    o = 1
    if suit:
        R.append(rw(g, 81164, 1, note + '（高级主城·至尊未来战舰）', o)); o += 1
    for it, _ in SPEED:
        R.append(rw(g, it, n, note, o)); o += 1
append('Reward__Reward.tsv', R)

# ---- 3. 累充 100662（克隆 100661）
ao = row_by('ActvOnline__ActvOnline.tsv', 100661)[0].split('\t')
ao[0], ao[1], ao[2], ao[3], ao[4] = '100662', '26万圣节-星际挚礼累充($800 星际穿越·能量环流;克隆100661;同猜酒杯段10-26~10-30)', '星际挚礼', '累计充值，赢取星际穿越·能量环流特效！', '652'
ao[22] = 'DK_img_Activity_navigation_bg_1'   # 原夜玫瑰场景图换掉
append('ActvOnline__ActvOnline.tsv', ['\t'.join(ao)])
t = row_by('ActvTask__ActvTask.tsv', 65004)[0].split('\t')
t[0], t[2], t[5], t[8] = '65005', '652', '652', '92810'
append('ActvTask__ActvTask.tsv', ['\t'.join(t)])

# ---- 4. 跨服充值榜 106030
a = snap_rows('ActvOnline__ActvOnline.tsv', ['106030'])[0].split('\t')
a[1], a[2], a[3] = '26万圣节-星际争霸跨服充值榜(充值积分计分;满$800上榜;前20=高级主城·至尊未来战舰;同猜酒杯段10-26~10-30)', '星际争霸', '累计充值登上跨服榜，前20名赢取至尊未来战舰！'
a[13] = '16073'      # ActvRule
a[18] = '1'          # CrossServerRank
a[20] = '2095'       # RankID
a[22] = 'DK_img_Activity_navigation_bg_1'
append('ActvOnline__ActvOnline.tsv', ['\t'.join(a)])
append('ActvScore__ActvScore.tsv', snap_rows('ActvScore__ActvScore.tsv', ['6030']))
st = row_by('ActvScore__ActvScoreTask.tsv', 1801)[0].split('\t')
st[0], st[1], st[2] = '2352', '每获得1充值积分', '1'
append('ActvScore__ActvScoreTask.tsv', ['\t'.join(st)])
append('ActvScore__ActvScoreGroup.tsv', snap_rows('ActvScore__ActvScoreGroup.tsv', ['726201', '726202', '726203', '726204', '726205']))
rc = row_by('Rank__RankCfg.tsv', 2032)[0].split('\t')
rc[0], rc[1], rc[2] = '2095', '活动-26万圣节-星际争霸-跨服充值榜', '充值积分榜'
rc[14] = '8000'      # RankCondition：满 $800（=8000 充值积分）才上榜
append('Rank__RankCfg.tsv', ['\t'.join(rc)])
tpl = row_by('Rank__RankRewardSlotCfg.tsv', 1006213)[0].split('\t')
S = []
for i, (a_, b_, _, _) in enumerate(SLOTS):
    c = list(tpl)
    c[0], c[1], c[2], c[3], c[4], c[5] = str(1009501 + i), '2095', str(a_), str(b_), str(92811 + i), '26万圣节-星际争霸-跨服充值榜排名奖励'
    S.append('\t'.join(c))
append('Rank__RankRewardSlotCfg.tsv', S)

# ---- 5. RuleTips 16073（榜单规则）
rt = row_by('RuleTips__RuleTips.tsv', 16070)[0].split('\t')
rt[0] = '16073'
append('RuleTips__RuleTips.tsv', ['\t'.join(rt)])
# ---- 6. i18n（16 语，列序同猜酒杯卡 cfg_card.py：cn en sp fr id de kr zh ru ua jp it pl po tr th）
TR = {
 ('TXT_ActvOnline_ActvName_100662',): ['星际挚礼', 'Interstellar Gift', 'Regalo Interestelar', 'Cadeau interstellaire', 'Hadiah Antarbintang', 'Interstellares Geschenk', '성간의 선물', '星際摯禮', 'Межзвёздный дар', 'Міжзоряний дар', '星間の贈り物', 'Dono interstellare', 'Międzygwiezdny dar', 'Presente Interestelar', 'Yıldızlararası Hediye', 'ของขวัญข้ามดวงดาว'],
 ('TXT_ActvOnline_ActvDesc_100662',): ['累计充值，赢取星际穿越·能量环流特效！', 'Recharge to win the Interstellar · Energy Flow effect!', '¡Recarga y gana el efecto Interestelar · Flujo de energía!', 'Rechargez pour gagner l’effet Interstellaire · Flux d’énergie !', 'Isi ulang untuk memenangkan efek Antarbintang · Aliran Energi!', 'Lade auf und gewinne den Effekt Interstellar · Energiestrom!', '누적 충전하고 성간 횡단·에너지 순환 효과를 획득하세요!', '累計儲值，贏取星際穿越·能量環流特效！', 'Пополняйте счёт и получите эффект «Межзвёздный · Поток энергии»!', 'Поповнюйте рахунок і отримайте ефект «Міжзоряний · Потік енергії»!', '累計チャージで「星間横断・エネルギー環流」エフェクトを手に入れよう！', 'Ricarica e vinci l’effetto Interstellare · Flusso di energia!', 'Doładuj i zdobądź efekt Międzygwiezdny · Przepływ energii!', 'Recarrega e ganha o efeito Interestelar · Fluxo de energia!', 'Yükleme yap, Yıldızlararası · Enerji Akışı efektini kazan!', 'เติมเงินสะสมเพื่อรับเอฟเฟกต์ข้ามดวงดาว · กระแสพลังงาน!'],
 ('TXT_ActvOnline_ActvName_106030',): ['星际争霸', 'Interstellar Showdown', 'Duelo Interestelar', 'Duel interstellaire', 'Duel Antarbintang', 'Interstellares Duell', '성간 쟁탈전', '星際爭霸', 'Межзвёздная битва', 'Міжзоряна битва', '星間争覇', 'Sfida interstellare', 'Międzygwiezdne starcie', 'Duelo Interestelar', 'Yıldızlararası Hesaplaşma', 'ศึกชิงจ้าวดวงดาว'],
 ('TXT_ActvOnline_ActvDesc_106030',): ['累计充值登上跨服榜，前20名赢取至尊未来战舰！', 'Recharge to climb the cross-server board—top 20 win the Supreme Future Warship!', '¡Recarga para subir en la clasificación entre servidores: el top 20 gana el Buque de guerra futuro supremo!', 'Rechargez pour grimper au classement inter-serveurs : le top 20 remporte le Cuirassé du futur suprême !', 'Isi ulang untuk naik di papan lintas server—20 teratas memenangkan Kapal Perang Masa Depan Agung!', 'Lade auf und steige in der serverübergreifenden Rangliste auf – die Top 20 gewinnen das Höchste Zukunftskriegsschiff!', '누적 충전으로 서버 연합 랭킹에 오르세요. 상위 20명은 지존 미래 전함을 획득합니다!', '累計儲值登上跨服榜，前20名贏取至尊未來戰艦！', 'Пополняйте счёт и поднимайтесь в межсерверном рейтинге — топ-20 получат Верховный линкор будущего!', 'Поповнюйте рахунок і піднімайтеся в міжсерверному рейтингу — топ-20 отримають Верховний лінкор майбутнього!', '累計チャージでサーバー横断ランキングへ！上位20名は至尊・未来戦艦を獲得！', 'Ricarica per scalare la classifica tra server: i primi 20 vincono la Nave da guerra futura suprema!', 'Doładuj, by wspiąć się w rankingu międzyserwerowym — top 20 zdobywa Najwyższy okręt przyszłości!', 'Recarrega para subir na classificação entre servidores: o top 20 ganha o Navio de guerra futuro supremo!', 'Yükleme yaparak sunucular arası sıralamada yüksel—ilk 20 Yüce Gelecek Savaş Gemisi’ni kazanır!', 'เติมเงินสะสมเพื่อไต่อันดับข้ามเซิร์ฟ 20 อันดับแรกรับเรือรบแห่งอนาคตสูงสุด!'],
 ('TXT_RankCfg_RankName_2095',): ['充值积分榜', 'Recharge Points', 'Puntos de recarga', 'Points de recharge', 'Poin Isi Ulang', 'Aufladepunkte', '충전 포인트', '儲值積分榜', 'Очки пополнения', 'Очки поповнення', 'チャージポイント', 'Punti ricarica', 'Punkty doładowania', 'Pontos de recarga', 'Yükleme Puanı', 'แต้มเติมเงิน'],
 ('TXT_ActvScoreTask_TaskDesc_2352',): ['每获得1充值积分', 'Per 1 Recharge Point earned', 'Por cada punto de recarga obtenido', 'Par point de recharge obtenu', 'Setiap 1 Poin Isi Ulang', 'Pro erhaltenem Aufladepunkt', '충전 포인트 1점 획득당', '每獲得1儲值積分', 'За каждое полученное очко пополнения', 'За кожне отримане очко поповнення', 'チャージポイント1獲得ごと', 'Per ogni punto ricarica ottenuto', 'Za każdy zdobyty punkt doładowania', 'Por cada ponto de recarga obtido', 'Kazanılan her 1 Yükleme Puanı için', 'ทุก 1 แต้มเติมเงินที่ได้รับ'],
 ('TXT_RuleTips_Title_16073',): ['活动说明', 'Event Info', 'Información del evento', 'Infos de l’événement', 'Info Event', 'Event-Info', '이벤트 설명', '活動說明', 'Об эвенте', 'Про подію', 'イベント説明', 'Info evento', 'Informacje o wydarzeniu', 'Informações do evento', 'Etkinlik Bilgisi', 'รายละเอียดกิจกรรม'],
 ('TXT_RuleTips_Content_16073',): [
  '1. 活动期间，每购买礼包获得1充值积分，计1分（$1 = 10分）。\n2. 累计达到8000分（$800）方可登上跨服排行榜。\n3. 活动结束后按跨服排名发放奖励，前20名可获得星际穿越·至尊未来战舰（永久）。\n4. 积分相同时，先达到者排名靠前。',
  '1. During the event, each Recharge Point earned from pack purchases counts as 1 point ($1 = 10 points).\n2. Reach 8,000 points ($800) to enter the cross-server leaderboard.\n3. Rewards are sent by cross-server rank when the event ends. The top 20 receive Interstellar · Supreme Future Warship (Permanent).\n4. With equal points, whoever reached the score first ranks higher.',
  '1. Durante el evento, cada punto de recarga obtenido al comprar packs cuenta como 1 punto ($1 = 10 puntos).\n2. Alcanza 8000 puntos ($800) para entrar en la clasificación entre servidores.\n3. Al terminar el evento se entregan las recompensas según la clasificación. El top 20 recibe Interestelar · Buque de guerra futuro supremo (permanente).\n4. Con la misma puntuación, queda por delante quien la alcanzó primero.',
  '1. Pendant l’événement, chaque point de recharge obtenu en achetant des packs compte pour 1 point (1 $ = 10 points).\n2. Atteignez 8 000 points (800 $) pour entrer dans le classement inter-serveurs.\n3. Les récompenses sont envoyées selon le classement à la fin de l’événement. Le top 20 reçoit Interstellaire · Cuirassé du futur suprême (permanent).\n4. À score égal, le premier à l’atteindre est mieux classé.',
  '1. Selama event, setiap Poin Isi Ulang dari pembelian paket dihitung 1 poin ($1 = 10 poin).\n2. Capai 8.000 poin ($800) untuk masuk papan peringkat lintas server.\n3. Hadiah dikirim sesuai peringkat lintas server saat event berakhir. 20 teratas mendapat Antarbintang · Kapal Perang Masa Depan Agung (Permanen).\n4. Jika poin sama, yang lebih dulu mencapainya berada di atas.',
  '1. Während des Events zählt jeder durch Paketkäufe erhaltene Aufladepunkt als 1 Punkt (1 $ = 10 Punkte).\n2. Ab 8.000 Punkten (800 $) erscheinst du in der serverübergreifenden Rangliste.\n3. Nach Eventende werden die Belohnungen nach Rang vergeben. Die Top 20 erhalten Interstellar · Höchstes Zukunftskriegsschiff (permanent).\n4. Bei Punktgleichheit liegt vorn, wer die Punktzahl zuerst erreicht hat.',
  '1. 이벤트 기간 동안 패키지 구매로 획득한 충전 포인트 1점당 1점이 집계됩니다($1 = 10점).\n2. 누적 8,000점($800)에 도달해야 서버 연합 랭킹에 오를 수 있습니다.\n3. 이벤트 종료 후 서버 연합 순위에 따라 보상이 지급되며, 상위 20명은 성간 횡단·지존 미래 전함(영구)을 획득합니다.\n4. 점수가 같으면 먼저 달성한 사람이 상위에 오릅니다.',
  '1. 活動期間，每購買禮包獲得1儲值積分，計1分（$1 = 10分）。\n2. 累計達到8000分（$800）方可登上跨服排行榜。\n3. 活動結束後按跨服排名發放獎勵，前20名可獲得星際穿越·至尊未來戰艦（永久）。\n4. 積分相同時，先達到者排名靠前。',
  '1. Во время эвента каждое очко пополнения, полученное за покупку наборов, даёт 1 очко ($1 = 10 очков).\n2. Наберите 8000 очков ($800), чтобы попасть в межсерверный рейтинг.\n3. После окончания эвента награды выдаются по месту в рейтинге. Топ-20 получат «Межзвёздный · Верховный линкор будущего» (навсегда).\n4. При равенстве очков выше тот, кто набрал их раньше.',
  '1. Під час події кожне очко поповнення, отримане за купівлю наборів, дає 1 очко ($1 = 10 очок).\n2. Наберіть 8000 очок ($800), щоб потрапити до міжсерверного рейтингу.\n3. Після завершення події нагороди видаються за місцем у рейтингу. Топ-20 отримають «Міжзоряний · Верховний лінкор майбутнього» (назавжди).\n4. За рівності очок вище той, хто набрав їх раніше.',
  '1. イベント期間中、パック購入で得たチャージポイント1につき1ポイント加算されます（$1 = 10ポイント）。\n2. 累計8,000ポイント（$800）に達するとサーバー横断ランキングに載ります。\n3. イベント終了後、サーバー横断順位に応じて報酬を配布します。上位20名は「星間横断・至尊未来戦艦（永久）」を獲得できます。\n4. 同点の場合は、先に達成した方が上位になります。',
  '1. Durante l’evento, ogni punto ricarica ottenuto acquistando pacchetti vale 1 punto ($1 = 10 punti).\n2. Raggiungi 8.000 punti ($800) per entrare nella classifica tra server.\n3. Al termine dell’evento le ricompense vengono assegnate in base alla classifica. I primi 20 ricevono Interstellare · Nave da guerra futura suprema (permanente).\n4. A parità di punti, è più in alto chi li ha raggiunti per primo.',
  '1. W trakcie wydarzenia każdy punkt doładowania zdobyty za zakup pakietów to 1 punkt (1 $ = 10 pkt).\n2. Zdobądź 8000 pkt (800 $), aby trafić do rankingu międzyserwerowego.\n3. Po zakończeniu wydarzenia nagrody są przyznawane według miejsca w rankingu. Top 20 otrzymuje Międzygwiezdny · Najwyższy okręt przyszłości (na stałe).\n4. Przy równej liczbie punktów wyżej jest ten, kto zdobył ją pierwszy.',
  '1. Durante o evento, cada ponto de recarga obtido ao comprar pacotes vale 1 ponto ($1 = 10 pontos).\n2. Atinge 8000 pontos ($800) para entrar na classificação entre servidores.\n3. No fim do evento, as recompensas são enviadas conforme a classificação. O top 20 recebe Interestelar · Navio de guerra futuro supremo (permanente).\n4. Em caso de empate, fica à frente quem atingiu a pontuação primeiro.',
  '1. Etkinlik süresince paket alımlarından kazanılan her Yükleme Puanı 1 puan sayılır ($1 = 10 puan).\n2. Sunucular arası sıralamaya girmek için 8.000 puana ($800) ulaş.\n3. Etkinlik bitince ödüller sunucular arası sıralamaya göre gönderilir. İlk 20, Yıldızlararası · Yüce Gelecek Savaş Gemisi’ni (Kalıcı) alır.\n4. Puanlar eşitse, puana önce ulaşan üstte yer alır.',
  '1. ระหว่างกิจกรรม ทุก 1 แต้มเติมเงินที่ได้จากการซื้อแพ็กคิดเป็น 1 คะแนน ($1 = 10 คะแนน)\n2. สะสมครบ 8,000 คะแนน ($800) จึงจะขึ้นกระดานอันดับข้ามเซิร์ฟได้\n3. เมื่อกิจกรรมจบจะแจกรางวัลตามอันดับข้ามเซิร์ฟ 20 อันดับแรกได้รับ ข้ามดวงดาว · เรือรบแห่งอนาคตสูงสุด (ถาวร)\n4. หากคะแนนเท่ากัน ผู้ที่ทำได้ก่อนจะอยู่อันดับสูงกว่า'],
}
lines, nl = load('i18n/Text__Text.tsv')
allkeys = set(k for l in lines for k in l.split('\t')[0].split('|'))
anchor = [i for i, l in enumerate(lines) if l.split('\t')[0] == 'TXT_ActvWineCup_RevealClaim']
anchor = anchor[0] if anchor else len(lines) - 2
width = len(lines[anchor].split('\t'))
rows = []
for ks, tr in TR.items():
    assert not (set(ks) & allkeys), set(ks) & allkeys
    assert len(tr) == 16, (ks, len(tr))
    k = '|'.join(ks)
    c = [k, '', k] + [x.replace('\n', '\\n') for x in tr]
    c += [''] * (width - len(c))
    rows.append('\t'.join(c))
lines[anchor + 1:anchor + 1] = rows
save('i18n/Text__Text.tsv', lines, nl)
print('ok, new reward rows', len(R), 'temp ids', TMP, '-', tmp[0] - 1, '| text rows', len(rows))
