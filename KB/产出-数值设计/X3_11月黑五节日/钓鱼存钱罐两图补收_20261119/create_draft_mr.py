from pathlib import Path
import json
import runpy
from urllib.parse import urlencode

p = Path(__file__).parent
helper = p.parent / '11-19合集_master_20261119' / 'mr_preflight.py'
m = runpy.run_path(str(helper))['api_module']()
project = m._req('GET', m.API + '/projects/2859')
assert project['id'] == 2859
source = 'fix/fishing-piggy-pathloaded-df-20261119'
endpoint = m.API + '/projects/2859/merge_requests'
existing = m._req('GET', endpoint + '?' + urlencode({'source_branch': source, 'state': 'opened'}))
assert isinstance(existing, list)
if existing:
    assert len(existing) == 1
    mr = existing[0]
else:
    mr = m._req('POST', endpoint, {
        'source_branch': source,
        'target_branch': 'dev_festival',
        'title': 'Draft: X3NEW-钓鱼存钱罐两图补收（待真实生成BuildConfig）',
        'description': (p / 'df_mr_description.md').read_text(encoding='utf-8'),
        'remove_source_branch': False,
    })
result = {k: mr.get(k) for k in ['iid', 'web_url', 'state', 'draft', 'sha', 'source_branch', 'target_branch']}
(p / 'df_mr_receipt.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
