"""Read-only gamelab art/reference lookup for a directly requested review.

Keeps bearer credentials in memory and curl stdin. All downloads go to D:.
Does not start, change or bypass the scheduled night-shift worker.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('action', choices=['me', 'assets', 'entries', 'files', 'download'])
    ap.add_argument('--project', default='')
    ap.add_argument('--query', default='')
    ap.add_argument('--group', default='')
    ap.add_argument('--page', type=int, default=1)
    ap.add_argument('--path', default='')
    ap.add_argument('--asset-id', default='')
    ap.add_argument('--asset-type', default='ui', choices=['3d_model', '2d', 'ui', 'animation', 'vfx', 'level'])
    ap.add_argument('--quiet', action='store_true')
    ap.add_argument('--url', default='')
    ap.add_argument('--max-bytes', type=int, default=0, help='Optional curl hard limit for a small source file')
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(Path('D:/gamelab_cache').resolve()):
        raise SystemExit('Output must be inside D:/gamelab_cache')
    if out.exists():
        raise SystemExit('Evidence already exists; use a new filename')
    key = os.environ.get('GAMELAB_APP_KEY')
    if not key and os.name == 'nt':
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as env:
            key = winreg.QueryValueEx(env, 'GAMELAB_APP_KEY')[0]
    if not key:
        raise SystemExit('GAMELAB_APP_KEY unavailable')
    base = 'https://gamelab.tap4fun.com'
    params = {}
    if args.action == 'me':
        endpoint = '/api/me'
    elif args.action == 'assets':
        endpoint = f'/api/projects/{args.project}/assets/{args.asset_type}'
        params = {'page': str(args.page)}
        if args.query:
            params['q'] = args.query
        if args.group:
            params['group'] = args.group
    elif args.action == 'files':
        endpoint = f'/api/projects/{args.project}/assets/{args.asset_type}/files'
        params = {'id': args.asset_id}
    elif args.action == 'entries':
        endpoint = f'/api/projects/{args.project}/entries'
        if args.path:
            params['path'] = args.path
    else:
        endpoint = args.url.removeprefix(base)
        if not endpoint.startswith('/api/game-files/'):
            raise SystemExit('Only observed /api/game-files/ URLs may be downloaded')
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ['curl.exe', '-sS', '--fail-with-body', '--location',
           '--connect-timeout', '20', '--max-time', '90', '-H', '@-',
           '-o', str(out), '-w', '%{json}']
    if args.max_bytes:
        assert args.action == 'download' and 0 < args.max_bytes <= 4 * 2**20
        cmd.extend(['--max-filesize', str(args.max_bytes)])
    if params:
        cmd.append('-G')
        for k, v in params.items():
            cmd.extend(['--data-urlencode', f'{k}={v}'])
    cmd.append(base + endpoint)
    result = subprocess.run(cmd, input='Authorization: Bearer ' + key + '\n',
                            capture_output=True, text=True, encoding='utf-8',
                            errors='replace', timeout=100)
    try:
        curl_meta = json.loads(result.stdout)
    except ValueError:
        curl_meta = {}
    receipt = {'at': datetime.now().astimezone().isoformat(), 'endpoint': endpoint,
               'params': params, 'http': curl_meta.get('http_code'),
               'exit': result.returncode, 'seconds': curl_meta.get('time_total'),
               'bytes': out.stat().st_size if out.exists() else 0, 'output': str(out),
               'error': result.stderr.strip()}
    out.with_suffix(out.suffix + '.receipt.json').write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False))
    if result.returncode:
        if out.exists():
            print(out.read_text(encoding='utf-8', errors='replace')[:1200])
        raise SystemExit(result.returncode)
    if args.action != 'download':
        data = json.loads(out.read_text(encoding='utf-8'))
        print('shape=' + type(data).__name__)
        if isinstance(data, dict):
            print('keys=' + ','.join(data.keys()))
            if args.action == 'me':
                print('authenticated=true')
            elif not args.quiet:
                print(json.dumps({'total': data.get('total'), 'assembled': data.get('assembled'),
                                  'groups': data.get('groups'), 'items': data.get('items', [])},
                                 ensure_ascii=False)[:18000])
            else:
                print(json.dumps({'total': data.get('total'), 'assembled': data.get('assembled'),
                                  'count': len(data.get('items', [])),
                                  'groups': data.get('groups', [])[:18]}, ensure_ascii=False)[:2500])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
