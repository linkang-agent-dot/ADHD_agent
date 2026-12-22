"""Verify the exact seven logical rows and unchanged old groups on both branches."""
from pathlib import Path
import subprocess,io,csv,json,hashlib
P=Path(__file__).parent
def run(w,*args):return subprocess.check_output(['git','-C',str(w),*args])
def table(b):
 rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'))
 h=next(r for r in rows if r and r[0].lower()=='id')
 return h,{r[0]:r for r in rows if r and r[0].isdigit()}
proof=[]
for label in ['df','dev']:
 w=Path(fr'D:\X3Worktrees\visit105609-{label}-20261119')
 base=json.loads((P/'config_precheck.json').read_text(encoding='utf-8'))['origin/'+('dev_festival' if label=='df' else 'dev')]['sha']
 checks={}
 for name,ids,changes in [
 ('Reward__Reward',{'10560901','10560902'},None),
 ('ActvVisitPack__ActvVisitPack',{'5610'},('InvationReward','2098','10560902')),
 ('ActvVisitPack__ActvVisitPackReward',{'157','158','159','160'},('Reward','2097','10560901'))]:
  rel=f'gdconfig/tsv/{name}.tsv';before=run(w,'show',base+':'+rel);after=run(w,'show','HEAD:'+rel)
  h,old=table(before);h2,new=table(after);assert h==h2
  changed={k for k in set(old)|set(new) if old.get(k)!=new.get(k)};assert changed==ids,(name,changed)
  if changes:
   col,ov,nv=changes;ci=h.index(col)
   for k in ids:
    expected=old[k].copy();assert expected[ci]==ov;expected[ci]=nv;assert new[k]==expected
  else:
   assert len(new)==len(old)+2
   for key,num in [('10560901','8'),('10560902','1')]:
    row=new[key];assert row[h.index('RewardID')]==key and row[h.index('ItemID')]=='3791001' and row[h.index('MinNum')]==num
    assert row[h.index('ItemType')]=='1' and row[h.index('DropType')]=='1' and row[h.index('DropPara')]=='10000'
    assert row[h.index('DisplayOrder')]=='1'
   assert old['16151087']==new['16151087'] and old['16151088']==new['16151088']
  checks[rel]={'changed_ids':sorted(changed),'sha256':hashlib.sha256(after).hexdigest()}
 files=run(w,'diff','--name-only',base,'HEAD').decode().splitlines();assert set(files)==set(checks)
 log=Path(fr'D:\X3Export\visit105609-{label}-20261119\export.log').read_text(encoding='utf-8')
 signatures=['InputPath: '+str(w/'gdconfig/tsv'),'protoc 编译成功','generate localization bytes success.','MD5 values generated']
 assert all(s in log for s in signatures),[(s,s in log) for s in signatures]
 errors=[l for l in log.splitlines() if '[Table] ERROR' in l or l.startswith('Traceback (most recent call last):') or l.startswith('Exception:')]
 assert not errors,errors
 warnings=[l for l in log.splitlines() if 'WARNING' in l or '[Table] WARN' in l or 'warning:' in l]
 proof.append({'label':label,'worktree':str(w),'base':base,'commit':run(w,'rev-parse','HEAD').decode().strip(),'files':checks,'export_log':str(Path(fr'D:\X3Export\visit105609-{label}-20261119\export.log')),'signatures':signatures,'error_count':0,'warning_count':len(warnings),'warning_samples':list(dict.fromkeys(warnings))[:8]})
# Newly changed logical rows must be byte-identical between branch commits.
wa=Path(r'D:\X3Worktrees\visit105609-df-20261119');wb=Path(r'D:\X3Worktrees\visit105609-dev-20261119')
for name,ids in [('Reward__Reward',{'10560901','10560902'}),('ActvVisitPack__ActvVisitPack',{'5610'}),('ActvVisitPack__ActvVisitPackReward',{'157','158','159','160'})]:
 _,a=table(run(wa,'show','HEAD:gdconfig/tsv/'+name+'.tsv'));_,b=table(run(wb,'show','HEAD:gdconfig/tsv/'+name+'.tsv'))
 assert all(a[k]==b[k] for k in ids)
(P/'config_verification.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
for x in proof:print(x['label'],x['commit'],'export signatures PASS; 0 errors;',x['warning_count'],'warnings; exact changed keys PASS')
