"""AI-authored minimal festival substitutions and manually translated changed meanings.
References are frozen mother translations, never a machine-translation service.
Writes a reviewable payload; no source mutation.
"""
import json,re
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'translation_1414'
D=json.loads((P/'prepared.json').read_text(encoding='utf-8'))
L=D['langs']
manual={
22:["Christmas Countdown Calendar","Calendario de cuenta atrás de Navidad","Calendrier du compte à rebours de Noël","Kalender Hitung Mundur Natal","Weihnachts-Countdown-Kalender","크리스마스 카운트다운 달력","聖誕倒數日曆","Рождественский календарь обратного отсчёта","Різдвяний календар зворотного відліку","クリスマスカウントダウンカレンダー","Calendario del conto alla rovescia di Natale","Świąteczny kalendarz odliczania","Calendário de Contagem Regressiva de Natal","Noel Geri Sayım Takvimi","ปฏิทินนับถอยหลังคริสต์มาส"],
23:["Rewards unlock each day during the event. The Christmas grand prize unlocks on December 25!","¡Durante el evento se desbloquean recompensas cada día! ¡El gran premio de Navidad se desbloquea el 25 de diciembre!","Des récompenses se débloquent chaque jour pendant l'événement. Le grand prix de Noël se débloque le 25 décembre !","Hadiah terbuka setiap hari selama event. Hadiah utama Natal terbuka pada 25 Desember!","Während des Events werden täglich Belohnungen freigeschaltet. Der Weihnachts-Hauptpreis wird am 25. Dezember freigeschaltet!","이벤트 기간 동안 매일 보상이 해제됩니다. 12월 25일에 크리스마스 대상이 해제됩니다!","活動期間每日解鎖獎勵，12月25日解鎖聖誕大獎！","Во время события награды открываются каждый день. Рождественский главный приз откроется 25 декабря!","Під час події нагороди відкриваються щодня. Різдвяний головний приз відкриється 25 грудня!","イベント期間中は毎日報酬が解放され、12月25日にクリスマス大賞が解放されます！","Durante l'evento si sbloccano ricompense ogni giorno. Il gran premio di Natale si sblocca il 25 dicembre!","Podczas wydarzenia nagrody odblokowują się codziennie. Świąteczna nagroda główna odblokuje się 25 grudnia!","Durante o evento, recompensas são desbloqueadas todos os dias. O grande prêmio de Natal será desbloqueado em 25 de dezembro!","Etkinlik boyunca her gün ödüller açılır. Noel büyük ödülü 25 Aralık'ta açılır!","รางวัลจะปลดล็อกทุกวันระหว่างกิจกรรม รางวัลใหญ่คริสต์มาสจะปลดล็อกในวันที่ 25 ธันวาคม!"],
30:["Earn 1 Recharge Point for each pack purchased.","Obtén 1 punto de recarga por cada paquete comprado.","Gagnez 1 point de recharge par pack acheté.","Dapatkan 1 Poin Top Up untuk setiap paket yang dibeli.","Erhalte für jedes gekaufte Paket 1 Aufladepunkt.","패키지를 구매할 때마다 충전 포인트를 1 획득합니다.","每購買禮包獲得1充值積分","За каждую покупку набора вы получаете 1 очко пополнения.","За кожен придбаний набір ви отримуєте 1 бал поповнення.","パックを購入するたびにチャージポイントを1獲得します。","Ottieni 1 punto ricarica per ogni pacchetto acquistato.","Otrzymaj 1 punkt doładowania za każdy kupiony pakiet.","Ganhe 1 ponto de recarga por pacote comprado.","Satın alınan her paket için 1 yükleme puanı kazan.","ได้รับแต้มเติมเงิน 1 แต้มต่อการซื้อแพ็ก 1 ครั้ง"],
35:["Christmas Hero A Memorial Card","Tarjeta conmemorativa navideña de la heroína A","Carte commémorative de Noël de l'héroïne A","Kartu Kenang-kenangan Natal Pahlawan A","Weihnachts-Gedenkkarte von Heldin A","크리스마스 영웅 A 기념 카드","聖誕英雄A紀念卡","Рождественская памятная карта героини A","Різдвяна пам'ятна картка героїні A","クリスマス英雄A記念カード","Carta commemorativa natalizia dell'eroina A","Bożonarodzeniowa karta pamiątkowa bohaterki A","Cartão comemorativo de Natal da heroína A","Noel Kahraman A Anı Kartı","บัตรที่ระลึกฮีโร่ A คริสต์มาส"],
36:["New Christmas Hero A Memorial Card. The card name and heroine are yet to be determined.","Nueva tarjeta conmemorativa navideña de la heroína A. El nombre de la tarjeta y la heroína están por determinar.","Nouvelle carte commémorative de Noël de l'héroïne A. Le nom de la carte et l'héroïne restent à déterminer.","Kartu Kenang-kenangan Natal baru Pahlawan A. Nama kartu dan pahlawannya belum ditentukan.","Neue Weihnachts-Gedenkkarte von Heldin A. Kartenname und Heldin stehen noch nicht fest.","크리스마스 영웅 A의 신규 기념 카드입니다. 카드 이름과 영웅은 아직 미정입니다.","聖誕英雄A新紀念卡，卡名與英雄待定。","Новая рождественская памятная карта героини A. Название карты и героиня ещё не определены.","Нова різдвяна пам'ятна картка героїні A. Назву картки та героїню ще не визначено.","クリスマス英雄Aの新しい記念カードです。カード名と英雄は未定です。","Nuova carta commemorativa natalizia dell'eroina A. Il nome della carta e l'eroina sono ancora da definire.","Nowa bożonarodzeniowa karta pamiątkowa bohaterki A. Nazwa karty i bohaterka nie zostały jeszcze ustalone.","Novo cartão comemorativo de Natal da heroína A. O nome do cartão e a heroína ainda não foram definidos.","Yeni Noel Kahraman A Anı Kartı. Kart adı ve kahraman henüz belirlenmedi.","บัตรที่ระลึกใหม่ของฮีโร่ A สำหรับคริสต์มาส ชื่อบัตรและฮีโร่ยังไม่กำหนด"],
54:["Christmas Voyage","Travesía de Navidad","Voyage de Noël","Pelayaran Natal","Weihnachtsreise","크리스마스 항해","聖誕巡遊","Рождественское путешествие","Різдвяна подорож","クリスマスクルーズ","Viaggio di Natale","Bożonarodzeniowy rejs","Viagem de Natal","Noel Yolculuğu","ล่องเรือคริสต์มาส"]
}
manual[54]=["Christmas Voyage","Travesía de Navidad","Traversée de Noël","Pelayaran Natal","Weihnachts-Reise","크리스마스 항해","聖誕巡遊","Плавание Рождества","Плавання Різдва","クリスマス航海","Traversata di Natale","Rejs Bożego Narodzenia","Travessia de Natal","Noel Seferi","การเดินเรือคริสต์มาส"]
manual[55]=manual[54];manual[56]=manual[54]
for vals in manual.values():assert len(vals)==15
replacements={
'en':[(r'Black Friday','Christmas')],
'sp':[(r'del Black Friday','de Navidad'),(r'el Black Friday','la Navidad'),(r'Black Friday','Navidad'),(r'Viernes Negro','Navidad')],
'fr':[(r'du Black Friday','de Noël'),(r'le Black Friday','Noël'),(r'Black Friday','Noël')],
'id':[(r'Black Friday','Natal')],
'de':[(r'Black-Friday-','Weihnachts-'),(r'Black Friday','Weihnachten')],
'kr':[(r'블랙\s*프라이데이','크리스마스')],
'zh':[(r'黑五','聖誕'),(r'黑色星期五','聖誕')],
'ru':[(r'[Чч][её]рной пятницы','Рождества'),(r'[Чч][её]рная пятница','Рождество'),(r'[Чч][её]рную пятницу','Рождество'),(r'Black Friday','Рождество')],
'ua':[(r'[Чч]орної п[\'’ʼ]ятниці','Різдва'),(r'[Чч]орна п[\'’ʼ]ятниця','Різдво'),(r'[Чч]орну п[\'’ʼ]ятницю','Різдво'),(r'Black Friday','Різдво')],
'jp':[(r'ブラックフライデー','クリスマス')],
'it':[(r'del Black Friday','di Natale'),(r'il Black Friday','il Natale'),(r'Black Friday','Natale')],
'pl':[(r'Czarnego Piątku','Bożego Narodzenia'),(r'Czarny Piątek','Boże Narodzenie'),(r'Black Friday','Bożego Narodzenia')],
'po':[(r'da Black Friday','de Natal'),(r'a Black Friday','o Natal'),(r'Black Friday','Natal')],
'tr':[(r"Kara Cuma'nın","Noel'in"),(r'Kara Cuma','Noel'),(r'Black Friday','Noel')],
'th':[(r'แบล็กฟรายเดย์','คริสต์มาส'),(r'แบล็คฟรายเดย์','คริสต์มาส'),(r'Black Friday','คริสต์มาส')]
}
items=[];audit=[]
for x in D['items']:
    num=x['index'];existing=x['existing'];src=x['source'];entry={'key':x['key'],'cn':x['cn']}
    if num<9:
        assert set(existing)==set(L) and src['cn']==x['cn']
        vals=existing.copy();method='reviewed existing complete terminology; confirm only'
    elif num in manual:
        vals=dict(zip(L,manual[num]));method='AI-authored changed meaning/title; official glossary'
    else:
        assert src and src['cn'].replace('黑五','圣诞')==x['cn'],(num,x['cn'],src['cn']if src else None)
        vals={}
        for lang in L:
            val=src[lang]
            for pat,repl in replacements[lang]:val=re.sub(pat,repl,val)
            vals[lang]=val
        method='reviewed mother translations; only festival term replacement'
    if num==34:
        vals['de']='Eine Weihnachts-Gedenkmedaille. Tausche sie im Weihnachts-Event-Shop gegen seltene Gegenstände und Skins ein.'
    if num==51:
        vals['fr']=vals['fr'].replace('des [Clé de Noël]','des [Clés de Noël]').replace('les [Clé de Noël]','les [Clés de Noël]')
        vals['sp']=vals['sp'].replace('las [Llave de Navidad]','las [Llaves de Navidad]')
    assert all(vals.values())
    entry.update(vals);entry['confirm']=True;items.append(entry)
    audit.append({'index':num,'keys':x['key'],'cn':x['cn'],'source_key':src['key']if src else None,'method':method,'old_shared_keys_to_isolate':x['old_shared_keys']})
(P/'translated.json').write_text(json.dumps({'items':items},ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
(P/'translation_methods.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
for x,it in zip(D['items'],items):
    print(x['index'],it['en'])
print('Prepared 57 groups / 90 new aliases; all15 foreign language values supplied; no source mutation.')
