"""Append the two reviewed client-only changes; requires stopped Play."""
from pathlib import Path
import sys,json,hashlib,subprocess,os,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
sys.path.insert(0,str(M/'.agents/skills/DebugUtils/scripts'));from _utils import http_post
def get(t,m):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=30);assert r.get('ok'),r;return r['result']
assert get('UnityEngine.Application','dataPath')=='C:/x3-project/client/Assets'
assert get('UnityEditor.EditorApplication','isPlaying') is False
assert get('UnityEditor.EditorApplication','isCompiling') is False
sha=lambda b:hashlib.sha256(b).hexdigest()
base=json.loads((P/'baseline.json').read_text(encoding='utf-8'));plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));journal=json.loads((P/'applied.json').read_text(encoding='utf-8'));rows={x['path']:x for x in journal['files']}
assert subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD']).decode().strip()==base['head']
idx=Path(subprocess.check_output(['git','-C',str(M),'rev-parse','--path-format=absolute','--git-path','index']).decode().strip());assert sha(idx.read_bytes())==base['index_sha256']
batch={};oldhash={}
for rel in ['client/Assets/Scripts/UI/Hero/UIHeroSupremeSetPop.cs','client/Assets/Scripts/UI/SlotMachine/UISlotMachine.V5.cs']:
 old=(M/rel).read_bytes();h=sha(old);oldhash[rel]=h
 if rel in rows:assert h==rows[rel]['after_sha256'],('Foreign edit',rel)
 elif rel in base['files']:assert h==base['files'][rel].get('sha256'),('Foreign edit',rel)
 else:
  base['files'][rel]={'exists':True,'sha256':h,'size':len(old)};p=P/'original'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
 data=(W/rel).read_bytes();assert data!=old
 batch[rel]=data;rows[rel]={'path':rel,'method':'Reviewed optional source-label context; original default preserved for other callers','delete':False,'before_sha256':base['files'][rel].get('sha256'),'after_sha256':sha(data)}
 p=P/'staged'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
plan['files']=journal['files']=list(rows.values())
for name,obj in [('baseline.json',base),('plan.json',plan),('applied.json',journal)]:
 p=P/(name+'.writing');p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(p,P/name)
for rel,data in batch.items():assert sha((M/rel).read_bytes())==oldhash[rel];(M/rel).write_bytes(data)
(D/'套装来源修正_接入.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'files':list(batch),'play_confirmed_false':True,'index_unchanged':sha(idx.read_bytes())==base['index_sha256']},ensure_ascii=False,indent=2),encoding='utf-8')
r=http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEditor.AssetDatabase','member':'Refresh','kind':'call','args':[]},timeout=30)
print('SET_SOURCE_FIX_APPLIED',len(batch),'refresh',r.get('ok'),flush=True)
