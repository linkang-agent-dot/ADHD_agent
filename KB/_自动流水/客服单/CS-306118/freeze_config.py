import csv,subprocess,json,hashlib,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8');p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118');repo=r'C:\x3-project';ref='origin/master';hist='2d03ca2513221cc684ce009d3f5f4ef588ed0076';out=p/'evidence/config';out.mkdir(exist_ok=True)
names=['ActvOnline__ActvOnline.tsv','ActvMarble__ActvMarble.tsv','Shop__ShopGroupCfg.tsv','Shop__ShopCfg.tsv','Shop__ShopItemCfg.tsv','ActvExchange__ActvExchange.tsv','Reward__Reward.tsv','Item__Item.tsv','i18n/Text__Text.tsv']
def raw(ref,name):return subprocess.run(['git','-C',repo,'show',ref+':gdconfig/tsv/'+name],check=True,capture_output=True).stdout
mastersha=subprocess.run(['git','-C',repo,'rev-parse',ref],capture_output=True,check=True,text=True,encoding='utf-8').stdout.strip();manifest={'master_sha':mastersha,'historical_sha':hist,'files':[]}
for name in names:
 b=raw(ref,name);f=out/name.replace('/','__');f.write_bytes(b);manifest['files'].append({'path':str(f),'sha256':hashlib.sha256(b).hexdigest()})
def read(name,ref=None):
 import io
 b=raw(ref,name) if ref else (out/name.replace('/','__')).read_bytes();rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));idx=next(i for i,r in enumerate(rows) if r and r[0]=='ID');return [dict(zip(rows[idx],r)) for r in rows[idx+1:] if r and r[0].isdigit()]
shop=[x for x in read('Shop__ShopItemCfg.tsv') if x['ShopType'] in ['1721','1722']];old=[x for x in read('Shop__ShopItemCfg.tsv',hist) if x['ShopType'] in ['1721','1722']];print('shop_matches_history',shop==old);manifest['shop_matches_historical_master']=shop==old
for x in sorted(shop,key=lambda x:(x['ShopType'],-int(x['Sort']))):print('SHOP',{k:x[k] for k in ['ID','ShopType','ItemID','BuyNum','Price','ConsumeItem','BuyMax','Limit','IsOn']})
print('RECYCLE',[x for x in read('Reward__Reward.tsv') if x['ID'] in ['2072','2074']]);print('ACTIVITY',[x for x in read('ActvOnline__ActvOnline.tsv') if x['ID']=='101042'])
textrows=list(csv.reader((out/'i18n__Text__Text.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'));index={k:r for r in textrows[4:] if len(r)>4 for k in r[0].split('|')}
items={x['ID']:x for x in read('Item__Item.tsv')};ids=set(x['ItemID'] for x in shop)|{'1215','1218','1008'}
texts={}
for id in sorted(ids):
 key='TXT_Item_Name_'+id;r=index.get(key);texts[id]={'key':key,'cn':r[3] if r else None,'en':r[4] if r else None,'raw_name':items.get(id,{}).get('Name')};print('TEXT',id,texts[id])
(p/'evidence/shop_official.json').write_text(json.dumps({'shop':shop,'texts':texts,'manifest':manifest},ensure_ascii=False,indent=2),encoding='utf-8');(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
