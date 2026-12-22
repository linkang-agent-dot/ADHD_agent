"""Download selected files from an observed entries or asset-files response, serially."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

p = argparse.ArgumentParser(__doc__)
p.add_argument('--index', type=Path, required=True)
p.add_argument('--names', nargs='+', required=True)
p.add_argument('--out-dir', type=Path, required=True)
a = p.parse_args()
sys.stdout.reconfigure(encoding='utf-8')
data = json.loads(a.index.read_text(encoding='utf-8'))
assert isinstance(data, dict)
records = data.get('items') if isinstance(data.get('items'), list) else data.get('files')
assert isinstance(records, list), 'Expected entries.items or asset detail.files'
items = {x.get('name', x.get('path')): x for x in records if not x.get('dir')}
assert all(n in items for n in a.names), [n for n in a.names if n not in items]
assert a.out_dir.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
reader = Path(__file__).with_name('gamelab_ui_read.py')
for name in a.names:
    out = a.out_dir / name
    if out.exists():
        receipt = out.with_suffix(out.suffix + '.receipt.json')
        prior = json.loads(receipt.read_text(encoding='utf-8')) if receipt.is_file() else {}
        assert prior.get('http') == 200 and prior.get('exit') == 0 and prior.get('bytes') == out.stat().st_size
        print(json.dumps({'file': name, 'status': 'reused', 'bytes': out.stat().st_size}))
        continue
    run = subprocess.run([sys.executable, '-X', 'utf8', str(reader), 'download', '--url', items[name]['url'], '--out', str(out)],
                         capture_output=True, encoding='utf-8', errors='replace')
    print(run.stdout[:1200])
    if run.returncode:
        print(run.stderr[:600])
        raise SystemExit(run.returncode)
