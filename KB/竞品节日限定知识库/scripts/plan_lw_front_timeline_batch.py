"""Shortlist our unsubmitted one-director roots from the prior exact source-family scan."""
import json
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(STAGE/'LW_前半_范围与进度.json');owned={r['id']:r for r in scope['records']}
families=read(BASE/'night/front_simple_candidates.json')['remaining_source_families']
rows=[];blocked=[]
for group in families:
    family=group['family']
    if family['directors']!=1 or family['legacy_animation']:continue
    supported=set(family['scripts'])<={'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster'}
    for item in group['records']:
        row=owned[item['id']]
        if row.get('staged_self_review_pass'):continue
        audit=read(ROOT/('美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/'+row['id']+'.json'))
        entry={**row,'source':audit['source'],'component_counts':audit['component_counts'],'scripts':family['scripts']}
        if not supported:
            entry['reason']='Unrestored original scripts: '+str(sorted(set(family['scripts'])-{'SceneLODEffect','ParticleRenderAdjuster','TrailRenderAdjuster'}));blocked.append(entry);continue
        if not audit['component_counts'].get('ParticleSystem'):
            entry['reason']='No source emitter; current stager needs explicit no-emitter schema';blocked.append(entry);continue
        entry['priority']=0 if int(row['id'])<16000 or any(k in (row['name']+' '+row['configured_root']).lower() for k in ['圣诞','万圣','复活','春节','halloween','christmas','xmas','easter','chunjie','shengdan','thanksgiving']) else 1
        rows.append(entry)
rows.sort(key=lambda r:(r['priority'],r['ordinal']))
target=BASE/'night/front_timeline_candidates.json'
target.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'records':rows,'blocked':blocked,'scope':'front172 only; exact source-family proof; does not establish native playback or media quality'},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'eligible':len(rows),'blocked':len(blocked),'first15':[{'id':r['id'],'name':r['name'],'ordinal':r['ordinal']} for r in rows[:15]],'output':str(target)},ensure_ascii=False))
