"""Narrow reviewed 5466 fusion. Default dry run. Only --apply writes three TSVs.
Preserves untouched record bytes, target whitelist order, Text proof columns/padding.
Prerequisite: 5450/5350/5327 applied; 5442 task/reward/item already in target.
"""
import argparse,csv,io,json,subprocess
from pathlib import Path
BASE='dc286f520c892045653c6738c67c93c3f86fa29e'
HEAD='a757240a199037f2ad1a89150838725d840db41a'
ROOT=r'C:\x3-project'
T='gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv'
A='gdconfig/tsv/ActvOnline__ActvOnline.tsv'
X='gdconfig/tsv/i18n/Text__Text.tsv'
HOSTS=('100653','100654','100655','100656')
DAILY=('103911','103912')
NEWPACKS=['3791101','3791102','3791103','3791104','3791105','3791106','3791201','3791202']
def blob(ref,path):return subprocess.check_output(['git','-C',ROOT,'show',ref+':'+path])
def records(data):
 text=data.decode('utf-8-sig');lines=text.splitlines(keepends=True);reader=csv.reader(io.StringIO(text,newline=''),delimiter='\t');out=[];last=0
 for row in reader:
  end=reader.line_num;out.append((row,''.join(lines[last:end])));last=end
 assert last==len(lines)
 return out,b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b''
def encoded(row,oldraw):
 eol='\r\n' if oldraw.endswith('\r\n') else '\n'
 s=io.StringIO(newline='');csv.writer(s,delimiter='\t',lineterminator=eol).writerow(row);return s.getvalue()
def mapid(rr,start=6):
 out={}
 for i,(r,raw) in enumerate(rr[start:],start):
  if r and r[0]:assert r[0] not in out;out[r[0]]=i
 return out
def active(r):return tuple((r+['']*19)[1:19])
def textmap(rr):
 out={}
 for i,(r,raw) in enumerate(rr[4:],4):
  if not r:continue
  for k in r[0].split('|'):
   if k:out[k]=(i,r)
 return out
