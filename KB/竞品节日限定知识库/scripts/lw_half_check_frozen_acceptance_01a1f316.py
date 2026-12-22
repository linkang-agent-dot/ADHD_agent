"""Regression: acceptance metadata refresh cannot mutate frozen submissions or media selection."""
import hashlib,json,subprocess,sys
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frozen={}
for p in [*A.glob('*/manifest.json'),*A.glob('*/*/manifest.json')]:
 m=read(p)
 if m.get('review_batch_frozen') or m.get('sealed_at'):frozen[str(p)]=sha(p)
before=read(A/'manifest.json');media=lambda m:{r['id']:{k:r[k]['sha256'] for k in ('cover','details','original_frames','original_render_frames_mp4')} for r in m['records']}
snapshot={'at':datetime.now().astimezone().isoformat(),'frozen':frozen,'media':media(before),'accepted':before['leader_accepted_count']}
(A/'源审计/0352_冻结刷新回归_前.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(R/'scripts/lw_half_leader_acceptance_01a1f316_20261120.py')],check=True,capture_output=True,encoding='utf-8')
after=read(A/'manifest.json');assert after['leader_accepted_count']==before['leader_accepted_count']==155 and media(after)==media(before)
assert all(sha(Path(p))==digest for p,digest in frozen.items())
assert read(A/'最终报审_38ID_0205/报审封存.json')['manifest_sha256']==sha(A/'最终报审_38ID_0205/manifest.json')
result={'at':datetime.now().astimezone().isoformat(),'result':'PASS','frozen_manifest_count':len(frozen),'frozen_manifests_byte_identical':True,'all_media_selection_unchanged':True,'approved_count':155,'pending_count':after['leader_final_release_pending']}
(A/'源审计/0352_冻结刷新回归.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
