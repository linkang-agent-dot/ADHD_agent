"""User-authorized two-symbol swap; byte-preserving TSV edits, no UI/code changes."""
from pathlib import Path
from fractions import Fraction as F
import csv,io,json,hashlib,subprocess,sys,datetime
R=Path(__file__).resolve().parents[1];O=R/'随机养成箱与船只技能_用户调整';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='7b9ae802ab0faf25ede8147715f56a0000836746'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
assert git('branch','--show-current').decode().strip()=='feature/bf-slot-v1-df-20261105' and git('rev-parse','HEAD').decode().strip()==BASE and not git('status','--porcelain').strip()
paths={'Item':'gdconfig/tsv/Item__Item.tsv','Reward':'gdconfig/tsv/Reward__Reward.tsv','Slot':'gdconfig/tsv/ActvSlotMachine__ActvSlotMachine.tsv','Text':'gdconfig/tsv/i18n/Text__Text.tsv'}
raw={k:(W/v).read_bytes() for k,v in paths.items()};assert all(b'\r\n' not in b and not b.startswith(b'\xef\xbb\xbf') for b in raw.values())
headers={k:list(csv.reader(io.StringIO(v.decode()),delimiter='\t'))[5] for k,v in raw.items() if k!='Text'}
def cellrow(k,iid,b=None):
 lines=(b or raw[k]).decode().splitlines();hits=[x.split('\t') for x in lines if x.startswith(str(iid)+'\t')];assert len(hits)==1,(k,iid,len(hits));return dict(zip(headers[k],hits[0]))
def change(k,iid,fields,b):
 ls=b.split(b'\n');hit=[i for i,x in enumerate(ls) if x.startswith((str(iid)+'\t').encode())];assert len(hit)==1
 i=hit[0];cs=ls[i].decode().split('\t');assert len(cs)==len(headers[k])
 for name,(old,new) in fields.items():
  pos=headers[k].index(name);assert cs[pos]==str(old),(iid,name,cs[pos],old);cs[pos]=str(new)
 ls[i]='\t'.join(cs).encode();return b'\n'.join(ls)
def add(k,values,b):
 assert not any(x.startswith((str(values['ID'])+'\t').encode()) for x in b.split(b'\n'))
 cs=['']*len(headers[k])
 for name,value in values.items():cs[headers[k].index(name)]=str(value)
 assert not any('\t' in x or '\n' in x or '\r' in x for x in cs)
 return b.rstrip(b'\n')+b'\n'+'\t'.join(cs).encode()+b'\n'
collision=[]
for ref in ['HEAD','origin/dev_festival','origin/dev','origin/master']:
 sha=git('rev-parse',ref).decode().strip();checks={}
 for k,ids in [('Item',['3791005']),('Reward',[str(37970201+i) for i in range(6)])]:
  b=git('show',sha+':'+paths[k]);assert all(not any(x.startswith((iid+'\t').encode()) for x in b.split(b'\n')) for iid in ids),(ref,k)
  if k=='Reward':assert not any(len(x.split(b'\t'))>1 and x.split(b'\t')[1]==b'379702' for x in b.split(b'\n'))
  checks[k]=ids
 collision.append({'ref':ref,'sha':sha,'unused_ids':checks,'unused_reward_group':379702})
assert cellrow('Item',55015)['Name']=='同舟共济碎片' and cellrow('Item',55015)['DK_Icon']=='DK_img_cm_ship_skill_14_1'
new={k:v for k,v in raw.items()};edits=[]
old_symbols='3791003,19003,11004,3791002,52003,3791001';symbols='3791003,55015,3791005,3791002,52003,3791001'
new['Slot']=change('Slot',103791,{'SymbolItems':(old_symbols,symbols)},new['Slot'])
for iid,old_item,new_item,old_num,new_num in [(98503594,19003,55015,1,2),(98503595,19003,55015,3,6),(98503596,11004,3791005,1,1),(98503597,11004,3791005,2,2)]:
 old=cellrow('Reward',iid);new['Reward']=change('Reward',iid,{'ItemID':(old_item,new_item),'MinNum':(old_num,new_num)},new['Reward']);edits.append({'row':iid,'RewardID':old['RewardID'],'old_item':old_item,'new_item':new_item,'old_quantity':old_num,'new_quantity':new_num})