def plan(wt):
 changes=[];outputs={};source={}
 for p in (T,A,X):source[p]={r:records(blob(r,p))[0] for r in (BASE,HEAD)}
 # Reuse empty column 9, retain column 10 original comment and full row width.
 data=(wt/T).read_bytes();rr,bom=records(data);old=rr.copy();sr=source[T][HEAD];si=mapid(sr);ti=mapid(rr)
 assert len(rr[5][0])==11 and rr[5][0][:9]==sr[5][0][:9]
 assert rr[5][0][9] in ('','TaskNameFormat')
 for i in range(6):
  row,raw=rr[i];assert len(row)==11
  if row[9]!=sr[i][0][9]:
   nr=row.copy();nr[9]=sr[i][0][9];rr[i]=(nr,encoded(nr,raw));changes.append({'table':T,'metadata_record':i,'column':9,'old':row[9],'new':nr[9]})
 for k in ('119','121','122','123'):
  i=ti[k];r,raw=rr[i];s=sr[si[k]][0]
  assert r[:9]+r[10:]==s[:9]+s[10:],('unexpected target task business delta',k,r,s)
  assert r[9] in ('',s[9])
  if r[9]!=s[9]:
   nr=r.copy();nr[9]=s[9];rr[i]=(nr,encoded(nr,raw));changes.append({'table':T,'key':k,'field':'TaskNameFormat','old':r[9],'new':s[9]})
 assert all(len(r)==11 for r,raw in rr)
 outputs[T]=bom+''.join(raw for r,raw in rr).encode('utf-8')
 # Six AOs: 4 compass hosts + 2 daily subactivities. Merge set delta, preserve target order.
 data=(wt/A).read_bytes();rr,bom=records(data);ti=mapid(rr);headers=rr[5][0];sr=source[A][HEAD];si=mapid(sr);br=source[A][BASE];bi=mapid(br)
 ci=headers.index('RechargePointPackWhitelist');di=headers.index('ActvDesc')
 for k in HOSTS+DAILY:
  i=ti[k];r,raw=rr[i];s=sr[si[k]][0];b=br[bi[k]][0]
  wanted=s[ci].split('|');base=b[ci].split('|') if b[ci] else [];oldlist=r[ci].split('|') if r[ci] else []
  assert not(set(base)-set(wanted)),('unexpected source whitelist removal',k)
  added=[v for v in wanted if v not in base]
  if k in HOSTS:assert set(added)==set(NEWPACKS),(k,added)
  # Daily whitelist is already installed by 5442. Do not restore old empty whitelist.
  if k in DAILY:assert set(NEWPACKS)<=set(oldlist),(k,'5442 daily whitelist prerequisite absent')
  newlist=oldlist+[v for v in added if v not in oldlist]
  nr=r.copy();nr[ci]='|'.join(newlist)
  if k=='103912':nr[di]=s[di]
  if k=='103911':assert r[headers.index('ContentID')]=='3912' and r[di]==s[di]
  if nr!=r:
   rr[i]=(nr,encoded(nr,raw));changes.append({'table':A,'key':k,'fields':{headers[j]:{'old':r[j],'new':nr[j]} for j in range(len(headers)) if r[j]!=nr[j]}})
 outputs[A]=bom+''.join(raw for r,raw in rr).encode('utf-8')
 # Text: ignore terminal-empty-only source churn; expand pipe keys for analysis, retain
 # target proof/extra columns. Split a packed target row only when sibling values differ.
 data=(wt/X).read_bytes();rr,bom=records(data);tm=textmap(rr);bm=textmap(source[X][BASE]);hm=textmap(source[X][HEAD]);wanted={}
 for k,(_,s) in hm.items():
  b=bm.get(k)
  if b is not None and active(s)==active(b[1]):continue
  t=tm.get(k)
  if t is not None and active(t[1])==active(s):continue
  if t is not None and k!='TXT_ActvOnline_ActvDesc_103912':
   assert b is not None and active(t[1])==active(b[1]),('unreviewed Text conflict',k)
  wanted[k]=s
 # This task does not intentionally delete any Text key.
 assert set(bm)<=set(hm),('source deletes Text keys',set(bm)-set(hm))
 nr=[]
 for i,(r,raw) in enumerate(rr):
  if i<4 or not r or not any(k in wanted for k in r[0].split('|')):nr.append((r,raw));continue
  groups={}
  for k in r[0].split('|'):
   value=active(wanted[k]) if k in wanted else active(r)
   groups.setdefault(value,[]).append(k)
  for value,ks in groups.items():
   row=r.copy();row[0]='|'.join(ks);row[1:19]=list(value);nr.append((row,encoded(row,raw)))
   changes.append({'table':X,'keys':ks,'action':'update active columns1:19; retain target columns19+','old_active':list(active(r)),'new_active':list(value)})
 added={}
 for k,s in wanted.items():
  if k in tm:continue
  # Collect absent siblings by source record, once. Copy only these keys, never duplicate siblings.
  added.setdefault(hm[k][0],[]).append(k)
 for i,ks in sorted(added.items()):
  s,raw=source[X][HEAD][i];row=s.copy();row[0]='|'.join(k for k in s[0].split('|') if k in ks)
  nr.append((row,encoded(row,raw)));changes.append({'table':X,'keys':row[0].split('|'),'action':'add one packed source row'})
 newmap=textmap(nr)
 for k,(i,r) in tm.items():
  expect=active(wanted[k]) if k in wanted else active(r)
  assert active(newmap[k][1])==expect,('target Text loss',k)
 for k,s in wanted.items():assert active(newmap[k][1])==active(s)
 for k in ('119','121','122','123'):
  v=newmap['TXT_ActvKvkTask_TaskNameFormat_'+k][1][3:19];assert len(v)==16 and all(x.count('{0}')==1 for x in v)
 outputs[X]=bom+''.join(raw for r,raw in nr).encode('utf-8')
 return changes,outputs
def main():
 p=argparse.ArgumentParser();p.add_argument('--wt',required=True,type=Path);p.add_argument('--apply',action='store_true');p.add_argument('--report',type=Path);args=p.parse_args()
 changes,outputs=plan(args.wt)
 report={'mode':'apply' if args.apply else 'dry-run','wt':str(args.wt),'source_base':BASE,'source_head':HEAD,'changes':changes,'changed_files':[x for x,b in outputs.items() if b!=(args.wt/x).read_bytes()]}
 if args.apply:
  for path,data in outputs.items():
   if data!=(args.wt/path).read_bytes():(args.wt/path).write_bytes(data)
 if args.report:args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'mode':report['mode'],'change_count':len(changes),'files':report['changed_files'],'report':str(args.report)},ensure_ascii=False))
if __name__=='__main__':main()
