"""Record a human-agent visual review after viewing the actual decoded GIF contact, before leader submission."""
import argparse,json
from datetime import datetime
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/D主城特效_20261120/01a1f788'
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);ap.add_argument('--input-id',required=True);ap.add_argument('--cover-start',type=float,default=0);ap.add_argument('--note',required=True);x=ap.parse_args();p=A/(x.id+'_'+x.input_id+'_交付候选.json');d=json.loads(p.read_text(encoding='utf-8'))
assert not d.get('ready_for_gallery') and Path(d['gif_decode_contact']).is_file()
assert d['native_edge_pixels']==0 and d['cover']['duration_ms']<=6000 and d['cover']['bytes']<=3*2**20
d.update(visual_reviewed=True,qualified=True,leader_verdict='PENDING',self_reviewed_at=datetime.now().astimezone().isoformat(),self_review_note=x.note,cover_window_seconds=[x.cover_start,x.cover_start+d['cover']['source_duration_seconds']])
p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(x.id+' SELF_PASS; leader PENDING')
