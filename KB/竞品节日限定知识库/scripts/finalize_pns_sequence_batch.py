"""Publish batch status only after matching local/online checks of the current page."""
import hashlib,json
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
html=CACHE/'demo/index.html';digest=hashlib.sha256(html.read_bytes()).hexdigest()
paths=[CACHE/'pns_sequence_full_verification_20261119/verification.json',CACHE/'pns_sequence_full_verification_20261119/online-verification.json',CACHE/'pns_sequence_verification_20261119/verification.json',CACHE/'pns_sequence_verification_20261119/online-verification.json']
for p in paths:
    d=json.loads(p.read_text(encoding='utf-8'));assert d['result']=='PASS'
    assert d['views'][0]['tested_targets'][str(html)]==digest
    if 'full_verification' in str(p):assert d['copy_binding_checked'] and d['company_gate_positive_and_negative']
    else:assert d['frames']==8 and d['cycle_seconds']==.8 and d['copy_resource']=='army'
candidate=CACHE/'puzzles_and_survival/march_motion/default_infantry_candidate/candidate.json'
d=json.loads(candidate.read_text(encoding='utf-8'));d.update(status='published_online_verified',verified_at=datetime.now().astimezone().isoformat(),web_verification=str(paths[-1]),full_regression_verification=str(paths[1]),gui_evidence=str(ROOT/'美术资产/网页验收_P&S初始行军GIF/gui-evidence.json'))
for p in [candidate,ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json']:p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
p=ROOT/'美术资产/动态外显_分工进度.json';raw=p.read_text(encoding='utf-8');s=json.loads(raw)
s.update(updated_at=datetime.now().astimezone().isoformat(),pns_default_sequence_status='published_online_verified_8frames_0.8s',pns_default_sequence_online_verification=str(paths[-1]),original_resource_gif_game_counts={'last_asylum':4,'puzzles_and_survival':1},original_resource_gif_total=5,original_resource_gif_total_frames=624,pns_city_sequence_audit=str(ROOT/'美术资产/P&S_主城序列帧候选核查_20261119.json'))
assert p.read_text(encoding='utf-8')==raw;p.write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'result':'PASS','published_source_gifs':5,'LA_frames':616,'PNS_frames':8,'native_client_mp4_added':0,'source_html_sha256':digest},ensure_ascii=False))
