"""Count first successful visual reviews in a time window, separately from approval."""
import argparse,json
from datetime import datetime
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--start',required=True);ap.add_argument('--end',required=True);args=ap.parse_args()
start=datetime.fromisoformat(args.start);end=datetime.fromisoformat(args.end);assert start.tzinfo and end.tzinfo and start<end
stage=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(stage/'LW_前半_范围与进度.json');owned={r['id'] for r in scope['records']};first={}
for p in stage.glob('LastWar*/视觉核验*.json'):
    review=read(p);at=datetime.fromisoformat(review['at']);sid=review['id'];m=read(p.parent/'manifest.json')
    if review.get('leader_rejected'):continue
    for row in m['records']:
        if row['id'] not in owned or row.get('appearance_id',row['id'])!=sid or not row.get('qualified'):continue
        record={'id':row['id'],'appearance_id':sid,'at':review['at'],'review':str(p)}
        if row['id'] not in first or at<datetime.fromisoformat(first[row['id']]['at']):first[row['id']]=record
selected=[r for r in first.values() if start<=datetime.fromisoformat(r['at'])<end]
print(json.dumps({'start':args.start,'end':args.end,'new_A_static':0,'new_A_GIF_configurations':len(selected),'new_A_GIF_appearances':len({r['appearance_id'] for r in selected}),'B_this_window':0,'C_this_window':0,'approved_total_configurations':scope['done_configurations'],'approved_total_appearances':scope['done_appearances'],'self_review_pending_configurations':scope['staged_pending_configuration_count'],'records':sorted(selected,key=lambda r:r['at']),'scope':'Counts use first successful per-item visual review time; input/source/recording completion is excluded. Older first-batch media use their canonical audit, not these per-item files.'},ensure_ascii=False,indent=2))
