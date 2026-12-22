"""Explicitly record actual-GIF self review for the next10, no leader approval implied."""
import json
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a'
accepted=[]
def add(sid,batch,note,warnings=None):accepted.append(dict(id=sid,batch=batch,visual_note=note,warnings=warnings or []))
add('29200086','own_legacy86_r9','Actual GIF reviewed: complete Christmas tree/city, original star motion and clean background. Original enabled Default autoplay retained; six-second original interval, no map-loop assertion.')
add('29200087','own_unknown4_r9','Actual GIF reviewed: complete upgraded Christmas tree/city, source snow/light particles visible, clean background. Default prefab Night state retained, no world day/night switching.')
add('29200025','own_unknown25_post','Actual GIF reviewed: complete Christmas city/Santa/chimney action, original20s source interval and original controller transitions. The .9765625 sampled span is explained by exact original ExitTime1 source/clock proof, no forced replay.')
add('29200920','own_fxquality7_r10_mac','Actual GIF reviewed at four times: complete gold statue/city base, original glow/sparks and clean background. Source uninitialized FX manager automatic Play2 branch; not game map-quality equivalence.')
add('29200921','own_fx921_tight6','Actual new GIF reviewed: gold archer/city identifiable after selecting native frames54–125, full foreground retained. Tightest6s window improves linear display scale1.4196x. Original60s source retained, no pixel removed or speed changed. Still small; keep retake warning.',['主体偏小·待重取景'])
add('29201317','own_fxquality7_r10_mac','Actual GIF reviewed: rainforest character/platform and foliage complete, original motion visible, clean background. Source FX automatic/default-manager branch only.')
add('29201373','own_fxquality7_r10_mac','Actual GIF reviewed: original water figure/fountain and bubble phase visible and complete, clean background. Original disabled FX component state retained, no host enabling or manual playback.')
add('29201456','own_fxquality7_r10_mac','Actual GIF reviewed: complete green dragon wings/body and blue portal, original pose/light changes, no clipping or error magenta.')
add('29201544','own_fxquality7_r10_mac','Actual GIF reviewed: red/pink airship and workshop platform complete, source exhaust and neon effects visible, clean background.')
add('29201549','own_fxquality7_r10_mac','Actual GIF reviewed: purple/blue airship and workshop platform complete, source exhaust and neon effects visible, clean background.')
assert len(accepted)==len({r['id'] for r in accepted})==10
p=D/'第五批10_实际GIF自验.json';assert not p.exists();p.write_text(json.dumps(dict(reviewed_at=datetime.now().astimezone().isoformat(),visual_review='passed',accepted=accepted,leader_approval='pending',ready_for_gallery=False,scope='Self visual acceptance only. Native original media/provenance and full artifacts are rechecked by the freezer. Exact original scope notes remain on cards/details.'),ensure_ascii=False,indent=2),encoding='utf-8');print(p)
