import hashlib
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).parent
before = json.loads((root / 'before-master.json').read_text(encoding='utf-8'))
targets = [f'D:/X3Worktrees/cardbook-handbook-click-{branch}-20261120/client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs' for branch in ('master', 'df')]
inspection = {'references': [
    'C:/x3-project/client/Assets/Res/UI/Prefab/Common/Item/MiniGameCard.prefab',
    'C:/x3-project/client/Assets/Scripts/UI/CardBook/MiniGameCardItem.cs',
    'C:/x3-project/client/Assets/Scripts/UI/Gen/Auto_UICardBookHandbook.cs'],
    'targets': targets,
    'nodes': [{'path': before['template_path'], 'parent_chain': before['parent_chain'],
        'layout_owner': 'GridLayoutGroup controls slots; RefreshPage controls viewport; this repair changes no layout.',
        'layout': before['layout'],
        'binding_review': 'MiniGameCardItem 5064700587575075298 TriggerListener=fileID0; enabled EventTriggerListener 2370231362753562647 on same nested root. All chapters and both tabs clone this Slot. Bind template after OnAutoLoad, before OnShown/RefreshPage. Auto_UICardBookHandbook already binds both tabs.'}]}
(root / 'inspection.json').write_text(json.dumps(inspection, ensure_ascii=False, indent=2), encoding='utf-8')
manifest_path = root / 'gui-evidence.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
manifest['inspection'] = str(root / 'inspection.json')
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')

checkpoint = Path('C:/ADHD_agent/CodexMemory/CLAUDE_REVIEW_CHECKPOINT.md')
text = checkpoint.read_text(encoding='utf-8-sig')
text = re.sub(r'(?m)^last_reviewed_utc:.*$', 'last_reviewed_utc: 2026-11-20T02:14:43Z', text)
text += '\n2026-11-20 handbook click repair: reviewed cardbook/leader increments, applied current black-Friday album and B concurrent ownership. No unrelated facts copied. Evidence remains KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120.\n'
checkpoint.write_text(text, encoding='utf-8')

template = Path('C:/ADHD_agent/KB/方法论/tools/x3_client_offline_compile.template.rsp')
refs = [Path(x) for x in re.findall(r'^-r:"(.*)"$', template.read_text(encoding='utf-8-sig'), re.M)]
print(json.dumps({'reference_count': len(refs), 'missing': [str(p) for p in refs if not p.exists()]}, ensure_ascii=False))
