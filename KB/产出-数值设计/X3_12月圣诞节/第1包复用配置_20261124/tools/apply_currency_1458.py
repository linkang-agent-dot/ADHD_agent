"""Isolate first-package coin grants; do not invent a missing final consumer AO.
All edits are ID substitutions in this package or append-only new definitions.
Old festival definitions, quantities, key SKU, and global recycle groups stay exact.
"""
from pathlib import Path
import argparse,csv,io,json,subprocess,re
P=Path(__file__).resolve().parent.parent
OUT=P/'currency_1458';OUT.mkdir(exist_ok=True)
WT=Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
BEFORE='d568ccd4f25c5bb8cdda97ec672b4e4f5d4a46ad'
COIN='9820070';ROUTES=['965269','965270']
parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
def git(*a):return subprocess.check_output(['git','-C',str(WT),*a])
assert git('branch','--show-current').decode().strip()=='feature/xmas-pkg1-reuse-df-20261124-b'
assert git('rev-parse','HEAD').decode().strip()==BEFORE
files={f.stem.split('__')[-1]:f for f in (WT/'gdconfig/tsv').glob('*.tsv')}
cache={};writes={};changes=[];newdefs=[]
def table(name):
    if name not in cache:
        raw=files[name].read_bytes();it=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t');h=[next(it)for _ in range(6)][5]
        cache[name]=(raw,h,{r[0]:r for r in it if r and r[0].isdigit()})
    return cache[name]
def value(name,rid,field):
    raw,h,rows=table(name);return rows[rid][h.index(field)]
def edit(name,rid,field,old,new):
    raw,h,rows=table(name);assert rows[rid][h.index(field)]==old,(name,rid,field)
    changes.append({'table':name,'id':rid,'field':field,'old':old,'new':new})
def clone(name,source,rid,overrides):
    raw,h,rows=table(name);assert rid not in rows
    row=rows[source].copy();row[0]=rid
    for k,v in overrides.items():row[h.index(k)]=v
    newdefs.append({'table':name,'source':source,'id':rid,'row':row})
    return row
# Allocation guarded against refreshed three primary refs and the other current Xmas MR.
for ref in ['HEAD','origin/dev_festival','origin/master','origin/dev','origin/dev_small_random_wheel']:
    for name,ids in [('Item',[COIN]),('ItemObtain',ROUTES)]:
        data=git('show',ref+':'+files[name].relative_to(WT).as_posix()).decode('utf-8-sig')
        it=csv.reader(io.StringIO(data,newline=''),delimiter='\t');[next(it)for _ in range(6)];have={r[0]for r in it if r and r[0].isdigit()}
        assert not set(ids)&have,(ref,name,ids)
coin_name='圣诞币'
coin_desc='圣诞节活动专用代币，可用于参与圣诞节活动。活动结束后，每枚剩余代币回收为1钻石。'
icon=value('Item','3791001','DK_Icon')
clone('Item','3791001',COIN,{'Name':coin_name,'Desc':coin_desc,'ObtainID':'|'.join(ROUTES)})
for rid,ao,title,sort in [(ROUTES[0],'10072148','圣诞预购','1006'),(ROUTES[1],'10072151','圣诞倒数日历','1005')]:
    clone('ItemObtain','965207',rid,{'备注':'26圣诞-圣诞币获取来源（独立，禁止跳黑五）','Value':ao,'ObtainIcon':icon,'ObtainName':title,'ObtainDesc':'通过活动获取','Sort':sort})
for rid in ['98600493','98600529','98600530']:edit('Reward',rid,'ItemID','3791001',COIN)
edit('ActvOnline','10072151','TopResource','3791001',COIN)
# Both choices for the future collection book must protect the existing black-gold balance.
# Neither first-package provider is a consumer of either old currency.
edit('ActvOnline','10072148','ItemRecycle','230015,82062012|3791001,2100','')
edit('ActvOnline','10072151','ItemRecycle','3791001,2100','')
# Do not map the new coin here before its consumer/recycle AO exists: otherwise the
# shared IsItemStillInUse check would immediately regard it as expired on pre-order claims.
edit('ActvOnline','10072148','ExpiredItemReplace','9820047,4,15921908|3791001,1,2100','9820047,4,15921908')
for name in {x['table']for x in changes+newdefs}:
    raw,h,rows=table(name);lines=raw.splitlines(keepends=True)
    for change in [x for x in changes if x['table']==name]:
        rid=change['id'];hits=[i for i,line in enumerate(lines)if line.startswith((rid+'\t').encode())];assert len(hits)==1
        i=hits[0];end=b'\r\n'if lines[i].endswith(b'\r\n')else b'\n';r=lines[i][:-len(end)].decode('utf-8').split('\t');j=h.index(change['field']);assert r[j]==change['old'];r[j]=change['new'];lines[i]='\t'.join(r).encode('utf-8')+end
    output=b''.join(lines);assert output.endswith(b'\n')
    for row in [x['row']for x in newdefs if x['table']==name]:output+='\t'.join(row).encode('utf-8')+b'\n'
    writes[files[name]]=output
