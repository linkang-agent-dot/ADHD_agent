import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
case=ROOT.parent
prefab_rel='client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
live=Path('C:/x3-project')/prefab_rel
backup=ROOT/'handbook-original.prefab'
assert not backup.exists()
backup.write_bytes(live.read_bytes())
candidate=Path('D:/X3Worktrees/cardbook-handbook-click-df-20261120')/prefab_rel
assert 'propertyPath: TriggerListener' in candidate.read_text(encoding='utf-8')
original_source=ROOT/'original.cs'
source=Path('C:/x3-project/client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs')
assert source.read_bytes()==(ROOT/'patched.cs').read_bytes()
# Restore only this task's exact source bytes before the resource-only test.
source.write_bytes(original_source.read_bytes())
inspection=json.loads((case/'inspection.json').read_text(encoding='utf-8'))
for prefix in ('C:/x3-project','D:/X3Worktrees/cardbook-handbook-click-df-20261120','D:/X3Worktrees/cardbook-handbook-prefab-master-20261120'):
    for rel in (prefab_rel,'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'):
        p=prefix+'/'+rel
        if p not in inspection['targets']:inspection['targets'].append(p)
(case/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=case/'gui-evidence.json'
subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',str(ledger),'--phase','inspect'],check=True)
live.write_bytes(candidate.read_bytes())
(ROOT/'handbook-patched.prefab').write_bytes(live.read_bytes())
(ROOT/'v2-overlay.json').write_text(json.dumps({'main_source_restored':True,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'prefab_sha256':hashlib.sha256(live.read_bytes()).hexdigest(),'original_prefab_sha256':hashlib.sha256(backup.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
print('v2 resource overlay ready; original C# restored; exact prefab backup saved')
