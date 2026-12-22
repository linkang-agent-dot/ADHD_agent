"""Minimal review fixes: complete existing feature translations and cumulative whitelist."""
import csv,io,json,sys,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';sys.path.insert(0,str(R/'tools'))
from configure_numeric_v1 import Table,W
p=W/'gdconfig/tsv/i18n/Text__Text.tsv';raw=p.read_bytes();lines=raw.decode('utf-8-sig').splitlines(keepends=True);rows=[];records=[];reader=csv.reader(lines,delimiter='\t');last=0
for row in reader:rows.append(row);records.append(''.join(lines[last:reader.line_num]));last=reader.line_num
langs=rows[0][3:19]
daily_name=['每日收集任务','Daily Collection','Recolección diaria','Collecte quotidienne','Koleksi Harian','Tägliche Sammlung','일일 수집','每日收集任務','Ежедневный сбор','Щоденний збір','デイリー収集','Raccolta giornaliera','Codzienne zbieranie','Coleta diária','Günlük Koleksiyon','สะสมประจำวัน']
daily_desc=['每日收集指定图案，领取奖励。','Collect the required symbols each day to claim rewards.','Consigue los símbolos indicados cada día para recibir recompensas.','Collectez chaque jour les symboles requis pour recevoir des récompenses.','Kumpulkan simbol yang ditentukan setiap hari untuk mengklaim hadiah.','Sammle täglich die vorgegebenen Symbole, um Belohnungen zu erhalten.','매일 지정된 심볼을 모아 보상을 받으세요.','每日收集指定圖案，領取獎勵。','Ежедневно собирайте указанные символы, чтобы получать награды.','Щодня збирайте вказані символи, щоб отримувати нагороди.','毎日指定されたシンボルを集めて報酬を獲得しましょう。','Raccogli ogni giorno i simboli richiesti per ottenere ricompense.','Zbieraj codziennie wskazane symbole, aby odbierać nagrody.','Colete os símbolos indicados diariamente para resgatar recompensas.','Ödülleri almak için her gün belirtilen sembolleri topla.','สะสมสัญลักษณ์ที่กำหนดในแต่ละวันเพื่อรับรางวัล']
rank=['星璃老虎机积分榜','Celeste Slots Ranking','Clasificación de tragamonedas de Celeste','Classement des machines à sous de Celeste','Peringkat Slot Celeste','Celeste-Slot-Rangliste','셀레스트 슬롯 순위','星璃老虎機積分榜','Рейтинг слотов Селесты','Рейтинг слотів Селести','セレステのスロットランキング','Classifica delle slot di Celeste','Ranking slotów Celeste','Ranking de slots da Celeste','Celeste Slot Sıralaması','อันดับสล็อตเซเลสต์']
def reuse(cn):return next(r[3:19] for r in rows[4:] if len(r)>18 and r[3]==cn and all(r[3:19]))
rewards=reuse('排名奖励').copy();rewards[0]='排行奖励';rewards[7]='排行獎勵'
values={'TXT_ActvOnline_ActvName_103792':daily_name,'TXT_ActvOnline_ActvDesc_103792':daily_desc,'TXT_ActvOnline_ActvName_103793':reuse('兑换商店'),'TXT_RankCfg_RankName_103791':rank,'TXT_RankCfg_RankRewardTitle_103791':rewards}
for k,v in values.items():
 assert len(v)==16 and all(v),k
 matches=[i for i,r in enumerate(rows[4:],4) if r and r[0]==k];assert len(matches)==1,k
 i=matches[0];r=rows[i].copy();assert r[3]==v[0],(k,r[3],v[0]);r[3:19]=v
 out=io.StringIO();csv.writer(out,delimiter='\t',lineterminator='\n').writerow(r);records[i]=out.getvalue()
backup=E/'Text_before_review_fixes.tsv';assert not backup.exists();backup.write_bytes(raw);p.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+''.join(records).encode('utf-8'))
(E/'i18n_review_fixes.json').write_text(json.dumps({k:dict(zip(langs,v)) for k,v in values.items()},ensure_ascii=False,indent=2),encoding='utf-8')
# Every other Black Friday paid activity counts toward 100652's 902 task; add only owned paid SKUs.
p=W/'gdconfig/tsv/ActvOnline__ActvOnline.tsv';raw=p.read_bytes();t=Table(raw);wl=t.get('100652')['RechargePointPackWhitelist'].split('|');added=[]
for k in range(3791101,3791107):
 if str(k) not in wl:wl.append(str(k));added.append(k)
(E/'AO_before_whitelist_fix.tsv').write_bytes(raw);t.update('100652',RechargePointPackWhitelist='|'.join(wl));p.write_bytes(t.bytes())
(E/'review_fix_receipt.json').write_text(json.dumps({'i18n_keys':list(values),'languages':16,'cumulative_ao':100652,'added_paid_packs':added,'note':'Free pack3791100 excluded; existing whitelist preserved; no tavern/rank owner changes'},ensure_ascii=False,indent=2),encoding='utf-8')
print('Review fixes: 5 existing keys x16 languages, cumulative 100652 whitelist +6 paid packs')
