"""只读 GitLab 源码；默认 P2 GS。凭证只从当前环境或本机已配置来源读取。"""
import argparse
import json
import os
import urllib.parse
import urllib.request
import winreg
from pathlib import Path


def read_token():
    name = 'GITLAB_TAP4FUN_TOKEN'
    token = os.environ.get(name)
    if token:
        return token
    for hive, key in ((winreg.HKEY_CURRENT_USER, r'Environment'),
                      (winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment')):
        try:
            with winreg.OpenKey(hive, key) as handle:
                return winreg.QueryValueEx(handle, name)[0]
        except OSError:
            pass
    for path in (Path(r'C:\x3-project\.env'), Path(r'C:\ADHD_agent\.env'), Path.home() / '.env'):
        if path.is_file():
            for line in path.read_text(encoding='utf-8-sig').splitlines():
                if line.startswith(name + '='):
                    return line.split('=', 1)[1].strip().strip('"\'')
    raise RuntimeError('GitLab token is not configured')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', default='1527')
    parser.add_argument('--ref', default='bugfix')
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--path')
    modes.add_argument('--tree')
    modes.add_argument('--search')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    token = read_token()
    base = 'https://git.tap4fun.com/api/v4/projects/' + urllib.parse.quote(args.project, safe='')
    if args.path:
        endpoint = '/repository/files/' + urllib.parse.quote(args.path, safe='') + '/raw'
        params = {'ref': args.ref}
    elif args.tree:
        endpoint = '/repository/tree'
        params = {'ref': args.ref, 'path': args.tree, 'recursive': 'true', 'per_page': '100'}
    else:
        endpoint = '/search'
        params = {'scope': 'blobs', 'search': args.search, 'ref': args.ref, 'per_page': '100'}
    content = []
    page = '1'
    while page:
        if not args.path:
            params['page'] = page
        req = urllib.request.Request(base + endpoint + '?' + urllib.parse.urlencode(params),
                                     headers={'PRIVATE-TOKEN': token})
        with urllib.request.urlopen(req, timeout=60) as response:
            data = response.read()
            page = response.headers.get('X-Next-Page', '') if not args.path else ''
        if args.path:
            payload = data
        else:
            content.extend(json.loads(data))
            payload = json.dumps(content, ensure_ascii=False, indent=2).encode('utf-8')
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(payload)
        print(json.dumps({'output': str(args.output), 'bytes': len(payload), 'ref': args.ref}, ensure_ascii=False))
    else:
        print(payload.decode('utf-8'))


if __name__ == '__main__':
    main()