description='使用后随机获得一种奖励：通用加速、船只改装材料、英雄养成材料或海妖驯养经验。可查看宝箱内容了解详情。'
item={'ID':3791005,'Name':'星璃养成资源箱','Desc':description,'Type':20,'UseType':3,'UseEffect':2,'UseParameter':379702,'ObtainID':965207,'IsDelete':0,'DK_Icon':'DK_icon_item_bf_celeste_growthbox','DK_Background':'DK_Bg_CM_Item4','Order':999}
new['Item']=add('Item',item,new['Item'])
# USD accounting: same-v1 anchors for existing materials; 55015 is user's $1/fragment, not a diamond-shop estimate.
pool=[(52003,1,100,F(10)),(19003,1,2900,F(2)),(55101,1,2000,F(6,5)),(55100,2,1600,F(3,5)),(1142,20000,1400,F(3,50000)),(11004,1,2000,F(8,5))]
contents=[]
for n,(iid,qty,weight,usd) in enumerate(pool):
 reward={'ID':37970201+n,'RewardID':379702,'ItemType':1,'ItemID':iid,'MinNum':qty,'DropType':2,'DropPara':weight,'DisplayOrder':n+1,'列2':'星璃随机养成资源箱；四条养成线，随机一项；美元标尺守原加速盘'}
 new['Reward']=add('Reward',reward,new['Reward']);contents.append({'reward_row':reward['ID'],'item_id':iid,'name':cellrow('Item',iid)['Name'],'quantity':qty,'weight':weight,'probability':float(F(weight,10000)),'unit_USD':float(usd),'outcome_USD':float(usd*qty)})
assert sum(x[2] for x in pool)==10000
mean=sum(F(weight,10000)*qty*usd for iid,qty,weight,usd in pool);var=sum(F(weight,10000)*(qty*usd)**2 for iid,qty,weight,usd in pool)-mean**2;assert mean==F(8,5)
names=['星璃养成资源箱','Celeste Growth Chest','Cofre de mejora de Celeste','Coffre de progression de Céleste','Peti Pengembangan Xingli','Celestes Entwicklungstruhe','성리 성장 자원 상자','星璃養成資源箱','Сундук развития Селесты','Скриня розвитку Селести','セレステの育成資源箱','Forziere di sviluppo di Celeste','Skrzynia rozwoju Celeste','Baú de aprimoramento de Celeste','Celeste Gelişim Sandığı','หีบทรัพยากรพัฒนาเซเลสต์']
descs=[description,'Use to receive one random reward: general speedups, ship refit materials, hero growth materials, or Siren training EXP. View chest contents for details.','Úsalo para recibir una recompensa aleatoria: aceleradores generales, materiales de remodelación naval, materiales de mejora de héroes o EXP de entrenamiento de sirenas. Consulta el contenido del cofre.','Utilisez-le pour obtenir une récompense aléatoire : accélérations générales, matériaux de réaménagement naval, matériaux de progression des héros ou EXP de dressage de sirène. Consultez le contenu du coffre.','Gunakan untuk memperoleh satu hadiah acak: percepatan umum, material modifikasi kapal, material pengembangan hero, atau EXP pelatihan Siren. Lihat isi peti untuk detail.','Gewährt eine zufällige Belohnung: allgemeine Beschleuniger, Schiffsumbaumaterialien, Heldenentwicklungsmaterialien oder Sirenen-Trainings-EP. Details stehen im Truheninhalt.','사용하면 범용 가속, 함선 개조 재료, 영웅 성장 재료, 세이렌 훈련 경험치 중 하나를 무작위로 획득합니다. 자세한 내용은 상자 내용물을 확인하세요.','使用後隨機獲得一種獎勵：通用加速、船隻改裝材料、英雄養成材料或海妖馴養經驗。可查看寶箱內容了解詳情。','При использовании даёт одну случайную награду: универсальные ускорения, материалы для переоборудования корабля, развития героев или опыт дрессировки сирен. Подробности указаны в содержимом сундука.','При використанні дає одну випадкову нагороду: універсальні прискорення, матеріали для переобладнання корабля, розвитку героїв або досвід дресирування сирен. Подробиці наведено у вмісті скрині.','使用すると、汎用加速、艦船改装素材、英雄育成素材、セイレーン訓練経験値のいずれか1種類をランダムで獲得します。詳細は宝箱の内容をご確認ください。','Usalo per ricevere una ricompensa casuale: accelerazioni generiche, materiali di modifica navale, materiali di sviluppo degli eroi o ESP di addestramento delle sirene. Consulta il contenuto del forziere.','Po użyciu otrzymasz jedną losową nagrodę: uniwersalne przyspieszenia, materiały do przebudowy statku, rozwoju bohaterów lub PD szkolenia syren. Szczegóły znajdziesz w zawartości skrzyni.','Use para receber uma recompensa aleatória: aceleradores gerais, materiais de reforma naval, materiais de aprimoramento de heróis ou EXP de treinamento de sereias. Veja o conteúdo do baú para detalhes.','Kullanıldığında genel hızlandırmalar, gemi tadilat malzemeleri, kahraman gelişim malzemeleri veya Siren eğitim deneyiminden birini rastgele verir. Ayrıntılar için sandık içeriğine bakın.','ใช้เพื่อรับรางวัลแบบสุ่มหนึ่งอย่าง ได้แก่ ตัวเร่งความเร็วทั่วไป วัสดุดัดแปลงเรือ วัสดุพัฒนาฮีโร่ หรือค่าประสบการณ์ฝึกไซเรน ดูรายละเอียดได้ในเนื้อหาหีบ']
text_keys=[]
for field,translations in [('Name',names),('Desc',descs)]:
 key=f'TXT_Item_{field}_3791005';assert len(translations)==16 and all(translations)
 assert key.encode() not in raw['Text'];cells=[key,'AI','']+translations+['']*8;assert len(cells)==27 and all('\t' not in x and '\n' not in x for x in cells)
 new['Text']=new['Text'].rstrip(b'\n')+b'\n'+'\t'.join(cells).encode()+b'\n';text_keys.append(key)
