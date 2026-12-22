"""逐格双向守恒：目标最新内容 + 本MR相对共同祖先的增量。"""
from pathlib import Path
import csv,io,json,subprocess,re
ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
OURS='62bd3873673a7721a4cbadd34b90c85e40adbd2e'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
TARGET=git('rev-parse','MERGE_HEAD').decode().strip()
BASE=git('merge-base',OURS,TARGET).decode().strip()
def read(ref,path):
 if ref=='WORKTREE':raw=(ROOT/path).read_bytes()
 else:
  probe=subprocess.run(['git','-C',str(ROOT),'show',ref+':'+path],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
  if probe.returncode:return [],{}
  raw=probe.stdout
 rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t'))
 start=4 if path.endswith('i18n/Text__Text.tsv') else 6
 data={}
 for row in rows[start:]:
  if not row or not row[0]:continue
  vals=row[1:]
  while vals and vals[-1]=='':vals.pop()
  for key in row[0].split('|') if start==4 else [row[0]]:data[key]=vals
 return rows[:start],data
def merge_value(b,o,t,context,pack=False):
 if o==b:return t
 if t==b or o==t:return o
 if pack:
  decode=lambda x:set(re.findall(r'\d+',x or ''))
  return ('SET',(decode(t)-(decode(b)-decode(o)))|(decode(o)-decode(b)))
 raise AssertionError(('双方同格互斥，需明确裁决',context,b,o,t))
paths=set()
for ref in [OURS,TARGET]:paths.update(git('diff','--name-only',BASE,ref,'--','gdconfig/tsv').decode().splitlines())
results=[]
for path in sorted(paths):
 bh,b=read(BASE,path);oh,o=read(OURS,path);th,t=read(TARGET,path);mh,m=read('WORKTREE',path)
 maxrows=max(map(len,[bh,oh,th,mh]))
 for r in range(maxrows):
  rows=[h[r] if r<len(h) else [] for h in [bh,oh,th,mh]]
  for c in range(max(map(len,rows))):
   vals=[row[c] if c<len(row) else '' for row in rows]
   assert vals[3]==merge_value(*vals[:3],(path,'metadata',r,c)),(path,'metadata',r,c)
 fieldnames=mh[5] if len(mh)==6 else []
 for key in b.keys()|o.keys()|t.keys()|m.keys():
  bv,ov,tv,mv=[x.get(key) for x in [b,o,t,m]]
  if ov==bv:expected=tv
  elif tv==bv or ov==tv:expected=ov
  elif all(x is not None for x in [bv,ov,tv]):
   n=max(map(len,[bv,ov,tv]));expected=[]
   for c in range(n):
    cell=[v[c] if c<len(v) else '' for v in [bv,ov,tv]]
    pack=bool(fieldnames and c+1<len(fieldnames) and fieldnames[c+1]=='RechargePointPackWhitelist')
    expected.append(merge_value(*cell,(path,key,c+1),pack=pack))
  else:raise AssertionError(('双改新增/删除键',path,key,bv,ov,tv))
  if expected is None:assert mv is None,(path,key,'应删除而保留')
  else:
   assert mv is not None,(path,key,'丢行')
   for c in range(max(len(expected),len(mv))):
    ev=expected[c] if c<len(expected) else '';actual=mv[c] if c<len(mv) else ''
    if isinstance(ev,tuple):assert set(re.findall(r'\d+',actual))==ev[1],(path,key,c,'包集合不守恒')
    else:assert actual==ev,(path,key,c,ev,actual)
 results.append({'table':path,'base_keys':len(b),'our_keys':len(o),'target_keys':len(t),'merged_keys':len(m),'lost_keys_or_values':0})
owned=set(git('diff','--name-only',BASE,OURS).decode().splitlines())
actual=set(git('diff','--name-only',TARGET,'--').decode().splitlines())
assert actual<=owned,('非本案文件回退',sorted(actual-owned))
report={'passed':True,'base':BASE,'ours':OURS,'target':TARGET,'tables':results,'own_files_vs_target':sorted(actual),'both_sides_values_lost':0}
(HERE/'同步最新df_双向值级审计.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'passed':True,'tables':len(results),'base':BASE,'target':TARGET,'own_files':len(actual),'values_lost':0},ensure_ascii=False))
