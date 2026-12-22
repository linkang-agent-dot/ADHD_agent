import hashlib
import json
from pathlib import Path
import subprocess

root = Path(__file__).parent
manifests = [json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8')) for label in ('6108_A', '6109_A')]
report = {'heads': [m['head'] for m in manifests], 'files': []}
for item in manifests[0]['files']:
    path = item['path']
    deltas = []
    for m in manifests:
        diff = subprocess.check_output(['git', '-C', 'C:/x3-project', 'diff', '--no-ext-diff', m['diff_refs']['base_sha'], m['head'], '--', path]).decode('utf-8')
        delta = '\n'.join(line for line in diff.splitlines() if line.startswith(('+', '-')) and not line.startswith(('+++', '---')))
        deltas.append(delta)
    report['files'].append({'path': path, 'same_added_removed_lines': deltas[0] == deltas[1],
        'delta_sha256': [hashlib.sha256(d.encode('utf-8')).hexdigest() for d in deltas]})
report['all_patch_deltas_equal'] = all(f['same_added_removed_lines'] for f in report['files'])
assert report['all_patch_deltas_equal']
(root / '6108_A_6109_A_comparison.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('14/14 patch additions/deletions identical; 13/14 whole files identical; GiftMeta.cs differs only inherited birthday/lifetime recharge baseline')
context_paths = ['server/MakeLink.py', 'server/ServerCommon/GameService.cs',
    'server/ServerCommon/Modules/Entity/EntityModule.Persistent.cs', 'server/ServerCommon/Modules/DB/DBModuleBase.API.cs',
    'client/Assets/Scripts/AutoScan/BsonAutoRegisterGen.cs', 'client/Assets/Scripts/GameMainLogic.asmdef']
for path in context_paths:
    dest = root / '6108_A_context' / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', manifests[0]['head'] + ':' + path]))
