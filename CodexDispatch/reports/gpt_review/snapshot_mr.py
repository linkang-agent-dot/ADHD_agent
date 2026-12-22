import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

parser = argparse.ArgumentParser()
parser.add_argument('iid', type=int)
parser.add_argument('--expected-head', required=True)
parser.add_argument('--compare', type=int)
parser.add_argument('--label')
parser.add_argument('--compare-label')
args = parser.parse_args()
root = Path(__file__).parent
label = args.label or str(args.iid)
mr, changes = queue.code_changes(args.iid)
assert mr['sha'] == args.expected_head, 'MR head changed'
manifest = {k: mr.get(k) for k in ('iid', 'title', 'state', 'sha', 'merge_commit_sha', 'merged_at', 'diff_refs', 'target_branch')}
manifest['head'] = mr['sha']
manifest['overflow'] = mr.get('overflow')
manifest['files'] = []
for change in changes:
    path = change['new_path']
    if change.get('deleted_file'):
        continue
    result = subprocess.run(['git', '-C', 'C:/x3-project', 'show', f"{mr['sha']}:{path}"], capture_output=True, check=True)
    target = root / f'{label}_source' / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(result.stdout)
    manifest['files'].append({'path': path, 'sha256': hashlib.sha256(result.stdout).hexdigest()})
if args.compare or args.compare_label:
    comparison_label = args.compare_label or str(args.compare)
    baseline = json.loads((root / f'{comparison_label}_snapshot.json').read_text(encoding='utf-8'))
    hashes = {f['path']: f['sha256'] for f in baseline['files']}
    manifest['comparison'] = {'iid': args.compare, 'head': baseline['head'], 'same': [], 'different': []}
    for f in manifest['files']:
        bucket = 'same' if hashes.get(f['path']) == f['sha256'] else 'different'
        manifest['comparison'][bucket].append(f['path'])
(root / f'{label}_snapshot.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({k: v for k, v in manifest.items() if k not in ('files',)}, ensure_ascii=False, indent=2))
