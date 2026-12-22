"""One scoped probability adjustment; conserve the established per-box dollar EV."""
from pathlib import Path
from fractions import Fraction as F
import csv,io,json,hashlib,subprocess,datetime
R=Path(__file__).resolve().parents[1];D=R/'随机养成箱_技能书增权_20261106';D.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current'],text=True).strip()=='feature/bf-slot-v1-df-20261105'
p=W/'gdconfig/tsv/Reward__Reward.tsv';before=p.read_bytes();a=list(csv.reader(io.StringIO(before.decode('utf-8')),delimiter='\t'));h=a[5];rows={x[0]:dict(zip(h,x)) for x in a[6:] if x and x[0]}
expected={'37970201':('52003',100,50),'37970202':('19003',2900,3450),'37970203':('55101',2000,1750),'37970204':('55100',1600,1350),'37970205':('1142',1400,1400),'37970206':('11004',2000,2000)}
units={'52003':F(10),'19003':F(2),'55101':F('1.2'),'55100':F('.6'),'1142':F('.00006'),'11004':F('1.6')}
old_ev=F(0);new_ev=F(0);changes=[]
for rid,(iid,old,new) in expected.items():
 r=rows[rid];assert r['RewardID']=='379702' and r['ItemID']==iid and int(r['DropPara'])==old and not r['MaxNum']
 outcome=int(r['MinNum'])*units[iid];old_ev+=old*outcome/10000;new_ev+=new*outcome/10000
 changes.append({'row':rid,'item':iid,'quantity':int(r['MinNum']),'old_weight':old,'new_weight':new,'old_probability':old/10000,'new_probability':new/10000,'outcome_USD':float(outcome)})
assert sum(v[1] for v in expected.values())==sum(v[2] for v in expected.values())==10000 and old_ev==new_ev==F('1.6')
backup=D/'Reward_修改前.tsv';assert not backup.exists();backup.write_bytes(before)
lines=before.decode('utf-8').splitlines(keepends=True);count=0
for n,line in enumerate(lines):
 rid=line.split('\t',1)[0]
 if rid in expected and expected[rid][1]!=expected[rid][2]:
  end='\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
  c=line.rstrip('\r\n').split('\t');assert c[h.index('DropPara')]==str(expected[rid][1]);c[h.index('DropPara')]=str(expected[rid][2]);lines[n]='\t'.join(c)+end;count+=1
assert count==4;after=''.join(lines).encode('utf-8');p.write_bytes(after)
result={'at':datetime.datetime.now().astimezone().isoformat(),'scope':'Only four DropPara cells in Reward379702; main pool, exchange, skin gates and quantity remain unchanged.','user_direction':'资源箱技能书概率调高、信物概率调低','applied_recommendation':changes,'old_EV_USD':float(old_ev),'new_EV_USD':float(new_ev),'old_variance_USD2':.832,'new_variance_USD2':.48,'before_sha256':hashlib.sha256(before).hexdigest(),'after_sha256':hashlib.sha256(after).hexdigest(),'branch':subprocess.check_output(['git','-C',str(W),'branch','--show-current'],text=True).strip(),'path':str(p),'committed':False,'pushed':False,'deployed':False}
(D/'概率调整回执.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
