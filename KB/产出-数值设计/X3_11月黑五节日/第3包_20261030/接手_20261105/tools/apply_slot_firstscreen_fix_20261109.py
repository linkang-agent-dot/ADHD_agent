"""Append six owned fixes to the existing recoverable shared transaction."""
from pathlib import Path
import json,sys,hashlib,subprocess,os,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
sys.path.insert(0,str(M/'.agents/skills/DebugUtils/scripts'));from _utils import http_post
def get(t,m):
 r=http_post('http://127.0.0.1:21891/invoke',{'type':t,'member':m,'kind':'get'},timeout=60);assert r.get('ok'),r;return r['result']
assert get('UnityEditor.EditorApplication','isPlaying') is False
assert get('UnityEngine.Application','dataPath')=='C:/x3-project/client/Assets'
assert get('UnityEditor.EditorApplication','isCompiling') is False
sha=lambda b:hashlib.sha256(b).hexdigest()
base=json.loads((P/'baseline.json').read_text(encoding='utf-8'));plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));journal=json.loads((P/'applied.json').read_text(encoding='utf-8'))
assert subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD']).decode().strip()==base['head']
idx=Path(subprocess.check_output(['git','-C',str(M),'rev-parse','--path-format=absolute','--git-path','index']).decode().strip());assert sha(idx.read_bytes())==base['index_sha256']
rows={x['path']:x for x in journal['files']};batch={}
for rel in ['client/Assets/Editor/Config/DisplayKey/Display_Item.asset','client/Assets/Res/Config/DisplayKey/Path_Item.asset']:
 cur=M/rel;before=D/('growthbox_before_'+Path(rel).name)
 r=subprocess.run(['git','merge-file','-p',str(cur),str(before),str(W/rel)],capture_output=True)
 assert r.returncode==0,('DK incremental merge conflict',rel,r.stderr)
 batch[rel]=r.stdout
for rel in ['client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs','client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json','client/Assets/Res/UI/Spirits/ItemIcons/icon_item_bf_celeste_growthbox.png','client/Assets/Res/UI/Spirits/ItemIcons/icon_item_bf_celeste_growthbox.png.meta']:batch[rel]=(W/rel).read_bytes()
oldhash={}
for rel,data in batch.items():
 p=M/rel;old=p.read_bytes() if p.is_file() else None;h=sha(old) if old is not None else None;oldhash[rel]=h
 if rel in rows:assert h==rows[rel]['after_sha256'],('foreign edit',rel)
 elif rel in base['files']:assert h==base['files'][rel].get('sha256'),('foreign edit',rel)
 else:
  base['files'][rel]={'exists':old is not None,'sha256':h,'size':len(old) if old else 0}
  if old is not None:q=P/'original'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(old)
 row={'path':rel,'method':'Reviewed first-screen layout fix and official growthbox DK delta','delete':False,'before_sha256':base['files'][rel].get('sha256'),'after_sha256':sha(data)}
 rows[rel]=row;q=P/'staged'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
plan['files']=journal['files']=list(rows.values());journal['firstscreen_fix_at']=datetime.datetime.now().astimezone().isoformat()
for name,obj in [('baseline.json',base),('plan.json',plan),('applied.json',journal)]:
 tmp=P/(name+'.writing');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(tmp,P/name)
for rel,data in batch.items():
 p=M/rel;assert (sha(p.read_bytes()) if p.is_file() else None)==oldhash[rel];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
assert sha(idx.read_bytes())==base['index_sha256']
(D/'首屏修正_接入回执.json').write_text(json.dumps({'at':journal['firstscreen_fix_at'],'files':list(batch),'play_confirmed_false':True,'index_unchanged':True},ensure_ascii=False,indent=2),encoding='utf-8')
r=http_post('http://127.0.0.1:21891/invoke',{'type':'UnityEditor.AssetDatabase','member':'Refresh','kind':'call','args':[]},timeout=30)
(D/'首屏修正_刷新请求.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
print('FIRST_SCREEN_FIX_APPLIED',len(batch),'refresh',r.get('ok'),flush=True)