row_count={k:len(new[k].splitlines())-len(raw[k].splitlines()) for k in raw};assert row_count=={'Item':1,'Reward':6,'Slot':0,'Text':2}
for k in raw:
 assert new[k]!=raw[k]
 if k!='Text':assert list(csv.reader(io.StringIO(new[k].decode()),delimiter='\t'))[:6]==list(csv.reader(io.StringIO(raw[k].decode()),delimiter='\t'))[:6]
unchanged={'SymbolDKs':cellrow('Slot',103791)['SymbolDKs'],'stage_reward_rows':{i:cellrow('Reward',i) for i in [98503605,98503609]}}
for iid in unchanged['stage_reward_rows']:assert cellrow('Reward',iid,new['Reward'])==unchanged['stage_reward_rows'][iid]
assert cellrow('Slot',103791,new['Slot'])['SymbolDKs']==unchanged['SymbolDKs']
changes={k:{'path':paths[k],'before_sha256':hashlib.sha256(raw[k]).hexdigest(),'after_sha256':hashlib.sha256(new[k]).hexdigest(),'new_physical_lines':row_count[k]} for k in raw}
result={'at':datetime.datetime.now().astimezone().isoformat(),'base':BASE,'branch':git('branch','--show-current').decode().strip(),'user_decision':'第2位同舟共济55015，用户明确$1/片，不以钻价反推；原槽$2/$6→2/6片。第3位改四线随机资源箱并新图。','collision_checks':collision,'new_item':item,'symbol_items':list(map(int,symbols.split(','))),'reward_edits':edits,'box_contents':contents,'box_mean_USD':float(mean),'box_variance_USD2':float(var),'boat_unit_USD':1,'boat_two_three_quantities':[2,6],'old_two_three_budget_USD':[2,6],'whole_pool_mean_change_USD':0,'unchanged_scope':unchanged,'text_keys':text_keys,'changes':changes,'new_box_expiry':'无ItemLife/ItemLife2，不加入抽奖币回收；内容均永久养成物，无入场币/勋章/外显，活动后仍可开。','art_dependency':'ed在界面MR注册DK_icon_item_bf_celeste_growthbox，本窗不改client资源/代码；SymbolDKs第2/3位空串回落各自Item.DKIcon。','applied':'--apply' in sys.argv}
if '--apply' in sys.argv:
 for k in raw:
  assert (W/paths[k]).read_bytes()==raw[k];(O/'修改前').mkdir(exist_ok=True);(O/'修改前'/Path(paths[k]).name).write_bytes(raw[k]);(W/paths[k]).write_bytes(new[k]);assert hashlib.sha256((W/paths[k]).read_bytes()).hexdigest()==changes[k]['after_sha256']
(O/('配置落表证据.json' if '--apply' in sys.argv else '配置修改前计划.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'applied':result['applied'],'symbols':result['symbol_items'],'new_lines':row_count,'box_mean_USD':float(mean),'boat_quantities':[2,6],'changes':changes},ensure_ascii=False))
