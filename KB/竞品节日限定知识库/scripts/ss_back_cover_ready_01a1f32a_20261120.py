"""Check completed cover bytes during a large asynchronous artifact fetch; never qualifies media."""
import argparse,json,hashlib
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--job',required=True);a=ap.parse_args()
O=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120/导出作业')/a.job/'out';p=O/'manifest.json'
if not p.is_file():print('MANIFEST_PENDING');raise SystemExit(0)
rows=json.loads(p.read_text(encoding='utf-8-sig'))['records'];status=[]
for r in rows:
 f=O/r['cover']['path'];size=f.stat().st_size if f.is_file() else None
 ready=size==r['cover']['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==r['cover']['sha256']
 status.append(dict(id=r['id'],name=r['name'],ready=ready,bytes=size,expected=r['cover']['bytes']))
print(json.dumps(dict(all_covers_ready=all(r['ready'] for r in status),records=status,full_artifact_fetch_not_asserted=True,new_qualified_count=0),ensure_ascii=False))
