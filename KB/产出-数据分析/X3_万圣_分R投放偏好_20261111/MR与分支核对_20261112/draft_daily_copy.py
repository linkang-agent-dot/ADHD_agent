"""只生成待定稿文案，不写TSV、Google Sheet或Git。改前从固定MR快照取。"""
from pathlib import Path
import csv,json,re
from collections import Counter
HERE=Path(__file__).resolve().parent
source=json.loads((HERE/'三分支与MR完整现查.json').read_text(encoding='utf-8'))['MR5466']
# 每语依次：航海每日标题、黑五每日标题、航海每日描述、黑五每日描述、901每日任务、902每日任务、混合页备用描述。
copy={
 'cn':['航海每日充值','黑五每日充值','完成每日充值任务，领取航海奖励。任务次日刷新。','完成每日充值任务，领取黑五奖励。任务次日刷新。','今日购买{0}个{1}及以上价位的礼包','今日通过节日礼包获得{0}充值积分','每日任务次日刷新；累计档位按活动期间总积分计算。'],
 'en':['Voyage Daily Top-Up','Black Friday Daily Top-Up','Complete daily top-up tasks to claim Voyage rewards. Tasks reset the next day.','Complete daily top-up tasks to claim Black Friday rewards. Tasks reset the next day.','Purchase {0} packs priced at {1} or above today','Earn {0} purchase points from event packs today','Daily tasks reset the next day. Cumulative milestones count all points earned during the event.'],
 'sp':['Recarga diaria de Travesía','Recarga diaria del Black Friday','Completa las tareas diarias de recarga para reclamar recompensas de Travesía. Las tareas se reinician al día siguiente.','Completa las tareas diarias de recarga para reclamar recompensas del Black Friday. Las tareas se reinician al día siguiente.','Compra hoy {0} paquetes de {1} o más','Consigue hoy {0} puntos de compra con paquetes del evento','Las tareas diarias se reinician al día siguiente. Los hitos acumulativos cuentan todos los puntos obtenidos durante el evento.'],
 'fr':['Recharge quotidienne du Voyage','Recharge quotidienne du Black Friday','Terminez les tâches de recharge quotidiennes pour obtenir les récompenses du Voyage. Les tâches se réinitialisent le lendemain.','Terminez les tâches de recharge quotidiennes pour obtenir les récompenses du Black Friday. Les tâches se réinitialisent le lendemain.',"Achetez aujourd’hui {0} lots d’une valeur de {1} ou plus","Gagnez aujourd’hui {0} points d’achat grâce aux lots de l’événement","Les tâches quotidiennes se réinitialisent le lendemain. Les paliers cumulés comptabilisent tous les points gagnés pendant l’événement."],
 'id':['Isi Ulang Harian Pelayaran','Isi Ulang Harian Black Friday','Selesaikan misi isi ulang harian untuk mengklaim hadiah Pelayaran. Misi direset keesokan harinya.','Selesaikan misi isi ulang harian untuk mengklaim hadiah Black Friday. Misi direset keesokan harinya.','Beli {0} paket seharga {1} atau lebih hari ini','Dapatkan {0} poin Top up dari paket event hari ini','Misi harian direset keesokan harinya. Target kumulatif menghitung semua poin yang diperoleh selama event.'],
 'de':['Tägliche Reise-Aufladung','Tägliche Black-Friday-Aufladung','Schließe tägliche Aufladeaufgaben ab, um Reise-Belohnungen zu erhalten. Die Aufgaben werden am nächsten Tag zurückgesetzt.','Schließe tägliche Aufladeaufgaben ab, um Black-Friday-Belohnungen zu erhalten. Die Aufgaben werden am nächsten Tag zurückgesetzt.','Kaufe heute {0} Pakete im Wert von jeweils mindestens {1}','Verdiene heute {0} Einkaufspunkte durch Event-Pakete','Tägliche Aufgaben werden am nächsten Tag zurückgesetzt. Kumulative Meilensteine zählen alle während des Events verdienten Punkte.'],
 'kr':['항해 일일 충전','블랙 프라이데이 일일 충전','일일 충전 임무를 완료하고 항해 보상을 받으세요. 임무는 다음 날 초기화됩니다.','일일 충전 임무를 완료하고 블랙 프라이데이 보상을 받으세요. 임무는 다음 날 초기화됩니다.','오늘 {1} 이상 가격의 패키지 {0}개 구매','오늘 이벤트 패키지로 충전 포인트 {0} 획득','일일 임무는 다음 날 초기화됩니다. 누적 단계는 이벤트 기간에 획득한 전체 포인트로 계산됩니다.'],
 'zh':['航海每日儲值','黑五每日儲值','完成每日儲值任務，領取航海獎勵。任務隔日重置。','完成每日儲值任務，領取黑五獎勵。任務隔日重置。','今日購買{0}個{1}及以上價位的禮包','今日透過節日禮包獲得{0}儲值積分','每日任務隔日重置；累計檔位按活動期間總積分計算。'],
 'ru':['Ежедневное пополнение плавания','Ежедневное пополнение Чёрной пятницы','Выполняйте ежедневные задания на пополнение и получайте награды плавания. Задания сбрасываются на следующий день.','Выполняйте ежедневные задания на пополнение и получайте награды Чёрной пятницы. Задания сбрасываются на следующий день.','Купите сегодня {0} наборов стоимостью от {1} каждый','Получите сегодня {0} очков покупок из праздничных наборов','Ежедневные задания сбрасываются на следующий день. Накопительные этапы учитывают все очки, полученные за время события.'],
 'ua':['Щоденне поповнення плавання',"Щоденне поповнення Чорної п’ятниці",'Виконуйте щоденні завдання на поповнення й отримуйте нагороди плавання. Завдання скидаються наступного дня.',"Виконуйте щоденні завдання на поповнення й отримуйте нагороди Чорної п’ятниці. Завдання скидаються наступного дня.",'Придбайте сьогодні {0} наборів вартістю від {1} кожен','Отримайте сьогодні {0} балів за покупку зі святкових наборів','Щоденні завдання скидаються наступного дня. Накопичувальні етапи враховують усі бали, отримані протягом події.'],
 'jp':['航海デイリーチャージ','ブラックフライデーデイリーチャージ','デイリーチャージ任務を達成して航海報酬を受け取りましょう。任務は翌日にリセットされます。','デイリーチャージ任務を達成してブラックフライデー報酬を受け取りましょう。任務は翌日にリセットされます。','本日、{1}以上のパックを{0}個購入する','本日、イベントパックでチャージポイントを{0}獲得する','デイリー任務は翌日にリセットされます。累計段階はイベント期間中に獲得した合計ポイントで計算されます。'],
 'it':['Ricarica giornaliera del Viaggio','Ricarica giornaliera del Black Friday','Completa le missioni giornaliere di ricarica per ottenere le ricompense del Viaggio. Le missioni si azzerano il giorno successivo.','Completa le missioni giornaliere di ricarica per ottenere le ricompense del Black Friday. Le missioni si azzerano il giorno successivo.','Acquista oggi {0} pacchetti del valore di almeno {1} ciascuno','Ottieni oggi {0} punti acquisto dai pacchetti evento','Le missioni giornaliere si azzerano il giorno successivo. I traguardi cumulativi conteggiano tutti i punti ottenuti durante l’evento.'],
 'pl':['Codzienne doładowanie Rejsu','Codzienne doładowanie Black Friday','Wykonuj codzienne zadania doładowania, aby odebrać nagrody Rejsu. Zadania resetują się następnego dnia.','Wykonuj codzienne zadania doładowania, aby odebrać nagrody Black Friday. Zadania resetują się następnego dnia.','Kup dzisiaj {0} pakietów o wartości co najmniej {1} każdy','Zdobądź dzisiaj {0} punktów zakupu z pakietów wydarzenia','Codzienne zadania resetują się następnego dnia. Progi łączne uwzględniają wszystkie punkty zdobyte podczas wydarzenia.'],
 'po':['Recarga diária da Viagem','Recarga diária da Black Friday','Conclua as missões diárias de recarga para resgatar recompensas da Viagem. As missões são reiniciadas no dia seguinte.','Conclua as missões diárias de recarga para resgatar recompensas da Black Friday. As missões são reiniciadas no dia seguinte.','Compre hoje {0} pacotes no valor de {1} ou mais cada','Ganhe hoje {0} pontos de compra com pacotes do evento','As missões diárias são reiniciadas no dia seguinte. Os marcos cumulativos contam todos os pontos obtidos durante o evento.'],
 'tr':['Günlük Yolculuk Yüklemesi','Günlük Kara Cuma Yüklemesi','Yolculuk ödüllerini almak için günlük yükleme görevlerini tamamla. Görevler ertesi gün sıfırlanır.','Kara Cuma ödüllerini almak için günlük yükleme görevlerini tamamla. Görevler ertesi gün sıfırlanır.','Bugün her biri en az {1} değerinde {0} paket satın al','Bugün etkinlik paketlerinden {0} satın alma puanı kazan','Günlük görevler ertesi gün sıfırlanır. Birikimli aşamalar, etkinlik boyunca kazanılan tüm puanları sayar.'],
 'th':['เติมเงินรายวันการเดินเรือ','เติมเงินรายวันแบล็กฟรายเดย์','ทำภารกิจเติมเงินรายวันให้สำเร็จเพื่อรับรางวัลการเดินเรือ ภารกิจจะรีเซ็ตในวันถัดไป','ทำภารกิจเติมเงินรายวันให้สำเร็จเพื่อรับรางวัลแบล็กฟรายเดย์ ภารกิจจะรีเซ็ตในวันถัดไป','วันนี้ซื้อแพ็กเกจมูลค่า {1} ขึ้นไปจำนวน {0} แพ็ก','วันนี้รับคะแนนเติมเงิน {0} จากแพ็กกิจกรรม','ภารกิจรายวันจะรีเซ็ตในวันถัดไป ขั้นรางวัลสะสมจะนับคะแนนทั้งหมดที่ได้รับตลอดช่วงกิจกรรม'],
}
targets=[
 ('航海宿主标题','TXT_ActvOnline_ActvName_100653',0,'仅在界面限定为每日任务时适用；混合页不能整页误标每日'),
 ('黑五宿主标题','TXT_ActvOnline_ActvName_100652',1,'同上；当前尚有累计档，需用户决定分区或保留中性整页标题'),
 ('航海宿主描述','TXT_ActvOnline_ActvDesc_100653',2,'每日分区描述候选；混合页应选下方备用描述'),
 ('黑五宿主描述','TXT_ActvOnline_ActvDesc_100652',3,'每日分区描述候选；混合页应选下方备用描述'),
 ('103911每日子活动标题','TXT_ActvOnline_ActvName_103911',0,'每日子活动'),
 ('103912每日子活动标题','TXT_ActvOnline_ActvName_103912',1,'每日子活动'),
 ('103911每日子活动描述','TXT_ActvOnline_ActvDesc_103911',2,'每日子活动；简洁描述，不重复列奖励数量'),
 ('103912每日子活动描述','TXT_ActvOnline_ActvDesc_103912',3,'每日子活动；继续不新增错误奖励句'),
 ('每日低档任务119/122','TXT_TaskType_EventTxt2_901',4,'改前来自共享模板；改后仅拟用于每日任务，不直接改共享key'),
 ('每日积分任务121/123','TXT_TaskType_EventTxt2_902',5,'同一{0}分别填500/200；不得同时改宿主累计100/400/1000任务'),
]
records=[]
for lang,values in copy.items():
 assert len(values)==7
 for label,key,index,scope in targets:
  before=source['Text'][key][lang];after=values[index]
  assert Counter(re.findall(r'\{\d+\}',before))==Counter(re.findall(r'\{\d+\}',after)),(lang,key)
  records.append({'language':lang,'target':label,'source_key':key,'scope':scope,'before':before,'after_draft':after})
