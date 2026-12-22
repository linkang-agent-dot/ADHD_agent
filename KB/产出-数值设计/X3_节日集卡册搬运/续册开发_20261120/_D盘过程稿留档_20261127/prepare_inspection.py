from pathlib import Path
import hashlib,json,subprocess
root=Path(__file__).parent
ctx=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']
case=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120')
trees=json.loads((case/'normal-tree.json').read_text(encoding='utf-8'))
nodes=[]
def walk(n,chain):
    path='/'.join(chain+[n['name']])
    if n['name'] in ['MiniGame_bg_top','MiniGame_Bg_book1','AwardCompleteState']:
        nodes.append({'path':path,'parent_chain':chain,'layout_owner':'Existing original-book prefab RectTransform; no geometry changes in either merge input.','layout':{k:v for k,v in n.items() if k!='children'},'binding_review':'UICardBook.OnLoad binds ThemeBG=Content/Bg/Top/MiniGame_bg_top and cover=Content/Bg/MiniGame_Bg_book1. Target KeepOriginalUI chooses presentation DK via ResolveOrdinaryEntryBookId; Prestige changes only reward GID to GetGroupRoundReward(m_GroupCfgID). Preserve both orthogonal intentions.'})
    for ch in n.get('children',[]):walk(ch,chain+[n['name']])
for t in trees:walk(t['tree'],[])
assert {n['path'].split('/')[-1] for n in nodes}>={'MiniGame_bg_top','AwardCompleteState'},nodes
targets=[];refs=[str(case/'normal-tree.json'),str(case/'inspection.json')]
for label,c in ctx.items():
    w=Path(c['worktree']);rel='client/Assets/Scripts/UI/CardBook/UICardBook.cs'
    targets.append(str(w/rel));diff=root/(label+'-target-UICardBook.diff')
    diff.write_bytes(subprocess.check_output(['git','-C',str(w),'diff',c['base'],c['target'],'--',rel]));refs.append(str(diff))
inspection={'references':refs,'targets':targets,'nodes':nodes,'goal':'Preserve merged original-shelf presentation and navigation; keep correct per-round rewards. Existing prefab binding fix must match target, without old OnLoad3-line workaround.','inspection_limit':'Saved normal-tree export includes ThemeBG and AwardCompleteState, but not the source-named MiniGame_Bg_book1 cover. Its geometry is not claimed inspected here; target KeepOriginalUI binding is inherited verbatim, not modified by our reward-GID change. Fresh combined runtime remains pending.'}
p=root/'inspection.json';p.write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
p=root/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'));m.update(inspection=str(root/'inspection.json'),targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in targets},runtime=[],recording_required=True)
m['runtime_pending_reason']='New combined source needs fresh verification; earlier 24-minute recording predates this merge. Shared Unity has already been restored/handoff to leader.'
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Recorded existing layout and orthogonal source intents; no GUI runtime claim.')
