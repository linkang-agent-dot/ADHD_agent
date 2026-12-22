from pathlib import Path
import subprocess,csv,io,json,re
R=Path(__file__).parent;sha='f6c7136e730eebc837eb6152f41d4e798a064cd2'
def raw(path):return subprocess.check_output(['git','-C','C:/x3-project','show',sha+':'+path]).decode('utf-8-sig')
def read(path,ids,fields=None,contains=None):
 reader=csv.reader(io.StringIO(raw(path)),delimiter='\t');rows=[];last=0
 for row in reader:rows.append((last+1,row));last=reader.line_num
 hidx=next(i for i,(no,row)in enumerate(rows)if row and row[0].strip().lower()=='id');h=rows[hidx][1];out=[]
 for no,row in rows[hidx+1:]:
  if row and (row[0]in ids or (contains and any(contains in v for v in row))):
   d=dict(zip(h,row));out.append({'line':no,'values':{k:v for k,v in d.items()if (not fields or k in fields) and v}})
 return {'path':path,'rows':out}
out={}
for path,ids,fields in [('gdconfig/tsv/Pack__Pack.tsv',['4903076','4903120','4903121','4903122'],['ID','Name','Rewards','Reward','RewardID','RewardId','Price','Tag','ColdTime','Group','Limit','LimitNum','PackageID']),('gdconfig/tsv/ActvFishingGameCfg__ActvFishingGameCfg.tsv',['21219100'],None),('gdconfig/tsv/ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv',[],None)]:
 d=read(path,ids,fields,contains='PIGGY' if not ids else None);out[path]=d;print(json.dumps(d,ensure_ascii=False)[:4400])
files=subprocess.check_output(['git','-C','C:/x3-project','ls-tree','-r','--name-only',sha,'gdconfig/tsv/']).decode('utf-8').splitlines();text=[p for p in files if Path(p).name.startswith('Text__')];print('TEXT',text)
for p in text:
 matches=[{'line':i,'text':s}for i,s in enumerate(raw(p).splitlines(),1) if any(k in s for k in ['Text_FishingGame_EVENT_fishing_piggy_bank_desc','Text_FishingGame_IAP_fishing_piggy_bank_pkg','Text_FishingGame_EVENT_monopoly_piggy_bank_tips'])];out[p]={'matches':matches};print(json.dumps(matches,ensure_ascii=False)[:3000])
(R/'business-source.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
