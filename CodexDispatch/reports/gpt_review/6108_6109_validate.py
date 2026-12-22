import hashlib
import json
from pathlib import Path
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue
root = Path(__file__).parent
context = json.loads((root / '6108_6109_context.json').read_text(encoding='utf-8'))
output = {'identical_change_lines': all(context['identical_change_lines'].values()), '6102_in_master_base': context.get('gp_only_web_6102_is_ancestor_of_6108_base'), 'mrs': []}
for iid in (6108, 6109):
    snapshot = json.loads((root / f'{iid}_snapshot.json').read_text(encoding='utf-8'))
    expected = {f['path']: f['sha256'] for f in snapshot['files'] + context['mrs'][str(iid)]['context']}
    manifest = json.loads((root / f'{iid}_checks/manifest.json').read_text(encoding='utf-8'))
    results = json.loads((root / f'{iid}_checks/results.json').read_text(encoding='utf-8'))
    for source in manifest['sources']:
        assert source['sha256'] == expected[source['path']]
        assert hashlib.sha256((root / f'{iid}_source' / source['path']).read_bytes()).hexdigest() == source['sha256']
    for name, digest in manifest['fixtures'].items():
        assert digest == expected[f'qa/CouponPrePayCancellation/{name}']
    assert manifest['compile_exit'] == manifest['run_exit'] == 0 and manifest['source_unchanged_during_run']
    assert results['passed'] == 23 and results['failed'] == 0
    extra = json.loads((root / f'{iid}_extra_checks/evidence.json').read_text(encoding='utf-8'))
    assert extra['source_sha256'] == expected['server/GameServer.Hotfix/PlayerMeta/Gift/GiftMeta.CouponPack.cs']
    assert extra['observed_cold_state_loss_risk'] and extra['compile_exit'] == extra['run_exit'] == 0
    current = queue.get(f'/projects/{queue.PROJ}/merge_requests/{iid}')
    output['mrs'].append({'iid': iid, 'reviewed_head': snapshot['head'], 'current_head': current['sha'], 'head_unchanged': snapshot['head'] == current['sha'], 'state': current['state'], 'draft': current.get('draft', current.get('work_in_progress')), 'author_suite_passed': 23, 'supplemental_risk_observed': True, 'source_fingerprints_passed': True})
(root / '6108_6109_validation.json').write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(output, ensure_ascii=False, indent=2))
