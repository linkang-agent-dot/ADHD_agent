"""Inspect donor serialized UI and bindings before preserving them in a new WT."""
import hashlib,json,re,subprocess,os
from pathlib import Path
BASE_ROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('X3_SLOT_REPLAY_EVIDENCE',str(BASE_ROOT)))
W=Path(os.environ.get('X3_SLOT_REPLAY_WT','D:/X3Worktrees/bf-slot-df-20261105'))
plan=json.loads((R/'replay_plan.json').read_text(encoding='utf-8'))
source=Path('C:/x3p-wt-slot-r6-20261104')
def donor(path):
    return subprocess.run(['git','-C','C:/x3-project','show',plan['source']+':'+path],capture_output=True,check=True).stdout
nodes=[];bindings={}
for row in plan['files']:
    p=row['path']
    if '/UI/' in p and p.endswith('.cs'):
        raw=donor(p);data=raw.decode('utf-8-sig')
        bindings[p]={'sha256':hashlib.sha256(raw).hexdigest(),
            'observations':[x.strip() for x in data.splitlines() if any(k in x for k in ['Find(', 'Find<', 'UIDescribe(', 'Button', 'OnShown(', 'OnHidden('])]}
    if not p.endswith('.prefab'):continue
    data=donor(p).decode('utf-8-sig')
    blocks=re.split(r'^--- !u!',data,flags=re.M)[1:]
    names={};rects={}
    for block in blocks:
        head=block.splitlines()[0];typ,fid=head.split(' &',1);fid=fid.split()[0]
        if typ=='1':
            m=re.search(r'^  m_Name: (.*)$',block,re.M)
            if m:names[fid]=m.group(1)
        elif typ=='224':
            go=re.search(r'm_GameObject: \{fileID: (\d+)\}',block)
            father=re.search(r'm_Father: \{fileID: (\d+)\}',block)
            if go is None or father is None:
                continue  # Nested-prefab stripped reference, not a complete layout record.
            rects[fid]={'go':go.group(1),'father':father.group(1),
                'raw':{m.group(1):m.group(2) for m in re.finditer(r'^  (m_(?:AnchorMin|AnchorMax|AnchoredPosition|SizeDelta|Pivot|LocalScale)): (.+)$',block,re.M)}}
    def chain(fid):
        result=[];seen=set()
        while fid in rects and fid not in seen:
            seen.add(fid);rect=rects[fid];result.append(names.get(rect['go'],rect['go']));fid=rect['father']
        return list(reversed(result))
    for fid,rect in rects.items():
        ch=chain(fid)
        nodes.append({'path':p+'::'+'/'.join(ch),'parent_chain':ch or ['serialized root'],
            'layout_owner':'Donor prefab preserved byte-for-byte; existing SlotMachinePrefabBuilder/JSON controls layout. No R6 v5 layout implemented.',
            'layout':rect['raw'] or {'serialized_transform':fid},
            'binding_review':'Source R6 UI bindings inspected; see binding_observations. R5 runtime videos are historical only; this new WT requires separate compile/runtime/recording.'})
d={'references':[str(BASE_ROOT.parent/'P2界面搬运_R5_20261103/接管_决策与换皮.md'),
                  str(source/'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachineGuiLayout.json')],
   'targets':[str(W/r['path']) for r in plan['files'] if r['action']!='exclude_generated'],
   'nodes':nodes,'binding_observations':bindings,'source_commit':plan['source'],
   'target_commit':plan['target'],'scope':'Technical replay only, no layout redesign; no Unity ownership/runtime claimed.'}
(R/'gui-inspection.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
mp=R/'gui-evidence.json';m=json.loads(mp.read_text(encoding='utf-8'));m['inspection']=str(R/'gui-inspection.json');m['recording_required']=True
mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'prefab_nodes':len(nodes),'binding_files':len(bindings),'targets':len(d['targets'])}))
