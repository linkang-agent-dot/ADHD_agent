import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).parent
REPO = 'C:/x3-project'
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

for iid in (5908, 5948, 5957):
    mr, changes = queue.code_changes(iid)
    snapshot = ROOT / f'{iid}_source'
    snapshot.mkdir(exist_ok=True)
    manifest = {'iid': iid, 'head': mr['sha'], 'diff_refs': mr.get('diff_refs'), 'files': []}
    for change in changes:
        path = change['new_path']
        if change.get('deleted_file'):
            continue
        result = subprocess.run(['git', '-C', REPO, 'show', f"{mr['sha']}:{path}"], capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stderr.decode('utf-8', errors='replace'))
        target = snapshot / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(result.stdout)
        manifest['files'].append({'path': path, 'sha256': hashlib.sha256(result.stdout).hexdigest()})
    (ROOT / f'{iid}_snapshot.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(iid, mr['sha'], len(manifest['files']))

left = json.loads((ROOT / '5948_snapshot.json').read_text(encoding='utf-8'))
right = json.loads((ROOT / '5957_snapshot.json').read_text(encoding='utf-8'))
left_hashes = {f['path']: f['sha256'] for f in left['files']}
for f in right['files']:
    if left_hashes.get(f['path']) != f['sha256']:
        print('DIFFERENT', f['path'])
