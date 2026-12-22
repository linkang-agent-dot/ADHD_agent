"""Validate approved reward structure, exact diff scope, aliases and full-export signatures."""
from pathlib import Path
import subprocess,csv,io,json
from fractions import Fraction as F
P=Path(__file__).parent;pre=json.loads((P/'precheck.json').read_text(encoding='utf-8'));manifest=json.loads((P/'change_manifest.json').read_text(encoding='utf-8'))
def raw(w,*a):return subprocess.check_output(['git','-C',str(w),*a])
def table(b):
 rs=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));h=next(r for r in rs if r and r[0].lower()=='id')
 return h,{r[0]:r for r in rs if r and r[0].isdigit()}
def flat(b):
 d={}
 for r in csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'):
  if not r:continue
  for key in r[0].split('|'):
   d.setdefault(key,[]).append(r[1:])
 return d
proof=[];packsids={str(n) for n in range(800060,800065)};keys={f'TXT_Pack_Name_{n}' for n in range(800060,800065)}
approved_files={'ActvOnline__ActvOnline':{'103017'},'ActvPack__ActvPack':{'3013'},'Pack__Pack':packsids,'Reward__Reward':{str(n) for n in range(10301701,10301706)}}
for label,ref in [('df','origin/dev_festival'),('dev','origin/dev')]:
 w=Path(fr'D:\X3Worktrees\w3-daily-slot-{label}-20261119');base=pre[ref]['base'];head=raw(w,'rev-parse','HEAD').decode().strip()
 assert raw(w,'branch','--show-current').decode().strip()==f'feature/w3-daily-slots-{label}-20261119'
 changed={};tables={}
 for name,ids in approved_files.items():
  path=f'gdconfig/tsv/{name}.tsv';h,old=table(raw(w,'show',base+':'+path));hh,new=table(raw(w,'show','HEAD:'+path));assert h==hh
  actual={k for k in set(old)|set(new) if old.get(k)!=new.get(k)};assert actual==ids,(name,actual)
  changed[path]=sorted(actual);tables[name]=(h,old,new)
  if name=='ActvOnline__ActvOnline':
   r=old['103017'].copy();r[1]='26黑五节-每日礼包(P3)-老虎机(同P1结构;11-30开期)';r[h.index('ActvImg')]=old['103015'][h.index('ActvImg')];assert new['103017']==r
  elif name=='ActvPack__ActvPack':
   r=old['3013'].copy();r[h.index('FinalReward')]='10301702';assert new['3013']==r
  elif name=='Pack__Pack':
   for day,pid in enumerate(range(800060,800065),1):
    key=str(pid);r=old[key].copy();r[2]=f'26黑五节-每日礼包(P3)-老虎机-第{day}日';r[h.index('Content')]='10301701';r[h.index('Name')]='黑五老虎机每日礼包';r[h.index('Tag')]='2300%';assert new[key]==r
    assert r[h.index('Price')]=='105' and r[h.index('BuyCount')]=='1'
  else:
   ri=h.index('RewardID');group=lambda g:[r for r in new.values() if r[ri]==g]
   daily=group('10301701');final=group('10301702');assert len(daily)==4 and len(final)==1
   assert {r[h.index('ItemID')]:int(r[h.index('MinNum')]) for r in daily}=={'1057':10,'3791001':25,'1002':2500,'2022':25}
   assert {r[h.index('ItemID')]:int(r[h.index('MinNum')]) for r in final}=={'3791001':125}
   for rs in [daily,final]:
    seq=sorted(int(r[0]) for r in rs);assert seq[-1]==seq[0]+len(seq)-1
    assert len({r[h.index('DisplayOrder')] for r in rs})==len(rs)
    assert all(r[h.index('ItemType')]=='1' and r[h.index('DropType')]=='1' and r[h.index('DropPara')]=='10000' and not r[h.index('MaxNum')] for r in rs)
   for g in ['40528','40628','40530','40630']:assert [r for r in old.values() if r[ri]==g]==group(g)
 path='gdconfig/tsv/i18n/Text__Text.tsv';old=flat(raw(w,'show',base+':'+path));new=flat(raw(w,'show','HEAD:'+path));assert old.keys()==new.keys()
 changedkeys={k for k in old if old[k]!=new[k]};assert changedkeys==keys,changedkeys
 for key in keys:assert len(new[key])==1 and new[key][0][2:18]==manifest['translations16']
 assert old['TXT_ActvOnline_ActvName_103017']==new['TXT_ActvOnline_ActvName_103017']
 paths=set(raw(w,'diff','--name-only',base,'HEAD').decode().splitlines());assert paths==set(changed)|{path}
 logpath=Path(fr'D:\X3Export\w3-daily-slot-{label}-20261119\export.log');log=logpath.read_text(encoding='utf-8')
 signatures=['InputPath: '+str(w/'gdconfig/tsv'),'protoc 编译成功','generate localization bytes success.','MD5 values generated']
 assert all(s in log for s in signatures),[(s,s in log) for s in signatures]
 errors=[x for x in log.splitlines() if '[Table] ERROR' in x or x.startswith('Traceback (most recent call last):') or x.startswith('Exception:')];assert not errors,errors
 warnings=[x for x in log.splitlines() if 'warning:' in x or '[Table] WARN' in x or 'WARNING' in x]
 proof.append({'label':label,'base':base,'commit':head,'worktree':str(w),'changed_rows':changed,'i18n_keys_changed':sorted(changedkeys),'i18n_other_keys_unchanged':True,'old_reward_groups_unchanged':True,'export_log':str(logpath),'signatures':signatures,'error_count':0,'warning_count':len(warnings),'source_files_only':True})
# Compare changed logical rows across the two committed branches.
for name,ids in approved_files.items():
 def snapshot(label):
  w=Path(fr'D:\X3Worktrees\w3-daily-slot-{label}-20261119');return table(raw(w,'show','HEAD:gdconfig/tsv/'+name+'.tsv'))[1]
 a=snapshot('df');b=snapshot('dev');assert all(a[k]==b[k] for k in ids)
# Procurement-anchor valuation for the inherited P1 marketing label only.
# 2022 is an item containing 100 VIP points: official face value 200 gems/item.
price=F('4.99');coin=price/25;compass=price/5;diamond=F(1,500);vip=F(200,500)
daily=10*compass+25*coin+2500*diamond+25*vip;final=125*coin
roi={'basis':'1 USD=500 gems; slotcoin/compass procurement anchors; 2022 official 200 gems/item','daily_value':float(daily),'daily_roi':float(daily/price),'full_value':float(5*daily+final),'full_roi':float((5*daily+final)/(5*price)),'coin_total':250,'compass_total':50,'diamond_total':12500,'vip_item2022_total':125,'tag_copied_from_P1':'2300%','tag_is_not_verified_roi':True}
(P/'config_verification.json').write_text(json.dumps({'records':proof,'valuation':roi},ensure_ascii=False,indent=2),encoding='utf-8')
for x in proof:print(x['label'],x['commit'],'exact rows/aliases/old groups PASS; export signatures PASS;',x['warning_count'],'warnings; 0 errors')
print('ROI',json.dumps(roi,ensure_ascii=False))
