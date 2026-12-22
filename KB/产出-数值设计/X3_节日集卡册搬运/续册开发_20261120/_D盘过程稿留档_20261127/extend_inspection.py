from pathlib import Path
import json,hashlib
root=Path(__file__).parent;case=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_节日集卡册搬运\续册开发_20261120')
old=json.loads((case/'inspection.json').read_text(encoding='utf-8'))
print('Prior inspection shape',type(old).__name__,'keys',list(old),'nodes',len(old.get('nodes',[])))
ins=json.loads((root/'inspection.json').read_text(encoding='utf-8'))
main=Path(r'C:\x3-project');w=Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
rels=['client/Assets/Scripts/UI/CardBook/'+f for f in ['CardGroupItem.cs','UICardBook.cs','UICardBookEntrance.cs','UICardBookFestival.cs','UICardBookHandbook.cs']]+['client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab']
for rel in rels:
    assert (main/rel).is_file() and (w/rel).is_file(),rel
    if str(main/rel) not in ins['targets']:ins['targets'].append(str(main/rel))
for node in old.get('nodes',[]):
    if node not in ins['nodes']:ins['nodes'].append(node)
ins['binding_scope']='Runtime overlays inherit existing prefab geometry and target KeepOriginalUI. Prepared through three-way merge of current main, original feature base and merged feature; no coordinate changes. Original inspection nodes retained for festival/handbook reward bindings.'
(root/'inspection.json').write_text(json.dumps(ins,ensure_ascii=False,indent=2),encoding='utf-8')
p=root/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'))
m['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ins['targets']}
m['runtime_pending_reason']='Acquired idle shared Editor with fresh restoration receipt; baseline backup in progress. Combined runtime not yet verified.'
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Inspection extended with real historical node/binding export; current sources fingerprinted')
