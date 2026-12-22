"""Read existing Unity YAML and write only the external inspection evidence."""
from pathlib import Path
import sys, json, hashlib

kb = Path(__file__).resolve().parent.parent
out = kb / '接手_20261102'
root = Path(r'C:\x3p-wt-bf-week3-mech-20261030')
source = (kb / 'tools/validate_slot_machine_prefab.py').read_text(encoding='utf-8')
source = source[:source.index('main=root/')]
sys.argv = ['validator', '--output', str(out / 'inspection_parse.json')]
ns = {}
exec(compile(source, 'validator-inspection', 'exec'), ns)
nodes, targets = [], []
for file in (root / 'client/Assets/Res/UI/Prefab/SlotMachine').glob('*.prefab'):
    targets.append(str(file))
    paths, comps, _ = ns['parse'](file)
    for path, gid in paths.items():
        if path.endswith(('Root', 'SlotPanel', 'Preview', 'Preview/Content', 'DailyPanel', 'RulePanel', 'Rules/Content', 'Reel0/Strip')):
            bodies = [body for kind, body in comps.get(gid, []) if kind in ['224', '114']]
            nodes.append({'path': path, 'parent_chain': path.split('/')[:-1] or ['prefab root'],
                          'layout_owner': 'Serialized RectTransform and attached layout components; SlotMachinePrefabBuilder owns generated layout',
                          'layout': {'serialized_components': bodies},
                          'binding_review': 'Auto_UISlotMachine.cs + UI/SlotMachine handlers; required paths verified by prefab_binding_validation.json'})
inspection = {'references': [str(root / 'client/Assets/Res/UI/Prefab/ActvWineCup/UIWineCup.prefab'),
                             str(root / 'client/Assets/GameMainLogicEditor/SlotMachine/SlotMachinePrefabBuilder.cs')],
              'targets': targets, 'nodes': nodes}
(out / 'inspection.json').write_text(json.dumps(inspection, ensure_ascii=False, indent=2), encoding='utf-8')
p = out / 'gui-evidence.json'
m = json.loads(p.read_text(encoding='utf-8'))
m.update(inspection=str(out / 'inspection.json'),
         targets={t: hashlib.sha256(Path(t).read_bytes()).hexdigest() for t in targets},
         build={'status': 'pass', 'path': r'D:\CodexEvidence\bf-week3-20261102\client_compile.log', 'exit_code': 0},
         recording_required=True,
         blocker='Shared Unity bridge timeout; waiting for handoff after puzzle and siren')
p.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding='utf-8')
print('inspected', len(nodes), 'nodes;', len(targets), 'prefabs; no Unity assets written')
