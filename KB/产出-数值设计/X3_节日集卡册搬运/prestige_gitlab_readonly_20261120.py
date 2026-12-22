"""Verify GitLab identity and locate the parallel handbook-click fix; never write to GitLab."""
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request
import winreg

token = os.environ.get('GITLAB_TAP4FUN_TOKEN', '')
if not token:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as key:
        token = winreg.QueryValueEx(key, 'GITLAB_TAP4FUN_TOKEN')[0]
assert token, 'No token in process or authorized user environment.'
def get(path, params=None):
    url = 'https://git.tap4fun.com/api/v4/' + path
    if params: url += '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'PRIVATE-TOKEN': token})
    with urllib.request.urlopen(req, timeout=40) as response:
        assert response.status == 200
        return json.load(response)
user = get('user')
print('Verified API identity:', user['username'])
items = []
for term in ['手册', '卡位', '续册']:
    result = get('projects/2859/merge_requests', {'state': 'opened', 'search': term, 'per_page': 30})
    assert isinstance(result, list)
    for row in result:
        if row['iid'] not in {value['iid'] for value in items}:
            items.append({key: row.get(key) for key in ['iid', 'title', 'source_branch', 'target_branch', 'sha', 'web_url', 'draft', 'has_conflicts', 'state']})
target = Path(__file__).resolve().parent / '续册开发_20261120/相关MR_只读核查.json'
target.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(items, ensure_ascii=False, indent=2))
