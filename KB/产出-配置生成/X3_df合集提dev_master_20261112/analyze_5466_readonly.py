import csv,io,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=r'C:\x3-project'
inv=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
mrs={m['iid']:m for m in inv['mrs']}
refs={'base':mrs[5466]['base'],'head':mrs[5466]['merge_commit_sha'],**inv['tips']}
refs.update({str(k):mrs[k]['merge_commit_sha'] for k in (5350,5327,5450)})
def git(*args):
 p=subprocess.run(['git','-C',REPO,*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf-8',errors='replace'))
 return p.stdout.decode('utf-8-sig')
cache={}
def table(ref,path):
 key=(ref,path)
 if key not in cache:cache[key]=list(csv.reader(io.StringIO(git('show',refs.get(ref,ref)+':'+path)),delimiter='\t'))
 return cache[key]
def rows(ref,path,key,text=False):
 t=table(ref,path)
 return [r for r in t[4 if text else 6:] if r and (key in r[0].split('|') if text else key==r[0])]
def named(ref,path,key,text=False):
 t=table(ref,path);return [{'raw':r,'width':len(r),'values':dict(zip(t[5],r))} for r in rows(ref,path,key,text)]
cases={
 'gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv':['119','121','122','123'],
 'gdconfig/tsv/ActvOnline__ActvOnline.tsv':['103911','103912'],
 'gdconfig/tsv/i18n/Text__Text.tsv':['Text_FishingGame_EVENT_actv_fishing_target_title','TXT_Item_Desc_9201126','TXT_ActvOnline_ActvDesc_103912','TXT_Pack_Desc_4903086','TXT_Item_Name_9201126','TXT_ActvScoreTask_TaskDesc_9301']}
out={'refs':refs,'metadata':{},'cases':{},'commits':{}}
for n,r in refs.items():out['commits'][n]=git('log','-1','--format=%H %an %ai %s',r).strip()
for path,keys in cases.items():
 text='/i18n/' in path
 out['metadata'][path]={ref:{'headers':table(ref,path)[:4 if text else 6],'widths':sorted(set(map(len,table(ref,path))))} for ref in refs}
 out['cases'][path]={k:{ref:named(ref,path,k,text) for ref in refs} for k in keys}
out['source_changes']={}
for path in cases:
 a,b=table('base',path),table('head',path)
 if '/i18n/' in path:
  def mapping(t):return {k:r[1:] for r in t[4:] if r for k in r[0].split('|')}
 else:
  def mapping(t):return {r[0]:dict(zip(t[5],r)) for r in t[6:] if r}
 aa,bb=mapping(a),mapping(b)
 out['source_changes'][path]={k:{'base':aa.get(k),'head':bb.get(k)} for k in aa.keys()|bb.keys() if aa.get(k)!=bb.get(k)}
(HERE/'5466_threeway_full_rows.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for path,data in out['cases'].items():
 print(path)
 for k,rr in data.items():
  print('KEY',k)
  for ref in refs:
   values=rr[ref]
   if '/i18n/' in path:print(ref,[(r['raw'][0],r['raw'][1:4],r['width']) for r in values])
   else:print(ref,[r['values'] for r in values])
print('FULL_REPORT',HERE/'5466_threeway_full_rows.json')
