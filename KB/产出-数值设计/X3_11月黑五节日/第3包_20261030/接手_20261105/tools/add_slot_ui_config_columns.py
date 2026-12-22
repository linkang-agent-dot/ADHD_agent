"""Append UI-requested fields to the frozen slot base, asserting all old cells."""
from pathlib import Path
import csv,io,json,hashlib,subprocess,sys
R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');BASE='f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a]).decode().strip()
assert git('branch','--show-current')=='feature/bf-slot-v1-df-20261105' and git('rev-parse','HEAD')==BASE
def read(name):
 p=W/'gdconfig/tsv'/f'{name}.tsv';raw=p.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));return p,raw,rows
def table(name):
 p,b,rows=read(name);return {r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]}
item=table('Item__Item');skin=table('Hero__HeroSkin');reward=table('Reward__Reward')
assert item['5304411']['UseParameter']=='104404|-1' and skin['104404']['CollectTxt']=='至尊' and skin['104404']['AdvanceFromSkinID']=='104403'
assert item['5304403']['UseParameter']=='104403|-1' and skin['104403']['ObtainItemID']=='5304403'
dk=skin['104404']['DK_Video'];assert dk=='DK_video_celeste_skin04_entrance_sbs'
path=(W/'client/Assets/Res/Config/DisplayKey/Path_Video.asset').read_text(encoding='utf-8');assert '- key: '+dk+'\n' in path
display=(W/'client/Assets/Editor/Config/DisplayKey/Display_Video.asset').read_text(encoding='utf-8');assert '- key: '+dk.removeprefix('DK_')+'\n' in display
pending=[];evidence={'parent':BASE,'branch':git('branch','--show-current'),'changes':{},'HeroSkin':{'item':'5304411','skin':104404,'legend_skin':104403,'supreme_DK':dk,'legend_DK':''},'major_rewards':[]}
for name in ['ActvSlotMachine__ActvSlotMachine','ActvSlotMachineReward__ActvSlotMachineReward']:
 p,raw,rows=read(name);width=len(rows[5]);assert b'\r\n' not in raw and len(raw.splitlines())==len(rows)
 assert all(len(r)==width for r in rows)
 if name=='ActvSlotMachine__ActvSlotMachine':
  assert width==12 and len(rows)==7 and rows[6][0]=='103791'
  cols=[['c','int','HeroSkin','界面至尊预览，填HeroSkin主键','至尊皮肤ID','SupremeSkinID','104404'],['c','string','','普通皮肤SBS视频，资源待ed补','DK_传说视频','DK_LegendVideo',''],['c','string','','至尊皮肤SBS视频','DK_至尊视频','DK_SupremeVideo',dk]]
 else:
  assert width==5 and len(rows)==222
  targets={'1,1,1':('3791003',2),'2,2,2':('19003',3),'3,3,3':('11004',2),'5,5,5':('52003',2)};flags=[]
  for r in rows[6:]:
   sym=r[3];flag=sym in targets;flags.append('1' if flag else '0')
   if flag:
    rewards=[x for x in reward.values() if x['RewardID']==r[4]];assert len(rewards)==1;x=rewards[0];assert x['ItemType']=='1' and (x['ItemID'],int(x['MinNum']))==targets[sym] and not x['MaxNum']
    evidence['major_rewards'].append({'row':r[0],'symbols':sym,'reward':r[4],'item':x['ItemID'],'quantity':int(x['MinNum'])})
  assert flags.count('1')==4
  cols=[['cs','bool','','1=进入大奖记录；0=不进入','是否为超级大奖','SReward',*flags]]
 assert all(c[5] not in rows[5] and len(c)==len(rows) for c in cols)
 result=b'\n'.join(line+b'\t'+b'\t'.join(c[j].encode('utf-8') for c in cols) for j,line in enumerate(raw.rstrip(b'\n').split(b'\n')))+b'\n'
 decoded=list(csv.reader(io.StringIO(result.decode('utf-8')),delimiter='\t'));assert all(n[:width]==o for n,o in zip(decoded,rows)) and len(decoded)==len(rows)
 evidence['changes'][str(p.relative_to(W))]={'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':hashlib.sha256(result).hexdigest(),'old_columns':width,'new_fields':[c[5] for c in cols],'data_rows':len(rows)-6,'existing_cells_unchanged':True}
 pending.append((p,result))
if '--apply' in sys.argv:
 assert not git('status','--porcelain'),'WT must be clean before the atomic schema edit'
 for p,data in pending:p.write_bytes(data)
 (O/'加列前后逐格核对.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'applied':'--apply' in sys.argv,**evidence},ensure_ascii=False,indent=2))
