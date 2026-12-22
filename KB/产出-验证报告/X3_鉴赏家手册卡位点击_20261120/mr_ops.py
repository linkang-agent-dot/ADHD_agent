"""Task-scoped, idempotent MR creation/readback. Never merges or publishes DLC."""
import argparse
import json
import os
import time
from pathlib import Path
import urllib.parse
import urllib.request
import winreg

ROOT = Path(__file__).parent
API = 'https://git.tap4fun.com/api/v4'


def token():
    value = os.environ.get('GITLAB_TAP4FUN_TOKEN')
    if value:
        return value
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as key:
        return winreg.QueryValueEx(key, 'GITLAB_TAP4FUN_TOKEN')[0]


def request(method, route, body=None):
    headers = {'PRIVATE-TOKEN': token()}
    data = None
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode('utf-8')
        headers['Content-Type'] = 'application/json; charset=utf-8'
    req = urllib.request.Request(API + route, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode('utf-8'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('phase', choices=['auth', 'create', 'verify'])
    a = ap.parse_args()
    if a.phase == 'auth':
        user = request('GET', '/user')
        print(json.dumps({'status': 200, 'username': user['username'], 'id': user['id']}))
    else:
        states = []
        for tag, target in [('master', 'master'), ('df', 'dev_festival')]:
            branch = f'fix/cardbook-handbook-click-{tag}-20261120'
            route = '/projects/2859/merge_requests'
            found = request('GET', route + '?' + urllib.parse.urlencode({'source_branch': branch, 'state': 'opened'}))
            found = [m for m in found if m['target_branch'] == target]
            assert len(found) <= 1
            if found:
                mr = found[0]
            elif a.phase == 'create':
                body = {'source_branch': branch, 'target_branch': target,
                        'title': f'X3NEW-修复鉴赏家手册藏品卡位点击详情（{target}）',
                        'description': (ROOT / f'mr-{tag}.md').read_text(encoding='utf-8'),
                        'remove_source_branch': False}
                if tag == 'master':
                    users = request('GET', '/users?username=zhangli')
                    if len(users) == 1:
                        body['assignee_id'] = users[0]['id']
                mr = request('POST', route, body)
            else:
                raise RuntimeError('MR missing: ' + branch)
            mr = request('GET', route + '/' + str(mr['iid']))
            (ROOT / f'mr-{tag}-readback.json').write_text(json.dumps(mr, ensure_ascii=False, indent=2), encoding='utf-8')
            for attempt in range(8):
                diffs = request('GET', route + '/' + str(mr['iid']) + '/diffs?per_page=100')
                if diffs:
                    break
                time.sleep(1)
            expected = 'client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
            assert len(diffs) == 1 and diffs[0]['new_path'] == expected
            assert mr['state'] == 'opened' and mr.get('merged_at') is None
            (ROOT / f'mr-{tag}-readback.json').write_text(json.dumps(mr, ensure_ascii=False, indent=2), encoding='utf-8')
            (ROOT / f'mr-{tag}-diffs.json').write_text(json.dumps(diffs, ensure_ascii=False, indent=2), encoding='utf-8')
            states.append({k: mr.get(k) for k in ('iid', 'web_url', 'sha', 'source_branch', 'target_branch', 'state', 'detailed_merge_status', 'has_conflicts', 'assignee')})
        print(json.dumps(states, ensure_ascii=False))
