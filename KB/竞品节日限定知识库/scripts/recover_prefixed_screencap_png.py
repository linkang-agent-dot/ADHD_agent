"""Recover PNG bytes after Android screencap diagnostic prefix; never alter image pixels."""
import argparse,hashlib,json,io
from pathlib import Path
from PIL import Image
ap=argparse.ArgumentParser(__doc__);ap.add_argument('source',type=Path);ap.add_argument('destination',type=Path);a=ap.parse_args()
raw=a.source.read_bytes();pos=raw.find(b'\x89PNG\r\n\x1a\n');assert 0<pos<4096
prefix=raw[:pos];assert prefix.startswith(b'[Warning] Multiple displays were found') and b'\x00' not in prefix
body=raw[pos:]
with Image.open(io.BytesIO(body)) as im:im.verify()
assert not a.destination.exists();a.destination.write_bytes(body)
data={'original':str(a.source),'original_sha256':hashlib.sha256(raw).hexdigest(),'prefix_bytes':pos,'prefix':prefix.decode('utf-8',errors='replace'),'recovered':str(a.destination),'recovered_sha256':hashlib.sha256(a.destination.read_bytes()).hexdigest(),'operation':'Lossless PNG byte stream recovery only; original retained; pixels not altered'}
a.destination.with_suffix('.recovery.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(data,ensure_ascii=False))