# Six new localizable keys, each independently owned, with no old alias/status mutation.
text=WT/'gdconfig/tsv/i18n/Text__Text.tsv';raw=text.read_bytes();rs=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t'));langs=rs[0][3:19]
lookup={k:r for r in rs[3:]if r and r[0]for k in r[0].split('|')}
names=['圣诞币','Christmas Coin','Moneda de Navidad','Pièce de Noël','Koin Natal','Weihnachtsmünze','크리스마스 코인','聖誕幣','Рождественская монета','Різдвяна монета','クリスマスコイン','Moneta di Natale','Moneta bożonarodzeniowa','Moeda de Natal','Noel Parası','เหรียญคริสต์มาส']
descs=[coin_desc,'A token exclusive to Christmas events. Each remaining token is recycled into 1 diamond when the event ends.','Moneda exclusiva de los eventos de Navidad. Al terminar el evento, cada moneda restante se convierte en 1 diamante.',"Une monnaie réservée aux événements de Noël. À la fin de l'événement, chaque pièce restante est convertie en 1 diamant.",'Koin khusus event Natal. Setelah event berakhir, setiap koin yang tersisa dikonversi menjadi 1 berlian.','Eine exklusive Münze für Weihnachts-Events. Nach Eventende wird jede verbleibende Münze in 1 Diamanten umgewandelt.','크리스마스 이벤트 전용 코인입니다. 이벤트 종료 후 남은 코인 1개당 다이아 1개로 교환됩니다.','聖誕節活動專用代幣，可用於參與聖誕節活動。活動結束後，每枚剩餘代幣回收為1鑽石。','Особая монета для рождественских событий. После окончания события каждая оставшаяся монета обменивается на 1 алмаз.','Особлива монета для різдвяних подій. Після завершення події кожна монета, що залишилася, обмінюється на 1 діамант.','クリスマスイベント専用のコインです。イベント終了後、残ったコインは1枚につきダイヤ1個に変換されます。',"Moneta esclusiva degli eventi di Natale. Al termine dell'evento, ogni moneta rimasta viene convertita in 1 diamante.",'Moneta przeznaczona wyłącznie na wydarzenia bożonarodzeniowe. Po zakończeniu wydarzenia każda pozostała moneta zostanie wymieniona na 1 diament.','Moeda exclusiva dos eventos de Natal. Ao fim do evento, cada moeda restante é convertida em 1 diamante.','Noel etkinliklerine özel para. Etkinlik sona erdiğinde kalan her para 1 elmasa dönüştürülür.','เหรียญสำหรับกิจกรรมคริสต์มาสโดยเฉพาะ หลังจบกิจกรรม เหรียญที่เหลือแต่ละเหรียญจะถูกเปลี่ยนเป็นเพชร 1 เม็ด']
assert len(names)==len(descs)==16
entries=[('TXT_Item_Name_'+COIN,names),('TXT_Item_Desc_'+COIN,descs)]
generic=lookup['TXT_ItemObtain_ObtainDesc_965248'][3:19]
for rid,ao in zip(ROUTES,['10072148','10072151']):
    entries += [('TXT_ItemObtain_ObtainName_'+rid,lookup['TXT_ActvOnline_ActvName_'+ao][3:19]),('TXT_ItemObtain_ObtainDesc_'+rid,generic)]
assert raw.endswith(b'\n');output=raw
for key,values in entries:
    assert key not in lookup and len(values)==16 and all(values)
    s=io.StringIO(newline='');csv.writer(s,delimiter='\t',lineterminator='\n').writerow([key,'AI','',*values]);output+=s.getvalue().encode('utf-8')
writes[text]=output
report={'before':BEFORE,'coin_id':COIN,'obtain_ids':ROUTES,'changes':changes,'new_definitions':[{k:v for k,v in x.items()if k!='row'}for x in newdefs],'new_i18n_keys':[key for key,values in entries],'new_i18n_all_16_languages':True,'coin_icon':icon,'per_person_preorder':150,'per_person_sign':44,'only_these_sources_total':194,'final_consumer_ao':None,'end_recycle_status':'NOT CONFIGURED: consumer must be provided, never use grant provider as replacement','intended_compensation':'R2100 = actual diamond1002 x1 per coin; content unchanged','old_230015_status':'no owned consumer; remove incorrect provider recycling only, keep old collection book/shop/boxes unchanged; independent Xmas collection scope pending','key_sku_9812670_untouched':True,'applied':args.apply}
(OUT/'patch_plan.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
if args.apply:
    for file,output in writes.items():file.write_bytes(output)
    # Extend the package inventory; frozen earlier evidence remains a historical snapshot.
    manifest=P/'clone_manifest.json';m=json.loads(manifest.read_text(encoding='utf-8'))
    assert 'currency_1458'not in m
    for x in newdefs:
        m['tables'][x['table']]+=1;m['provenance'].append({'table':x['table'],'source':x['source'],'new':x['id']})
    m['currency']['3791001']=COIN
    m['nodes'].append(['Item','ID','3791001',COIN])
    m['currency_1458']={'coin_id':COIN,'obtain_ids':ROUTES,'report':'currency_1458/patch_plan.json','final_consumer_pending':True}
    manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({k:v for k,v in report.items()if k not in ['changes']},ensure_ascii=False,indent=2))
