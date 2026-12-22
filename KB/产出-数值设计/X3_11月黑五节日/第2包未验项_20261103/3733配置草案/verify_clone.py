from pathlib import Path
import csv,io,json,sys,subprocess,hashlib,importlib,datetime
W=Path(r'D:\X3Worktrees\bf-wave2-audit-20261103');O=Path(__file__).parent
p=json.loads((O/'apply_plan.json').read_text(encoding='utf-8'));checks={};details={}
def rows(data):return list(csv.reader(io.StringIO(data.decode('utf-8-sig')),delimiter='\t'))
def current(name):return rows((W/'gdconfig/tsv'/name).read_bytes())
def baseline(name):return rows(subprocess.check_output(['git','-C',str(W),'show',p['base']+':gdconfig/tsv/'+name]))
for name,plan in p['tables'].items():
 new=current(name);old=baseline(name);assert new[:6]==old[:6]
 start=3 if name.startswith('i18n/') else 6
 om={x[0]:x for x in old[start:] if x};nm={x[0]:x for x in new[start:] if x}
 assert set(nm)-set(om)=={x['to'] for x in plan['new_rows']}
 assert not set(om)-set(nm)
 changes={x['id']:x for x in plan['changed_rows']}
 for id,row in om.items():
  if id not in changes:assert nm[id]==row,(name,id,'old row changed')
  else:
   expected=list(row)
   for k,v in changes[id]['new'].items():expected[old[5].index(k)]=v
   assert nm[id]==expected
 if not name.startswith('i18n/'):
  for add in plan['new_rows']:
   expected=list(om[add['from']]);expected[0]=add['to']
   for k,v in add['changed_fields'].items():expected[old[5].index(k)]=str(v)
   assert nm[add['to']]==expected,(name,add['to'])
 checks[name+'_clone_and_scope']=True
 assert hashlib.sha256((W/'gdconfig/tsv'/name).read_bytes()).hexdigest()==plan['sha256_after']
# Text keys may be aliases; only inspect the new 11 key records, not unrelated legacy text.
txt={k:r for r in current('i18n/Text__Text.tsv') if r for k in r[0].split('|')};newkeys=[r['to'] for r in p['tables']['i18n/Text__Text.tsv']['new_rows']]
assert len(newkeys)==11 and all(len(txt[k])==19 and all(txt[k][3:19]) for k in newkeys)
checks['i18n_11keys_16_languages']=True
sys.path.insert(0,str(W/'gdconfig/temp_dev/python_pb'))
mods={}
for n in ['ActvOnline','ActvFlashSale','ActvFlashSalePack','Pack','Reward','PackPrice']:
 m=getattr(importlib.import_module(n+'_pb2'),'C'+n)();file=W/f'gdconfig/temp_dev/ProtoGen/{n}.bytes';m.ParseFromString(file.read_bytes());mods[n]=m
 details[n]={'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'cfg_count':m.CfgCount}
a=mods['ActvOnline'].Configs[101049];assert a.ContentID==8210 and a.TimeController==0 and a.GroupId==168
s=mods['ActvFlashSale'].Configs[8210];assert list(s.StageThresholds)==[3,6,10] and list(s.StageRewardIds)==[302,2022,100]
assert s.ScheduleOffsets=='7200|36000|64800' and s.Durations=='7200|7200|7200' and s.PersonalLimitPerWindow==1
r=mods['Reward'];quantities={}
for group in p['reward_group_map'].values():
 ids=list(r.RewardInfos[int(group)].IDs);expected=[x for x in p['tables']['Reward__Reward.tsv']['new_rows'] if x['changed_fields']['RewardID']==group]
 assert ids==list(map(lambda x:int(x['to']),expected));assert ids==list(range(min(ids),max(ids)+1))
 out=[]
 for id in ids:
  c=r.Configs[id];src=next(x for x in expected if x['to']==str(id));rr={x[0]:x for x in current('Reward__Reward.tsv')[6:] if x}[str(id)]
  assert c.RewardID==int(group) and c.ItemType==1 and c.ItemID==int(rr[3]) and list(c.NumList)==[int(rr[5])]
  out.append({'row':id,'item':c.ItemID,'count':list(c.NumList)})
 quantities[group]=out
for pid in p['cash_whitelist_additions']:
 vals=list(mods['ActvOnline'].RechargePointPackToContentIds[int(pid)].Vals);assert len(vals)==len(set(vals)) and set(vals)=={629,630,631,632}
assert 211200 not in mods['ActvOnline'].RechargePointPackToContentIds
checks['binary_activity_shelf_stage_reward_whitelist']=True
checks['skin15_itemobtain_unmodified']=subprocess.run(['git','-C',str(W),'diff','--quiet','--','gdconfig/tsv/ItemObtain__ItemObtain.tsv','gdconfig/tsv/FurnitureSkin__FurnitureSkin.tsv']).returncode==0
assert checks['skin15_itemobtain_unmodified']
d={'at':datetime.datetime.now().astimezone().isoformat(),'checks':checks,'binary':details,'new_reward_quantities':quantities,'note':'static/local export only; no Unity, no GM, no deployment'}
(O/'clone_verification.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(checks,ensure_ascii=False))
