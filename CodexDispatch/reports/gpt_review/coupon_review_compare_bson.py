import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('master_label')
ap.add_argument('dev_label')
args = ap.parse_args()
root = Path(__file__).parent
labels = (args.master_label, args.dev_label)
snapshots = [json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8')) for label in labels]
def git_bytes(head, path):
    return subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', head + ':' + path])
comparison = {'heads':[s['head'] for s in snapshots], 'files':[]}
for f in snapshots[0]['files']:
    path = f['path']
    deltas = []
    for snapshot in snapshots:
        diff = subprocess.check_output(['git', '-C', 'C:/x3-project', 'diff', '--no-ext-diff', snapshot['diff_refs']['base_sha'], snapshot['head'], '--', path]).decode('utf-8')
        deltas.append('\n'.join(l for l in diff.splitlines() if l.startswith(('+','-')) and not l.startswith(('+++','---'))))
    comparison['files'].append({'path':path, 'same_patch_delta':deltas[0] == deltas[1],
        'same_full_bytes':git_bytes(snapshots[0]['head'],path) == git_bytes(snapshots[1]['head'],path)})
assert all(f['same_patch_delta'] for f in comparison['files'])
(root / (args.master_label + '_comparison.json')).write_text(json.dumps(comparison, indent=2), encoding='utf-8')
print('patches identical:', len(comparison['files']), '; complete files identical:', sum(f['same_full_bytes'] for f in comparison['files']))
paths = ['client/Assets/Scripts/CSShared/Game/DataModel/GiftData.CouponPack.cs',
    'client/Assets/TFWCore/Script/Common/Attribute/BsonModelAttribute.cs',
    'server/LocalPackages/mongodb.bson/3.4.7/mongodb.bson.3.4.7.nupkg',
    'server/ServerCommon/GameService.cs', 'server/ServerCommon/Modules/Entity/EntityModule.Persistent.cs',
    'server/ServerCommon/Modules/DB/DBModuleBase.API.cs', 'server/MakeLink.py',
    'client/Assets/Scripts/AutoScan/BsonAutoRegisterGen.cs']
binding = {'heads':[s['head'] for s in snapshots], 'previous_bson_head':'48e70bc0f329f2e88e74156154105c3a940dbfc7', 'files':[]}
for path in paths:
    previous = git_bytes(binding['previous_bson_head'],path)
    current = [git_bytes(s['head'],path) for s in snapshots]
    assert all(raw == previous for raw in current), 'BSON input/context changed; inspect before reusing: ' + path
    binding['files'].append({'path':path, 'sha256':hashlib.sha256(previous).hexdigest(), 'same_on_all_heads':True})
(root / (args.master_label + '_bson_binding.json')).write_text(json.dumps(binding, indent=2), encoding='utf-8')
# Recompile and run the exact same BSON program on this round's master head, with isolated output.
source = (root / '6108_A_bson_probe.py').read_text(encoding='utf-8')
assert source.count("out = root / '6108_A_bson_checks'") == 1
source = source.replace("out = root / '6108_A_bson_checks'", "out = root / '" + args.master_label + "_bson_checks'")
source = source.replace(binding['previous_bson_head'], snapshots[0]['head'])
helper = root / (args.master_label + '_bson_probe.py')
helper.write_text(source, encoding='utf-8')
subprocess.run([sys.executable, '-X', 'utf8', str(helper)], check=True)
print('8 actual BSON/model/deployment input files byte-identical on old A and both candidate heads')
