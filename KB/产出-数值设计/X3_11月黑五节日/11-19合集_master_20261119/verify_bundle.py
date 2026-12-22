"""Verify exact source rows and asset bytes on the new master bundle, not whole-file copies."""
from pathlib import Path
import csv,io,json,hashlib,subprocess,sys
P=Path(__file__).parent;R=r'C:\x3-project';W=Path(r'D:\X3Worktrees\bf-bundle-master-20261119')
BASE='977a5d3e0467945a7cd3747fda7c08a9260cce72'
PNG='client/Assets/Res/UI/Spirits/Skin/img_heros_card_skin_title_supreme_adina.png';SHA='da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950'
VISIT='6ce6c2748d6e18bf359a85f6a2ce87ea2e345367';DAILY='242bbea2508f783f372ed4ea2e9945547ce3d522'
def git(repo,*a):return subprocess.check_output(['git','-C',str(repo),*a])
def parse(b):
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));h=next(r for r in rs if r and r[0].lower()=='id')
 return h,{r[0]:r for r in rs if r and r[0].isdigit()}
def flat(b):
 d={}
 for r in csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'):
  if not r:continue
  for k in r[0].split('|'):d.setdefault(k,[]).append(r[1:])
 return d
assert git(W,'branch','--show-current').decode().strip()=='fix/bf-bundle-master-20261119'
committed='--committed' in sys.argv
head=git(W,'rev-parse','HEAD').decode().strip();assert (git(W,'rev-parse','HEAD^').decode().strip() if committed else head)==BASE
def current(path):return git(W,'show','HEAD:'+path) if committed else (W/path).read_bytes()
plan={
 'ActvVisitPack__ActvVisitPack':({'5610'},VISIT),
 'ActvVisitPack__ActvVisitPackReward':({'157','158','159','160'},VISIT),
 'ActvOnline__ActvOnline':({'103017'},DAILY),
 'ActvPack__ActvPack':({'3013'},DAILY),
 'Pack__Pack':({str(n) for n in range(800060,800065)},DAILY),
 'Reward__Reward':({str(n) for n in range(10301701,10301706)}|{'10560901','10560902'},None)}
records={}
for name,(ids,source) in plan.items():
 path=f'gdconfig/tsv/{name}.tsv';h,old=parse(git(W,'show',BASE+':'+path));hh,new=parse(current(path));assert h==hh
 changes={k for k in set(old)|set(new) if old.get(k)!=new.get(k)};assert changes==ids,(name,changes)
 for k in ids:
  src=source or (VISIT if k in {'10560901','10560902'} else DAILY)
  _,sr=parse(git(R,'show',src+':'+path));assert new[k]==sr[k],(name,k,'source mismatch')
 records[path]=sorted(changes)
 if name=='Reward__Reward':
  for g in ['2097','2098','40528','40628','40530','40630']:
   ci=h.index('RewardID');assert [r for r in old.values() if r[ci]==g]==[r for r in new.values() if r[ci]==g]
  for g,content in [('10560901',{'3791001':8}),('10560902',{'3791001':1}),('10301701',{'1057':10,'3791001':25,'1002':2500,'2022':25}),('10301702',{'3791001':125})]:
   rs=[r for r in new.values() if r[h.index('RewardID')]==g]
   assert {r[h.index('ItemID')]:int(r[h.index('MinNum')]) for r in rs}==content
   seq=sorted(int(r[0]) for r in rs);assert seq[-1]==seq[0]+len(seq)-1
   assert len({r[h.index('DisplayOrder')] for r in rs})==len(rs)
   assert all(r[h.index('ItemType')]=='1' and r[h.index('DropPara')]=='10000' for r in rs)
path='gdconfig/tsv/i18n/Text__Text.tsv';old=flat(git(W,'show',BASE+':'+path));new=flat(current(path));src=flat(git(R,'show',DAILY+':'+path))
assert old.keys()==new.keys();keys={f'TXT_Pack_Name_{n}' for n in range(800060,800065)};assert {k for k in old if old[k]!=new[k]}==keys
assert all(new[k]==src[k] and len(new[k])==1 and all(new[k][0][2:18]) for k in keys)
assert old['TXT_ActvOnline_ActvName_103017']==new['TXT_ActvOnline_ActvName_103017']
records[path]=sorted(keys)
assert hashlib.sha256((W/PNG).read_bytes()).hexdigest()==SHA
meta=git(W,'show',BASE+':'+PNG+'.meta');assert (W/(PNG+'.meta')).read_bytes()==meta and b'guid: af0828c8acea41ccad32e3cbee2c76a0' in meta
expected=set(records)|{PNG};actual=set(git(W,'diff','--name-only',BASE,*(['HEAD'] if committed else [])).decode().splitlines());assert actual==expected,(actual,expected)
out={'master_base':BASE,'commit':head if committed else None,'source_asset_commit':'e72133eba54ac5abba867689e20a010dd5cc77df','source_visit_commit':VISIT,'source_daily_commit':DAILY,'worktree':str(W),'files':records,'asset':PNG,'approved_sha256':SHA,'meta_unchanged':True,'guid':'af0828c8acea41ccad32e3cbee2c76a0','old_groups_unchanged':True,'text_other_aliases_and_duplicate_values_unchanged':True}
if committed:
 assert not git(W,'status','--porcelain').decode().strip()
 logpath=Path(r'D:\X3Export\bf-bundle-master-20261119\export.log');log=logpath.read_text(encoding='utf-8')
 signatures=['InputPath: '+str(W/'gdconfig/tsv'),'protoc 编译成功','generate localization bytes success.','MD5 values generated'];assert all(s in log for s in signatures)
 errors=[l for l in log.splitlines() if '[Table] ERROR' in l or l.startswith('Traceback (most recent call last):') or l.startswith('Exception:')];assert not errors,errors
 warnings=[l for l in log.splitlines() if 'warning:' in l or '[Table] WARN' in l or 'WARNING' in l]
 out.update(export_log=str(logpath),error_count=0,warning_count=len(warnings),warning_non_proto=[l for l in warnings if 'Import CustomMessage.proto is unused.' not in l],signatures=signatures,worktree_clean=True)
(P/('verification.json' if committed else 'prepare_verification.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('BUNDLE VERIFIED',json.dumps({'committed':committed,'head':out['commit'],'files':len(expected),'row_sources_exact':True,'png_sha256':SHA,'warning_count':out.get('warning_count')},ensure_ascii=False))
