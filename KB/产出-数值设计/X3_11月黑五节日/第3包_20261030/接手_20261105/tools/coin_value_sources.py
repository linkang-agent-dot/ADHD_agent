"""Read frozen slot/reference configurations; no configuration writes."""
from pathlib import Path
import csv,io,subprocess,re,json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'单币价值_2041';O.mkdir(exist_ok=True)
REPO='C:/x3-project';SLOT='f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87';REF='114838bf63f053cd85c0c309568e237bb3b5aada';CACHE={};HASH={}
def tab(name,ref=REF):
 k=(ref,name)
 if k not in CACHE:
  raw=subprocess.check_output(['git','-C',REPO,'show',ref+':gdconfig/tsv/'+name+'.tsv']);a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));h=a[5];cols=[i for i,x in enumerate(h) if x and not re.fullmatch('列[0-9]+',x)];CACHE[k]={r[0]:{'_key':r[0],**{h[i]:r[i] if i<len(r) else '' for i in cols}} for r in a[6:] if r and r[0]};HASH[ref+':'+name]=hashlib.sha256(raw).hexdigest()
 return CACHE[k]
def rewards(g,ref=REF):return [r for r in tab('Reward__Reward',ref).values() if r['RewardID']==str(g)]
def main():
 ao=tab('ActvOnline__ActvOnline');names=[('ActvCrafting__ActvCrafting','15'),('ActvMarble__ActvMarble','86'),('ActvVoyage__ActvVoyage','28'),('ActvDigKeys__ActvDigKeys','85')];out={}
 for name,typ in names:
  tt=tab(name);rows=[]
  for aid,a in ao.items():
   if a.get('ActvType')==typ and a.get('ContentID') in tt and (typ!='15' or aid=='101047'):
    rows.append({'ao':a,'play':tt[a['ContentID']]})
  out[name]=rows
 (O/'参考玩法候选_只读.json').write_text(json.dumps({'ref':REF,'slot':SLOT,'tables':out,'source_sha256':HASH},ensure_ascii=False,indent=2),encoding='utf-8')
 for name,rows in out.items():
  print(name)
  for x in rows:print(x['ao']['ID'],x['ao']['ActvName'],x['ao']['ActvType'],x['ao']['ContentID'],{k:v for k,v in x['play'].items() if k in ['Consume','CostItem','LotteryItemID1','IslandGroup','RewardGroup','SlotRewardGroup']})
if __name__=='__main__':main()
