"""Serial, read-only gamelab transfer. Key stays in memory and curl stdin.

python -X utf8 scripts/gamelab_read.py list wos meta --out evidence/20261116/wos_meta.json
python -X utf8 scripts/gamelab_read.py file /api/game-files/wos/apk/base.apk --out D:/gamelab_cache/wos/probe_20261116/base.apk
Add --head to save HTTP headers only. Never downloads game packages onto C:.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode


def main():
    ap = argparse.ArgumentParser(__doc__)
    ap.add_argument('action', choices=('projects', 'list', 'file'))
    ap.add_argument('target', nargs='?', default='', help='project dir for list, API file URL for file; omitted for projects')
    ap.add_argument('path', nargs='?', default='')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--head', action='store_true')
    args = ap.parse_args()
    now = datetime.now().astimezone()
    assert now.hour >= 21 or now.hour < 9 or (now.hour == 9 and now.minute < 30), 'Outside night shift'
    cutoff = now.replace(hour=9, minute=30, second=0, microsecond=0)
    if now >= cutoff:
        cutoff += timedelta(days=1)
    key = os.environ.get('GAMELAB_APP_KEY')
    if not key and os.name == 'nt':
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as env:
            key = winreg.QueryValueEx(env, 'GAMELAB_APP_KEY')[0]
    if not key:
        raise SystemExit('GAMELAB_APP_KEY is unavailable in process/User environment')
    out = args.out.resolve()
    if args.action == 'file':
        assert args.target.startswith('/api/game-files/'), 'Only observed game-files URLs allowed'
        url = 'https://gamelab.tap4fun.com' + args.target
        assert out.is_relative_to(Path('D:/gamelab_cache').resolve()), 'Files must stay in D:/gamelab_cache'
    elif args.action == 'projects':
        assert not args.target and not args.path and not args.head
        url = 'https://gamelab.tap4fun.com/api/projects'
    else:
        assert args.target, 'list requires a project directory'
        url = 'https://gamelab.tap4fun.com/api/projects/' + quote(args.target, safe='') + '/entries'
        if args.path:
            url += '?' + urlencode({'path': args.path})
    assert not out.exists(), 'Refusing to overwrite existing evidence: ' + str(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    budget = max(1, min(1200, int((cutoff - now).total_seconds())))
    cmd = ['curl.exe', '--silent', '--show-error', '--fail', '--location',
           '--connect-timeout', '20', '--max-time', str(budget),
           '-H', '@-', '-o', str(out), '-w', '%{json}']
    if args.head:
        cmd.append('--head')
    cmd.append(url)
    result = subprocess.run(cmd, input='Authorization: Bearer ' + key + '\n',
                            capture_output=True, text=True, encoding='utf-8', errors='replace',
                            timeout=budget + 5)
    try:
        data = json.loads(result.stdout)
    except ValueError:
        data = {}
    receipt = {'at_start': now.isoformat(timespec='seconds'),
               'at_end': datetime.now().astimezone().isoformat(timespec='seconds'),
               'action': args.action, 'project_or_file': args.target, 'path': args.path,
               'head': args.head, 'output': str(out), 'exit': result.returncode,
               'http': data.get('http_code'), 'bytes_downloaded': data.get('size_download'),
               'seconds': data.get('time_total'), 'error': result.stderr.strip()}
    out.with_name(out.name + '.receipt.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False))
    if result.returncode:
        raise SystemExit(result.returncode)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
