from pathlib import Path
import csv,io,json,hashlib,subprocess,sys,datetime
WT=Path(r'D:\X3Worktrees\bf-wave2-audit-20261103');OUT=Path(__file__).parent
assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current'],text=True).strip()=='feature/bf-flashsale-3733-df11-20261103'
scan=json.loads((OUT/'四分支建号预查.json').read_text(encoding='utf-8'))
assert all(not hits for ref in scan['result'].values() for hits in ref['collisions'].values())
TABLES={};PLAN={};ADDS={};CHANGES={}
def load(name):
 if name not in TABLES:
  p=WT/'gdconfig/tsv'/name;raw=p.read_bytes();lines=raw.decode('utf-8-sig').splitlines(keepends=True);rd=csv.reader(lines,delimiter='\t');rows=[];spans=[];last=0
  for row in rd:rows.append(row);spans.append((last,rd.line_num));last=rd.line_num
  TABLES[name]=(p,raw,lines,rows,spans);PLAN[name]={'sha256_before':hashlib.sha256(raw).hexdigest(),'new_rows':[],'changed_rows':[]}
 return TABLES[name]
def byid(name):
 _,_,_,rows,_=load(name);return {r[0]:(r,dict(zip(rows[5],r))) for r in rows[6:] if r}
def clone(name,old,new,values):
 _,_,_,rows,_=load(name);r,d=byid(name)[str(old)];assert str(new) not in byid(name);n=list(r);n[0]=str(new)
 for k,v in values.items():n[rows[5].index(k)]=str(v)
 ADDS.setdefault(name,[]).append(n);PLAN[name]['new_rows'].append({'from':str(old),'to':str(new),'changed_fields':values});return dict(zip(rows[5],n))
def modify(name,id,values):
 _,_,_,rows,_=load(name);r,d=byid(name)[str(id)];n=list(r)
 for k,v in values.items():n[rows[5].index(k)]=str(v)
 CHANGES.setdefault(name,{})[str(id)]=n;PLAN[name]['changed_rows'].append({'id':str(id),'old':{k:d[k] for k in values},'new':values})
clone('ActvOnline__ActvOnline.tsv',101045,101049,{'列1':'26黑五节-限时抢购；克隆万圣8208；由iGame手动控制总窗','ContentID':'8210','ActvIcon':'DK_img_Activity_bf_icon_6','ActvImg':'DK_img_Activity_bf_bg_3','TopResource':'1242','GroupId':'168'})
clone('ActvFlashSale__ActvFlashSale.tsv',8208,8210,{'PackGroup':'82101','备注':'26黑五限时抢购；万圣8208原值克隆，UTC 2/10/18各2小时，每场每档限1，阶段3/6/10；总窗由iGame控制'})
sh=byid('ActvFlashSale__ActvFlashSalePack.tsv');source_shelves=[d for r,d in sh.values() if d['Group']=='82081'];source_shelves.sort(key=lambda d:int(d['Id']))
assert len(source_shelves)==9
packmap={};rewardmap={};rowmap={};nextseq=16133000
_,_,_,rewrows,_=load('Reward__Reward.tsv');rheader=rewrows[5];allrew=[dict(zip(rheader,r)) for r in rewrows[6:] if r]
for idx,shelf in enumerate(source_shelves):
 old=shelf['PackId'];new=str(211200+idx);packmap[old]=new;rewardmap[old]=new
 clone('ActvFlashSale__ActvFlashSalePack.tsv',shelf['Id'],int(shelf['Id'])+200,{'Group':'82101','PackId':new,'备注':'26黑五抢购 克隆'+shelf['Id']})
 _,source_pack=byid('Pack__Pack.tsv')[old]
 name=source_pack['Name'].replace('万圣夜','黑五')
 clone('Pack__Pack.tsv',old,new,{'列1':'26黑五限时抢购-克隆'+old,'Content':new,'Name':name})
 for r in [r for r in allrew if r['RewardID']==source_pack['Content']]:
  vals={'RewardID':new,'DisplayOrder':str(nextseq)}
  if r['ItemID']=='1234':vals.update(ItemID='1242',列1='黑五钥匙（万圣夜钥匙等量换皮）')
  clone('Reward__Reward.tsv',r['ID'],nextseq,vals);rowmap[r['ID']]=str(nextseq);nextseq+=1
