import hashlib
import json
import subprocess
from pathlib import Path

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
root = Path(__file__).parent / '续册开发_20261120'
prefab = 'client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
def git(*args):
    return subprocess.check_output(['git', '-C', str(work), *args])

inspection = json.loads((root / 'inspection.json').read_text(encoding='utf-8'))
inspection['targets'].append(str(work / prefab))
inspection['nodes'].append({
    'path': 'UICardBookHandbook/Content/Page/GridViewport/Grid/Slot/Card',
    'parent_chain': ['UICardBookHandbook', 'Content', 'Page', 'GridViewport', 'Grid', 'Slot'],
    'layout_owner': 'Existing GridLayoutGroup; no layout change',
    'layout': {'prefab_instance': 6785922948791558278, 'source_guid': '46489831c31926e47b8a6689a94635a0',
               'MiniGameCardItem': 5064700587575075298, 'EventTriggerListener': 2370231362753562647},
    'binding_review': 'Leader 11:28 / verified commit 440cb1102fc: nested Card TriggerListener must bind same-instance listener via stripped fileID9000000000000000001. Old OnLoad assignment is ineffective and removed. Runtime evidence belongs to prior repair, our new code still needs runtime acceptance.'})
inspection['runtime_limit'] = 'Shared Unity overlay explicitly authorized 11-20; current inspection is static. Runtime acceptance pending.'
(root / 'inspection.json').write_text(json.dumps(inspection, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run(['python', '-X', 'utf8', r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py', 'check', '--manifest', str(root / 'gui-evidence.json'), '--phase', 'inspect'], check=True)
original = git('show', 'c9f29fb577bb39ccaa5570e15187ce86cdddbcb5:' + prefab)
assert git('show', 'HEAD:' + prefab) == original
source = git('show', '440cb1102fcec3840a00fd91bd4de0ecce872cfb:' + prefab)
target = work / prefab
assert not target.exists() or target.read_bytes().replace(b'\r\n', b'\n') == original
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(source)
code = work / 'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
content = code.read_bytes()
lines = content.splitlines(keepends=True)
markers = ['克隆前补齐卡位模板的点击引用', 'var cardTemplate = UIHelper.GetComponent<MiniGameCardItem>', 'cardTemplate.TriggerListener = cardTemplate.GetComponent']
assert all(sum(marker.encode('utf-8') in line for line in lines) == 1 for marker in markers)
code.write_bytes(b''.join(line for line in lines if not any(marker.encode('utf-8') in line for marker in markers)))
print('Absorbed exact prefab fix and removed obsolete 3-line code; commit pending.')