records.extend({'language':lang,'target':'混合页备用描述','source_key':'TXT_ActvOnline_ActvDesc_100653 / 100652','scope':'保留每日+累计混排时优先，替换单纯累计介绍','before':{'航海':source['Text']['TXT_ActvOnline_ActvDesc_100653'][lang],'黑五':source['Text']['TXT_ActvOnline_ActvDesc_100652'][lang]},'after_draft':values[6]} for lang,values in copy.items())
(HERE/'16语每日文案_改前改后_草稿.json').write_text(json.dumps({'status':'草稿，待用户定稿，未入表未提交','baseline':source['sha'],'records':records},ensure_ascii=False,indent=2),encoding='utf-8')
with (HERE/'16语每日文案_改前改后_草稿.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['language','target','source_key','scope','before','after_draft']);writer.writeheader();writer.writerows(records)
text='''# 每日充值文案草稿：中文候选 + 16语改前/改后

**状态：只供用户定稿。未写TSV/Sheet，未提交，!5466先不合。** 改前取!5466固定源562d44f，不把dev旧错句混作新稿基线；dev/df/master差异见本目录先报报告。

## 中文先选口径

| 候选 | 航海/黑五标题 | 描述 | 适用范围 |
|---|---|---|---|
| A（每日子任务推荐） | 航海每日充值 / 黑五每日充值 | 完成每日充值任务，领取航海/黑五奖励。任务次日刷新。 | 每日子活动或每日分区；16语主草稿按A展开 |
| B | 航海每日礼 / 黑五每日礼 | 每日充值达标即可领奖，任务次日刷新。 | 更短，但“充值任务”的指向不如A直接 |
| C（现有混合整页推荐） | 航海充值礼 / 黑五充值礼；每日分区用A | 每日任务次日刷新；累计档位按活动期间总积分计算。 | 保留每日两行+累计多档的现界面时，避免把累计档说成每日重置 |

每日低档任务草稿：`今日购买{0}个{1}及以上价位的礼包`（实际=今日购买1个$4.99及以上价位的礼包）。每日积分任务草稿：`今日通过节日礼包获得{0}充值积分`（每日卡200、每日勋章500）。不改门槛、不重复添加1500错误奖励说明。

**需要用户定的是A/B及其作用区域，或保留混合页选C。** 不是要求先改充值玩法。当前100/400/1000累计档与每日任务共用TaskType902，不能把这个共享key全局加“今日”；当前KvkTask又没有独立CustomTaskText列，落地需明确每日专用作用范围，尚未做实现。

下面每语列出实际改前与A草稿改后；宿主行只是待讨论候选，不能无条件写到仍含累计档的整页。混合页可选最后一行备用描述。{0}/{1}原样保留，16语占位符核验通过；翻译均为草稿，未声称经过母语或实机字宽验收。

'''
for lang in copy:
 text+='## '+lang+'\n\n| 项 | 改前（!5466） | 改后草稿 |\n|---|---|---|\n'
 for r in records:
  if r['language']!=lang:continue
  before=r['before'] if isinstance(r['before'],str) else '航海：'+r['before']['航海']+'；黑五：'+r['before']['黑五']
  text+='| '+r['target']+' | '+before.replace('|','／')+' | '+r['after_draft'].replace('|','／')+' |\n'
 text+='\n'
(HERE/'每日文案草稿_16语对照.md').write_text(text,encoding='utf-8')
print(json.dumps({'languages':len(copy),'records':len(records),'placeholder_check':'pass','status':'draft only','report':str(HERE/'每日文案草稿_16语对照.md')},ensure_ascii=False))