assert nextseq==16133025
cash=[packmap[s['PackId']] for s in source_shelves if s['PriceType']=='1'];assert len(cash)==8
for aid in range(100652,100657):
 _,a=byid('ActvOnline__ActvOnline.tsv')[str(aid)];existing=a['RechargePointPackWhitelist'].split('|');assert all(x not in existing for x in cash)
 modify('ActvOnline__ActvOnline.tsv',aid,{'RechargePointPackWhitelist':'|'.join(existing+cash)})
# Existing text aliases must be split on |. Reuse all 16 translations, only two themed key-pack names differ.
textname='i18n/Text__Text.tsv';_,_,_,tr,_=load(textname);aliases={k:r for r in tr if r for k in r[0].split('|')}
newtext=[]
def textcopy(oldkey,newkey,values=None):
 assert oldkey in aliases and newkey not in aliases
 r=list(aliases[oldkey][:19]);r[0]=newkey;r[2]=''
 if values is not None:r[1]='AI';r[3:19]=values
 assert len(r)==19 and all(r[3:19]);newtext.append(r);ADDS.setdefault(textname,[]).append(r);PLAN[textname]['new_rows'].append({'from':oldkey,'to':newkey,'changed_languages':values is not None})
textcopy('TXT_ActvOnline_ActvName_101045','TXT_ActvOnline_ActvName_101049')
textcopy('TXT_ActvOnline_ActvDesc_101045','TXT_ActvOnline_ActvDesc_101049')
blackkey=next(r for r in tr if len(r)>18 and r[3]=='黑五钥匙礼包')
lux=['黑五钥匙豪礼','Black Friday Key Luxury Pack','Paquete de Lujo de Llaves del Black Friday','Pack de luxe de clés du Black Friday','Paket Mewah Kunci Black Friday','Black-Friday-Schlüssel-Luxuspaket','블랙 프라이데이 열쇠 호화 패키지','黑五鑰匙豪禮','Роскошный набор ключей Чёрной пятницы','Розкішний набір ключів Чорної п’ятниці','ブラックフライデー鍵豪華パック','Pacchetto lusso chiavi Black Friday','Luksusowy pakiet kluczy Black Friday','Pacote de Luxo de Chaves da Black Friday','Kara Cuma Anahtar Lüks Paketi','แพ็กกุญแจสุดหรูแบล็กฟรายเดย์']
for old,new in packmap.items():
 vals=blackkey[3:19] if old=='211155' else lux if old=='211158' else None
 textcopy('TXT_Pack_Name_'+old,'TXT_Pack_Name_'+new,vals)
# Materialize only targeted logical rows; preserve every other original physical byte.
for name,(p,raw,lines,rows,spans) in TABLES.items():
 if not ADDS.get(name) and not CHANGES.get(name):continue
 changes=CHANGES.get(name,{})
 def encode(r):
  buf=io.StringIO(newline='');csv.writer(buf,delimiter='\t',lineterminator='\n').writerow(r);return buf.getvalue()
 chunks=[]
 for i,(r,(a,b)) in enumerate(zip(rows,spans)):
  chunks.append(encode(changes[r[0]]) if i>=6 and r and r[0] in changes else ''.join(lines[a:b]))
 text=''.join(chunks)
 if not text.endswith('\n'):text+='\n'
 text+=''.join(encode(r) for r in ADDS.get(name,[]))
 target=text.encode('utf-8');assert p.read_bytes()==raw
 if '--apply' in sys.argv:p.write_bytes(target)
 PLAN[name]['sha256_after']=hashlib.sha256(target).hexdigest()
plan={'at':datetime.datetime.now().astimezone().isoformat(),'branch':'feature/bf-flashsale-3733-df11-20261103','base':subprocess.check_output(['git','-C',str(WT),'rev-parse','HEAD'],text=True).strip(),'tables':PLAN,'packmap':packmap,'reward_group_map':rewardmap,'reward_row_map':rowmap,'cash_whitelist_additions':cash,'stage_unchanged':{'thresholds':[3,6,10],'reward_groups':[302,2022,100],'diamonds':[20,100,500]},'applied':'--apply' in sys.argv}
(OUT/('apply_plan.json' if '--apply' in sys.argv else 'dry_run_plan.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'applied':plan['applied'],'files':list(PLAN),'new_counts':{k:len(v['new_rows']) for k,v in PLAN.items()},'packmap':packmap,'reward_rows':len(rowmap)},ensure_ascii=False))
