"""Verify this package's borrowed Display -> Path -> git entity/meta without Unity/network."""
import csv,json,re,subprocess
from pathlib import Path
WT=Path(r'D:/X3Worktrees/xmas-pkg1-reuse-20261124-b');OUT=Path(__file__).resolve().parent.parent
BASE='5f4eef993dfd765b7b783d717d6e4fec2622b26a'
def git(*a,**kw):return subprocess.check_output(['git','-C',str(WT),*a],**kw)
def batch(paths):
 paths=list(dict.fromkeys(paths));raw=git('cat-file','--batch',input=''.join(BASE+':'+p+'\n' for p in paths).encode())
 result={};pos=0
 for p in paths:
  end=raw.index(b'\n',pos);header=raw[pos:end].decode();pos=end+1
  if header.endswith(' missing'):result[p]=None;continue
  size=int(header.rsplit(' ',1)[1]);result[p]=raw[pos:pos+size];pos+=size+1
 return result
rows=list(csv.DictReader((OUT/'待换圣诞图.csv').open(encoding='utf-8-sig')));dks={r['dk'] for r in rows}
pathfiles=[p for p in git('ls-tree','-r','--name-only',BASE,'--','client/Assets/Res/Config/DisplayKey/').decode().splitlines() if p.endswith('.asset') and '/iOS/' not in p]
paths={}
for fn,raw in batch(pathfiles).items():
 if raw:
  for m in re.finditer(r'^    - key: (.+?)\r?\n      objPath: (.*?)\r?$',raw.decode('utf-8-sig',errors='replace'),re.M):
   if m[1] in dks:paths[m[1]]={'registry':fn,'path':'client/'+m[2]}
display={}
for fn,raw in batch({r['registry'] for r in rows}).items():
 if raw:
  for m in re.finditer(r'^  - key: (.+?)\r?\n(.*?)(?=^  - key: |\Z)',raw.decode('utf-8-sig',errors='replace'),re.M|re.S):
   g=re.search(r'^    guid: (\w+)',m[2],re.M)
   if g:display['DK_'+m[1].strip()]=g[1]
entities=batch(p for x in paths.values() for p in [x['path'],x['path']+'.meta'])
result=[]
for dk in sorted(dks):
 p=paths.get(dk,{});entry={'dk':dk,**p,'display_guid':display.get(dk,'')}
 entity=entities.get(p.get('path',''));meta=entities.get(p.get('path','')+'.meta')
 mg=re.search(rb'^guid: (\w+)',meta,re.M) if meta else None
 entry.update(entity_in_git=entity is not None,meta_in_git=meta is not None,meta_guid=mg[1].decode() if mg else '',lfs_pointer=bool(entity and entity.startswith(b'version https://git-lfs')))
 entry['pass']=bool(p and entity is not None and mg and entry['display_guid']==entry['meta_guid'])
 result.append(entry)
data={'base':BASE,'count':len(result),'passed':sum(x['pass'] for x in result),'failed':[x for x in result if not x['pass']],'details':result,'boundary':'默认平台Display/Path/Git对象/元文件；未另验iOS覆写、LFS载荷、Unity加载或运行画面。'}
(OUT/'borrowed_assets.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k!='details'},ensure_ascii=False))
