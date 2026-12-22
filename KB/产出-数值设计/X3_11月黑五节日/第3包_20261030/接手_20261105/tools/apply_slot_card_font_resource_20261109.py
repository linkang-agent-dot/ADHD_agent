"""One serialized minimum-font policy, preserving every other prefab byte."""
from pathlib import Path
import sys,json,hashlib,re,subprocess,os,time
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';P=Path('D:/X3SlotControlled_20261109');M=Path('C:/x3-project');W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');info=json.loads((D/'卡册字体_精确排查.json').read_text(encoding='utf-8'));rel=info['relative_path']
assert subprocess.check_output(['git','-C',str(W),'branch','--show-current']).decode().strip()=='feature/bf-slot-v1-df-20261105'
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools');from unity_bridge import Bridge
b=Bridge(port=6401,timeout=60)
def act(c):
 r=b.send({'type':'execute_code','params':{'action':'execute','code':c,'compiler':'roslyn','safety_checks':False}});assert r.get('result',{}).get('success') is True,str(r)[:1200];return r
try:
 act('if(Logic.G.PlayerID!=32584L||Logic.G.ServerID!=3080)throw new System.Exception("Wrong QA");UI.WndMgr.Hide(typeof(UI.UIMemoryList));return "TARGET_CARD_BOOK_CLOSED";');time.sleep(1)
 act('UI.WndMgr.DestroyCached<UI.UIMemoryList>();return "ONLY_CARD_BOOK_CACHE_DESTROYED";')
 sha=lambda a:hashlib.sha256(a).hexdigest();base=json.loads((P/'baseline.json').read_text(encoding='utf-8'));plan=json.loads((P/'plan.json').read_text(encoding='utf-8'));j=json.loads((P/'applied.json').read_text(encoding='utf-8'));rows={x['path']:x for x in j['files']}
 idx=Path(subprocess.check_output(['git','-C',str(M),'rev-parse','--path-format=absolute','--git-path','index']).decode().strip());assert sha(idx.read_bytes())==base['index_sha256'],'Index refresh changed; review metadata first'
 old=(M/rel).read_bytes();wtold=(D/'卡册Prefab_本分支原像.prefab').read_bytes();assert old.decode('utf-8-sig').replace('\r\n','\n')==wtold.decode('utf-8-sig').replace('\r\n','\n')
 if rel in rows:assert sha(old)==rows[rel]['after_sha256']
 elif rel in base['files']:assert sha(old)==base['files'][rel].get('sha256')
 else:
  base['files'][rel]={'exists':True,'sha256':sha(old),'size':len(old)};q=P/'original'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(old)
 bid=info['main']['componentID'].encode();pat=rb'(?ms)^--- !u!114 &'+bid+rb'\r?\n.*?(?=^---|\Z)';match=re.search(pat,old);assert match
 body=match.group();newbody,n=re.subn(rb'(m_MinSize: )2(\r?\n)',rb'\g<1>24\2',body);assert n==1
 data=old[:match.start()]+newbody+old[match.end():]
 rows[rel]={'path':rel,'method':'Native card-source TFWText minimum2→24; all text visible at readable size; only this serialized property changes','delete':False,'before_sha256':base['files'][rel].get('sha256'),'after_sha256':sha(data)}
 q=P/'staged'/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data);plan['files']=j['files']=list(rows.values())
 for name,obj in [('baseline.json',base),('plan.json',plan),('applied.json',j)]:
  p=P/(name+'.writing');p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(p,P/name)
 assert (M/rel).read_bytes()==old;(M/rel).write_bytes(data);q=W/rel;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
 gpath=R/'界面接手实现_20261106/gui-evidence.json';g=json.loads(gpath.read_text(encoding='utf-8'));g['targets']=json.loads((D/'最终回归_源与画面映射.json').read_text(encoding='utf-8'))['targets'];g['targets'][str(W/rel)]=sha(data);gpath.write_text(json.dumps(g,ensure_ascii=False,indent=2),encoding='utf-8')
 act('UnityEditor.AssetDatabase.ImportAsset("Assets/Res/UI/Prefab/Memory/UIMemoryList.prefab",UnityEditor.ImportAssetOptions.ForceUpdate);return "ONLY_FONT_PREFAB_IMPORTED_NO_CS_COMPILATION";')
 act('UI.WndMgr.Show<UI.UIMemoryList>(new UI.UIMemoryList.UIMemoryListData{showType=UI.UIMemoryList.UIMemoryListType.Memorial});return "FRESH_CARD_BOOK_INSTANTIATED";')
 (D/'卡册字体_资源接入.json').write_text(json.dumps({'path':rel,'before_sha256':sha(old),'after_sha256':sha(data),'changed_property':'Txtdesc.fontData.m_MinSize: 2 -> 24','CS_changed':False,'source_text_changed':False,'native_cache_recreated':True},ensure_ascii=False,indent=2),encoding='utf-8')
 print('CARD_FONT_PREFAB_MINIMUM_24_APPLIED',flush=True)
finally:b.close()
