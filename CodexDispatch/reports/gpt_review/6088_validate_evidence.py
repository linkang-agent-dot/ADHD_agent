import hashlib
import json
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

root = Path(__file__).parent
snapshot = json.loads((root / '6088_snapshot.json').read_text(encoding='utf-8'))
context = json.loads((root / '6088_context.json').read_text(encoding='utf-8'))
client = json.loads((root / '6088_client_checks/manifest.json').read_text(encoding='utf-8'))
results = json.loads((root / '6088_client_checks/results.json').read_text(encoding='utf-8'))
expected = {f['path']: f['sha256'] for f in snapshot['files'] + context['files']}
for f in client['sources']:
    assert f['sha256'] == expected[f['path']], 'fixture not bound to reviewed source'
    assert hashlib.sha256((root / '6088_source' / f['path']).read_bytes()).hexdigest() == f['sha256']
assert client['compile_exit'] == client['run_exit'] == 0 and client['source_unchanged_during_run']
assert results['passed'] == 45 and results['failed'] == 0
assert 'PASS_TOTAL 10' in (root / '6088_server_checks/run.log').read_text(encoding='utf-8')
mr = queue.get(f'/projects/{queue.PROJ}/merge_requests/6088')
evidence = {'reviewed_head': snapshot['head'], 'current_head': mr['sha'], 'head_unchanged': mr['sha'] == snapshot['head'], 'state': mr['state'], 'draft': mr.get('draft', mr.get('work_in_progress')), 'client_passed': 45, 'server_payment_tail_passed': 10, 'client_sources_match_head': True, 'context_ancestors': context['ancestors']}
(root / '6088_validation.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(evidence, ensure_ascii=False, indent=2))
