"""Read-only verification of archived Activity merge evidence and current files."""
import hashlib
import json
import re
from pathlib import Path

root = Path(__file__).parent
report = json.loads((root / 'merge_result.json').read_text(encoding='utf-8'))
verified = {}
for kind, item in report['files'].items():
    raw = (Path(report['repo']) / item['path']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == item['after_sha256'], ('source changed since evidence', kind)
    assert not re.search(rb'^(<<<<<<<|=======|>>>>>>>)', raw, re.M)
    assert hashlib.sha256((root/'snapshots'/(kind+'_write_before.asset')).read_bytes()).hexdigest() == item['before_sha256']
    for side, expected in item['source_sha256'].items():
        assert hashlib.sha256((root/'snapshots'/(kind+'_'+side+'.asset')).read_bytes()).hexdigest() == expected
    merged = item['records']['merged']
    assert len(merged) == 2123
    assert item['counts']['unchanged_preserved'] == 2103
    for side in ('ours', 'theirs'):
        for key, rec in item['records'][side].items():
            assert merged[key] == rec, (kind, side, key)
    if kind == 'Path':
        text = raw.decode('utf-8').replace('\r\n','\n')
        keys = re.findall(r'^    - (?!key:)(.+)$', text, re.M)
        values = re.findall(r'^    - key: (.+)$', text, re.M)
        assert keys == values and len(keys) == len(set(keys)) == 2123
    verified[kind] = {'count':len(merged), 'sha256':item['after_sha256'], 'marker_free':True, 'all_side_values_preserved':True}
assert all(not v for v in report['cross_file_alignment'].values())
assert len(report['changed_resource_chain']) == 20
assert all(v['pass'] for v in report['changed_resource_chain'])
result = {'pass':True,'files':verified,'changed_git_resource_chains':20}
(root/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
