"""Compact JSON/text/ZIP inspection with output limits; no network or writes."""
import argparse
import json
import re
import zipfile
from pathlib import Path

ap = argparse.ArgumentParser(__doc__)
ap.add_argument('files', type=Path, nargs='+')
ap.add_argument('--match', default='')
ap.add_argument('--limit', type=int, default=18)
args = ap.parse_args()
for path in args.files:
    print('\nFILE', path, 'BYTES', path.stat().st_size)
    if path.suffix == '.apk':
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            selected = [n for n in names if not args.match or re.search(args.match, n, re.I)]
            print('ZIP_MEMBERS', len(names), 'MATCHED', len(selected))
            print('\n'.join(selected[:args.limit]))
        continue
    if path.suffix == '.json':
        obj = json.loads(path.read_text(encoding='utf-8-sig'))
        print('SHAPE', type(obj).__name__, 'KEYS', list(obj)[:15] if isinstance(obj, dict) else len(obj))
        if isinstance(obj, dict) and isinstance(obj.get('items'), list):
            items = [v for v in obj['items'] if not args.match or re.search(args.match, str(v.get('name', '')), re.I)]
            print('ITEMS', len(obj['items']), 'MATCHED', len(items))
            print(json.dumps(items[:args.limit], ensure_ascii=False, indent=2))
        else:
            print(json.dumps(obj, ensure_ascii=False, indent=2)[:7000])
    else:
        lines = path.read_text(encoding='utf-8-sig', errors='replace').splitlines()
        selected = [x[:500] for x in lines if not args.match or re.search(args.match, x, re.I)]
        print('\n'.join(selected[:args.limit]))
