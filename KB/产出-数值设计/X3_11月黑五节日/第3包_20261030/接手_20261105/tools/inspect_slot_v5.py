"""Read actual serialized transforms/bindings; write only KB inspection JSON."""
from pathlib import Path
import json,re,hashlib
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
D=Path(__file__).resolve().parents[1]/'界面接手实现_20261106'
targets=['client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs','client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json','client/Assets/Scripts/UI/SlotMachine/UISlotMachine.cs','client/Assets/Scripts/UI/Gen/Auto_UISlotMachine.cs','client/Assets/Scripts/UI/SlotMachine/UISlotMachine.V5.cs','client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab']
nodes=[]
for p in [Path('C:/x3-project/client/Assets/Res/UI/Prefab/Activity/UIActvCrafting.prefab'),W/'client/Assets/Res/UI/Prefab/SlotMachine/UISlotMachine.prefab']:
 assert p.is_file();raw=p.read_text(encoding='utf-8');bs=re.split(r'^--- !u!(\d+) &(-?\d+)\s*$',raw,flags=re.M);names={};trs={}
 for i in range(1,len(bs),3):
  c,f,b=bs[i:i+3]
  if c=='1':names[f]=re.search(r'm_Name: (.*)',b).group(1).strip()
  elif c in ['4','224']:
   g=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',b);a=re.search(r'm_Father: \{fileID: (-?\d+)\}',b)
   if g and a:trs[f]=(g.group(1),a.group(1),b)
 def path(f):
  g,a,b=trs[f];return (path(a)+'/' if a in trs else '')+names.get(g,'?')
 for f,(g,a,b) in trs.items():
  n=path(f)
  if not any(t in n for t in ['/Role','/Top','/FeatureEntries','/SlotPanel','/Middle/Log']):continue
  props={k:re.search(r'^  '+k+r': (.*)$',b,re.M).group(1) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot'] if re.search(r'^  '+k+r': (.*)$',b,re.M)}
  props['template_source']=str(p)
  nodes.append({'path':str(p)+'::'+n,'parent_chain':n.split('/')[:-1],'layout_owner':'Serialized RectTransform; native template animation/layout components must be disabled for relocated nodes by builder','layout':props,'binding_review':'Auto_UIActvCrafting and Auto_UISlotMachine inspected; preserve native Role/Top/FeatureEntries/Log. Template read-only from shared main; sparse WT excludes it.'})
refs=[str(W/'client/Assets/Scripts/UI/Actv/UIActvCrafting.cs'),str(W/'client/Assets/Scripts/UI/Actv/UIActvCraftingFrostPreview.cs')]
(D/'inspection.json').write_text(json.dumps({'references':refs,'targets':[str(W/x) for x in targets],'nodes':nodes},ensure_ascii=False,indent=2),encoding='utf-8')
p=D/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'));m['inspection']='inspection.json';m['recording_required']=True;p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(D/'基线文件.json').write_text(json.dumps({x:hashlib.sha256((W/x).read_bytes()).hexdigest() for x in targets if (W/x).is_file()},ensure_ascii=False,indent=2),encoding='utf-8')
print('inspected',len(nodes),'actual serialized nodes')
