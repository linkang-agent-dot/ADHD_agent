"""Read the promoted prefab hierarchy and runtime-builder bindings; no Unity or project writes."""
import json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
SRC=HERE/'non_tsv_master/final'
inv=json.loads((HERE/'source_mrs.json').read_text(encoding='utf-8'))
files=sorted({p for m in inv['mrs'] if m['iid']!=5194 for p in m['files'] if '/UI/' in p or p.startswith('client/Assets/Scripts/VideoPlay/')})
nodes=[]
prefab=SRC/'client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab'
text=prefab.read_text(encoding='utf-8')
parts=re.split(r'^--- !u!(\d+) &(-?\d+)\s*$',text,flags=re.M)
objects={};transforms={}
for i in range(1,len(parts),3):
    kind,oid,body=parts[i:i+3]
    if kind=='1':
        m=re.search(r'^  m_Name: (.*)$',body,re.M)
        objects[oid]=m.group(1) if m else ''
    elif kind=='224':
        go=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',body).group(1)
        parent=re.search(r'm_Father: \{fileID: (-?\d+)\}',body).group(1)
        transforms[oid]={'go':go,'parent':parent,'layout':{k:v for k,v in re.findall(r'^  (m_(?:AnchorMin|AnchorMax|AnchoredPosition|SizeDelta|Pivot|LocalScale)): (.*)$',body,re.M)}}
def chain(oid):
    result=[]
    while oid in transforms:
        t=transforms[oid];result.insert(0,objects.get(t['go'],t['go']));oid=t['parent']
    return result
for oid,t in transforms.items():
    c=chain(oid)
    if t['parent']=='0' or any(x in c[-1].lower() for x in ['multi','piggy','target','rod']):
        nodes.append({'path':'/'.join(c),'parent_chain':c[:-1] or ['prefab asset container (root has no parent Transform): '+prefab.name], 'layout_owner':'RectTransform '+oid+' in pinned df prefab', 'layout':t['layout'], 'binding_review':'Source prefab hierarchy read from !5327 merged content; matching UIActivityFishGame partials are promoted together. Runtime binding/visual not verified in this MR-only task.'})
code=SRC/'client/Assets/Scripts/UI/Club/HeroClubQtePreviewPopup.cs'
lines=code.read_text(encoding='utf-8').splitlines()
observed=[{'line':i+1,'text':s.strip()} for i,s in enumerate(lines) if any(k in s for k in ['SetParent(', 'sizeDelta', 'anchorMin', 'anchorMax', 'HeroClubInteractFrameInset.', 'onClick.AddListener'])]
nodes.append({'path':'HeroClubQtePreview/Window (runtime builder)', 'parent_chain':['host','HeroClubQtePreview'], 'layout_owner':'HeroClubQtePreviewPopup runtime C# builder', 'layout':{'source_bindings':observed}, 'binding_review':'Read pinned !5478 runtime-builder code; VideoRoot uses HeroClubInteractFrameInset, supplied by !5441 on master. dev missing class is separately reported as dependency, not silently included.'})
data={'references':[str(prefab),str(code),str(HERE/'source_mrs.json')], 'targets':[str(Path(fr'D:\x3p-wt-bf-df-sync-{t}-20261112')/p) for t in ['dev','master'] for p in files], 'nodes':nodes, 'scope':'Transport already merged source features with preserved target deltas; no new layout design or coordinate edits. Runtime pending, not GUI-complete.'}
(HERE/'inspection.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((HERE/'gui-evidence.json').read_text(encoding='utf-8'));m['inspection']=str(HERE/'inspection.json')
(HERE/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('observed prefab nodes',len(nodes),'runtime builder bindings',len(observed),'planned paths',len(data['targets']))
