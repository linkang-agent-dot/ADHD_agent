from pathlib import Path
import subprocess,csv,io,json,re
P=Path(__file__).parent
R=r'C:\x3-project'
def git(*a):
 p=subprocess.run(['git','-C',R,*a],capture_output=True)
 if p.returncode not in (0,1):raise RuntimeError(p.stderr.decode('utf-8','replace'))
 return p.stdout.decode('utf-8-sig')
def table(ref,name):
 rows=list(csv.reader(io.StringIO(git('show',f'{ref}:gdconfig/tsv/{name}.tsv')),delimiter='\t'))
 h=next(r for r in rows if r and r[0].lower()=='id')
 return h,[r for r in rows if r and r[0].isdigit()]
out={}
for ref in ['origin/dev_festival','origin/dev','origin/master','origin/qa']:
 result={'sha':git('rev-parse',ref).strip()}
 raw=git('grep','-n','-E','(^|[\t|])(2097|2098)([\t|]|$)',ref,'--','gdconfig/tsv',':!gdconfig/tsv/i18n')
 (P/(ref.split('/')[-1]+'_2097_2098_grep.txt')).write_text(raw,encoding='utf-8')
 hits=[]
 for line in raw.splitlines():
  prefix,body=line.split(':',3)[:3],line.split(':',3)[-1]
  fields=body.split('\t')
  if fields and fields[0].isdigit():hits.append({'path':prefix[1],'line':prefix[2],'id':fields[0],'matches':[i for i,v in enumerate(fields) if re.search(r'(^|\|)(2097|2098)($|\|)',v)]})
 result['numeric_grep_hits']=hits
 result['rows']={}
 queries=[('ActvOnline__ActvOnline','ID',{'105609'}),('ActvVisitPack__ActvVisitPack','ID',{'5610'}),('ActvVisitPack__ActvVisitPackReward','ID',{'157','158','159','160'}),('Reward__Reward','RewardID',{'2097','2098','10560901','10560902'}),('Item__Item','ID',{'3791001'})]
 for name,key,ids in queries:
  h,rs=table(ref,name); idx=next(i for i,k in enumerate(h) if k.lower()==key.lower())
  result['rows'][name]=[{k:v for k,v in zip(h,r) if k and not k.startswith('列') and v} for r in rs if r[idx] in ids]
  if name=='Reward__Reward':
   result['candidate_seq_free']=not any(r[0] in {'10560901','10560902'} for r in rs)
  if name=='ActvVisitPack__ActvVisitPack':
   st=h.index('StageReward'); result['stage10_users']=[r[0] for r in rs if r[st]=='10']
 out[ref]=result
(P/'config_precheck.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for ref,d in out.items():
 print(ref,d['sha'],'seqfree',d['candidate_seq_free'],'stage10',d['stage10_users'])
 print('GREP',json.dumps(d['numeric_grep_hits'],ensure_ascii=False))
 print('ROWS',json.dumps(d['rows'],ensure_ascii=False))
