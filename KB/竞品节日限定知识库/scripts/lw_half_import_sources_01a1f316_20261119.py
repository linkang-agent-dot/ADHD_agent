import json,hashlib,shutil,zlib,argparse
from pathlib import Path
D=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\half_01a1f316')
ap=argparse.ArgumentParser();ap.add_argument('--source',default='source_remote_r1');ap.add_argument('--source-path',type=Path);ap.add_argument('--destination',default='original_cdn_retry2');a=ap.parse_args()
assert '/' not in a.source and '\\' not in a.source and '/' not in a.destination and '\\' not in a.destination
source=a.source_path if a.source_path else D/a.source/'out';assert source.is_dir();dest=D/a.destination;dest.mkdir(exist_ok=True)
count=0
for p in source.glob('*.bundle'):
 receipt=p.with_suffix('.bundle.receipt.json');r=json.loads(receipt.read_text(encoding='utf-8'));raw=p.read_bytes()
 assert r['accepted'] and r['http']==200 and len(raw)==r['expected_bytes'] and zlib.crc32(raw)==r['expected_crc32'] and hashlib.sha256(raw).hexdigest()==r['sha256']
 target=dest/p.name;assert not target.exists();shutil.copyfile(p,target);shutil.copyfile(receipt,target.with_suffix('.bundle.receipt.json'));count+=1
print(json.dumps({'imported':count,'destination':str(dest),'source_bytes_validated':True}))
