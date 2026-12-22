"""After original-code build, restore every backed-up byte again; keep all evidence."""
import json,hashlib,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from prestige_runtime_20261120 import OWNER,SESSION
root=Path(__file__).parent;main=Path(r'C:\x3-project')
assert json.loads(OWNER.read_text(encoding='utf-8'))['current_owner']==SESSION
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'))
changed=[]
def needs_restore(entry):
    rel,b=entry
    p=main/rel
    if not b['exists']:
        assert not p.exists(),rel
        return None
    return rel if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=b['sha256'] else None
# Read-only hashing parallelizes independent files; all writes stay sequential.
with ThreadPoolExecutor(max_workers=8) as pool: changed=[rel for rel in pool.map(needs_restore,baseline.items()) if rel]
for rel in changed:
    b=baseline[rel];p=main/rel
    src=root/'original'/rel;assert hashlib.sha256(src.read_bytes()).hexdigest()==b['sha256']
    shutil.copyfile(src,p)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256']
(root/'post-build-byte-restoration.json').write_text(json.dumps({'baseline_files_checked':len(baseline),'restored_after_original_build':changed,'all_existing_files_exact':True,'all_test_only_files_absent':True},indent=2),encoding='utf-8')
print('Post-build full byte verification passed',len(baseline),'restored',len(changed))
