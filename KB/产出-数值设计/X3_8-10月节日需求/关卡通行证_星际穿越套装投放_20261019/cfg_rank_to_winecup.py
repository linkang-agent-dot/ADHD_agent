# -*- coding: utf-8 -*-
"""106030「星际争霸」跨服榜：充值积分计分 → 猜酒杯消耗朗姆酒券计分（用户 10-20）。
用户原话：「还是按消耗券积分，星际穿越套装应该是放在积分榜上，不是充值榜，充值榜直接改积分榜就行」。
只改现有行，不新增 ID：
  - ActvScoreTask 2352：TaskType 900(充值积分) → 440(消耗道具)，Parameter1 = 9201001 朗姆酒券，1 张 = 1 分
  - RankCfg 2095：RankCondition 8000 → 430（猜酒杯券经济模拟 v1：$800 ≈ 63 关 ≈ 累计耗券 433）
  - ActvOnline 106030 备注/描述；积分档 726201-05（100/300/600/1000/1500）本来就是 10-11 按耗券设计的，不动
  - 文案 16 语：活动描述 / 榜名 / 任务描述 / 规则
usage: python cfg_rank_to_winecup.py <worktree 根>
"""
import io, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
RANK_CONDITION = 430


def edit(name, row_id, cols):
    p = ROOT + name
    raw = io.open(p, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    lines = raw.decode('utf-8').split(nl)
    hit = 0
    for i, l in enumerate(lines):
        c = l.split('\t')
        if c[0] == row_id:
            for k, v in cols.items():
                c[k] = v
            lines[i] = '\t'.join(c)
            hit += 1
    assert hit == 1, (name, row_id, hit)
    io.open(p, 'wb').write(nl.join(lines).encode('utf-8'))


# ActvOnline 106030：[1]备注 [3]描述
edit('ActvOnline__ActvOnline.tsv', '106030', {
    1: '26万圣节-星际争霸跨服积分榜(猜酒杯消耗朗姆酒券计分,1张=1分;满430分上榜≈$800;前20=高级主城·至尊未来战舰;同猜酒杯段10-26~10-30)',
    3: '在船长的酒窖消耗朗姆酒券登上跨服榜，前20名赢取至尊未来战舰！',
})
# ActvScoreTask 2352：[1]描述 [4]TaskType [5]Parameter1
edit('ActvScore__ActvScoreTask.tsv', '2352', {1: '每消耗1张朗姆酒券', 4: '440', 5: '9201001'})
# RankCfg 2095：[1]备注 [2]榜名 [14]RankCondition
edit('Rank__RankCfg.tsv', '2095', {
    1: '活动-26万圣节-星际争霸-跨服积分榜(猜酒杯消耗朗姆酒券)',
    2: '朗姆酒券积分榜',
    14: str(RANK_CONDITION),
})

# 文案：cn en sp fr id de kr zh ru ua jp it pl po tr th
TR = {
    'TXT_ActvOnline_ActvDesc_106030': [
        '在船长的酒窖消耗朗姆酒券登上跨服榜，前20名赢取至尊未来战舰！',
        "Spend Rum Vouchers in The Captain's Cellar to climb the cross-server board—top 20 win the Supreme Future Warship!",
        '¡Gasta Vales de Ron en La bodega de la capitana para subir en la clasificación entre servidores: el top 20 gana el Buque de guerra futuro supremo!',
        'Dépensez des Bons de Rhum dans La cave de la capitaine pour grimper au classement inter-serveurs : le top 20 remporte le Cuirassé du futur suprême !',
        'Pakai Kupon Rum di Gudang Anggur Kapten untuk naik di papan lintas server—20 teratas memenangkan Kapal Perang Masa Depan Agung!',
        'Setze im Weinkeller der Kapitänin Rum-Gutscheine ein und steige in der serverübergreifenden Rangliste auf – die Top 20 gewinnen das Höchste Zukunftskriegsschiff!',
        '선장의 술 창고에서 럼 교환권을 소모해 서버 연합 랭킹에 오르세요. 상위 20명은 지존 미래 전함을 획득합니다!',
        '在船長的酒窖消耗朗姆酒券登上跨服榜，前20名贏取至尊未來戰艦！',
        'Тратьте Ромовые ваучеры в Погребе капитана и поднимайтесь в межсерверном рейтинге — топ-20 получат Верховный линкор будущего!',
        'Витрачайте Ромові ваучери в Льоху капітана й піднімайтеся в міжсерверному рейтингу — топ-20 отримають Верховний лінкор майбутнього!',
        '船長の酒蔵でラム酒券を使ってサーバー横断ランキングへ！上位20名は至尊・未来戦艦を獲得！',
        'Spendi Buoni Rum nella Cantina della capitana per scalare la classifica tra server: i primi 20 vincono la Nave da guerra futura suprema!',
        'Wydawaj Kupony Rumowe w Piwnicy pani kapitan, by wspiąć się w rankingu międzyserwerowym — top 20 zdobywa Najwyższy okręt przyszłości!',
        'Gasta Vales de Rum na Adega da capitã para subir na classificação entre servidores: o top 20 ganha o Navio de guerra futuro supremo!',
        'Kaptanın Mahzeni’nde Rom Kuponu harcayarak sunucular arası sıralamada yüksel—ilk 20 Yüce Gelecek Savaş Gemisi’ni kazanır!',
        'ใช้คูปองเหล้ารัมในห้องเก็บเหล้าของกัปตันเพื่อไต่อันดับข้ามเซิร์ฟ 20 อันดับแรกรับเรือรบแห่งอนาคตสูงสุด!',
    ],
    'TXT_RankCfg_RankName_2095': [
        '朗姆酒券积分榜', 'Rum Voucher Points', 'Puntos de Vale de Ron', 'Points Bon de Rhum', 'Poin Kupon Rum',
        'Rum-Gutschein-Punkte', '럼 교환권 포인트', '朗姆酒券積分榜', 'Очки Ромовых ваучеров', 'Очки Ромових ваучерів',
        'ラム酒券ポイント', 'Punti Buono Rum', 'Punkty Kuponów Rumowych', 'Pontos de Vale de Rum', 'Rom Kuponu Puanı',
        'แต้มคูปองเหล้ารัม',
    ],
    'TXT_ActvScoreTask_TaskDesc_2352': [
        '每消耗1张朗姆酒券', 'Per 1 Rum Voucher spent', 'Por cada Vale de Ron gastado', 'Par Bon de Rhum dépensé',
        'Setiap 1 Kupon Rum dipakai', 'Pro eingesetztem Rum-Gutschein', '럼 교환권 1장 소모당', '每消耗1張朗姆酒券',
        'За каждый потраченный Ромовый ваучер', 'За кожен витрачений Ромовий ваучер', 'ラム酒券1枚使用ごと',
        'Per ogni Buono Rum speso', 'Za każdy wydany Kupon Rumowy', 'Por cada Vale de Rum gasto',
        'Harcanan her 1 Rom Kuponu için', 'ทุก 1 คูปองเหล้ารัมที่ใช้',
    ],
    'TXT_RuleTips_Content_16073': [
        '1. 活动期间，在「船长的酒窖」每消耗1张朗姆酒券，计1分。\\n2. 累计达到430分方可登上跨服排行榜。\\n3. 活动结束后按跨服排名发放奖励，前20名可获得星际穿越·至尊未来战舰（永久）。\\n4. 积分相同时，先达到者排名靠前。',
        "1. During the event, each Rum Voucher spent in The Captain's Cellar counts as 1 point.\\n2. Reach 430 points to enter the cross-server leaderboard.\\n3. Rewards are sent by cross-server rank when the event ends. The top 20 receive Interstellar · Supreme Future Warship (Permanent).\\n4. With equal points, whoever reached the score first ranks higher.",
        '1. Durante el evento, cada Vale de Ron gastado en La bodega de la capitana cuenta como 1 punto.\\n2. Alcanza 430 puntos para entrar en la clasificación entre servidores.\\n3. Al terminar el evento se entregan las recompensas según la clasificación. El top 20 recibe Interestelar · Buque de guerra futuro supremo (permanente).\\n4. Con la misma puntuación, queda por delante quien la alcanzó primero.',
        "1. Pendant l’événement, chaque Bon de Rhum dépensé dans La cave de la capitaine compte pour 1 point.\\n2. Atteignez 430 points pour entrer dans le classement inter-serveurs.\\n3. À la fin de l’événement, les récompenses sont envoyées selon le classement. Le top 20 reçoit Interstellaire · Cuirassé du futur suprême (permanent).\\n4. À égalité de points, le premier à atteindre le score est classé devant.",
        '1. Selama event, setiap 1 Kupon Rum yang dipakai di Gudang Anggur Kapten dihitung 1 poin.\\n2. Capai 430 poin untuk masuk papan peringkat lintas server.\\n3. Hadiah dikirim sesuai peringkat lintas server saat event berakhir. 20 teratas mendapatkan Antarbintang · Kapal Perang Masa Depan Agung (Permanen).\\n4. Jika poin sama, yang lebih dulu mencapainya berada di atas.',
        '1. Während des Events zählt jeder im Weinkeller der Kapitänin eingesetzte Rum-Gutschein als 1 Punkt.\\n2. Erreiche 430 Punkte, um in die serverübergreifende Rangliste zu kommen.\\n3. Nach Eventende werden die Belohnungen nach Rang vergeben. Die Top 20 erhalten Interstellar · Höchstes Zukunftskriegsschiff (dauerhaft).\\n4. Bei Punktgleichheit liegt vorn, wer die Punktzahl zuerst erreicht hat.',
        '1. 이벤트 기간 동안 선장의 술 창고에서 럼 교환권 1장을 소모할 때마다 1점을 획득합니다.\\n2. 누적 430점 이상이어야 서버 연합 랭킹에 오를 수 있습니다.\\n3. 이벤트 종료 후 서버 연합 순위에 따라 보상이 지급되며, 상위 20명은 성간 여행·지존 미래 전함(영구)을 획득합니다.\\n4. 점수가 같으면 먼저 달성한 플레이어가 상위에 오릅니다.',
        '1. 活動期間，在「船長的酒窖」每消耗1張朗姆酒券，計1分。\\n2. 累計達到430分方可登上跨服排行榜。\\n3. 活動結束後按跨服排名發放獎勵，前20名可獲得星際穿越·至尊未來戰艦（永久）。\\n4. 積分相同時，先達到者排名靠前。',
        '1. Во время эвента каждый Ромовый ваучер, потраченный в Погребе капитана, даёт 1 очко.\\n2. Наберите 430 очков, чтобы попасть в межсерверный рейтинг.\\n3. После окончания эвента награды выдаются по месту в рейтинге. Топ-20 получат «Межзвёздный · Верховный линкор будущего» (навсегда).\\n4. При равенстве очков выше тот, кто набрал их раньше.',
        '1. Під час події кожен Ромовий ваучер, витрачений у Льоху капітана, дає 1 очко.\\n2. Наберіть 430 очок, щоб потрапити до міжсерверного рейтингу.\\n3. Після завершення події нагороди видаються за місцем у рейтингу. Топ-20 отримають «Міжзоряний · Верховний лінкор майбутнього» (назавжди).\\n4. За рівності очок вище той, хто набрав їх раніше.',
        '1. イベント期間中、船長の酒蔵でラム酒券を1枚使うごとに1ポイント獲得します。\\n2. 累計430ポイントに達するとサーバー横断ランキングに登録されます。\\n3. イベント終了後、サーバー横断順位に応じて報酬が送られます。上位20名は星間航行・至尊未来戦艦（永久）を獲得します。\\n4. ポイントが同じ場合は、先に達成したプレイヤーが上位になります。',
        '1. Durante l’evento, ogni Buono Rum speso nella Cantina della capitana vale 1 punto.\\n2. Raggiungi 430 punti per entrare nella classifica tra server.\\n3. Al termine dell’evento le ricompense vengono inviate in base alla classifica. I primi 20 ricevono Interstellare · Nave da guerra futura suprema (permanente).\\n4. A parità di punti, è più in alto chi ha raggiunto il punteggio per primo.',
        '1. W trakcie wydarzenia każdy Kupon Rumowy wydany w Piwnicy pani kapitan to 1 punkt.\\n2. Zdobądź 430 pkt, aby trafić do rankingu międzyserwerowego.\\n3. Po zakończeniu wydarzenia nagrody są przyznawane według miejsca w rankingu. Top 20 otrzymuje Międzygwiezdny · Najwyższy okręt przyszłości (na stałe).\\n4. Przy równej liczbie punktów wyżej jest ten, kto zdobył ją pierwszy.',
        '1. Durante o evento, cada Vale de Rum gasto na Adega da capitã vale 1 ponto.\\n2. Atinge 430 pontos para entrar na classificação entre servidores.\\n3. No fim do evento, as recompensas são enviadas conforme a classificação. O top 20 recebe Interestelar · Navio de guerra futuro supremo (permanente).\\n4. Em caso de empate, fica à frente quem atingiu a pontuação primeiro.',
        '1. Etkinlik süresince Kaptanın Mahzeni’nde harcanan her Rom Kuponu 1 puan sayılır.\\n2. Sunucular arası sıralamaya girmek için 430 puana ulaş.\\n3. Etkinlik bitince ödüller sıralamaya göre gönderilir. İlk 20, Yıldızlararası · Yüce Gelecek Savaş Gemisi’ni (Kalıcı) alır.\\n4. Puanlar eşitse, puana önce ulaşan üstte yer alır.',
        '1. ระหว่างกิจกรรม ทุกคูปองเหล้ารัมที่ใช้ในห้องเก็บเหล้าของกัปตันนับเป็น 1 แต้ม\\n2. สะสมให้ถึง 430 แต้มจึงจะติดอันดับข้ามเซิร์ฟ\\n3. เมื่อกิจกรรมสิ้นสุดจะส่งรางวัลตามอันดับข้ามเซิร์ฟ 20 อันดับแรกรับ ข้ามดวงดาว · เรือรบแห่งอนาคตสูงสุด (ถาวร)\\n4. หากแต้มเท่ากัน ผู้ที่ทำได้ก่อนจะอยู่อันดับสูงกว่า',
    ],
}

p = ROOT + 'i18n/Text__Text.tsv'
raw = io.open(p, 'rb').read()
nl = '\r\n' if b'\r\n' in raw else '\n'
lines = raw.decode('utf-8').split(nl)
done = set()
for i, l in enumerate(lines):
    c = l.split('\t')
    if c[0] in TR:
        tr = TR[c[0]]
        assert len(tr) == 16, c[0]
        c[3:19] = tr
        lines[i] = '\t'.join(c)
        done.add(c[0])
assert done == set(TR), set(TR) - done
io.open(p, 'wb').write(nl.join(lines).encode('utf-8'))
print('ok')
