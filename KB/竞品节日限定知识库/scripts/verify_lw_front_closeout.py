"""Check final owned scope, media limits/existence and resource returns without rehashing archived gigabytes."""
import json
from datetime import datetime
from pathlib import Path
stage=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(stage/'LW_前半_范围与进度.json');delegated=set(scope['delegation']['ids']);owned={r['id'] for r in scope['records']}-delegated
assert len(owned)==122 and set(scope['done_ids'])==owned and scope['done_appearances']==115
assert scope['staged_pending_configuration_count']==scope['retained_unstaged_count']==0
selected={}
for name in scope['manifest_sources']:
    p=Path(name);m=read(p)
    for row in m['records']:
        if row.get('qualified') and row.get('ready_for_gallery') and row['id'] in owned:selected[row['id']]=(row,p)
assert set(selected)==owned
rows=[]
for sid,(row,p) in sorted(selected.items()):
    cover=row['cover'];assert 0<cover['bytes']<=3*1024**2 and 0<cover['duration_ms']<=6000 and Path(cover['path']).is_file() and Path(cover['path']).stat().st_size==cover['bytes']
    for key in ['details','original_frames','original_render_frames_mp4']:assert Path(row[key]['path']).is_file(),(sid,key,row[key]['path'])
    if sid in ['16023','16028']:assert row['card_display_note']==row['detail_display_note']=='原资源存在空材质槽·按原样展示'
    rows.append({'id':sid,'name':row['name'],'appearance_id':row['appearance_id'],'manifest':str(p),'key':row['key'],'cover':cover,'leader_verdict':row['leader_verdict']})
jobs=read(stage/'LW_前半_在途作业.json')['jobs'];active=[j['id'] for j in jobs if j.get('backend_state') not in ['passed','failed','cancelled','error','lost']];assert not active
leases=read(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json'))
in_use=[serial for serial,d in leases['devices'].items() if d.get('state')=='in_use' and '01a1f32a' in (d.get('current_owner') or '')];assert not in_use
blocks=read(stage/'LW_前半_阻塞清单.json');assert blocks['retained_active_count']==0
result={'at':datetime.now().astimezone().isoformat(),'scope':'Only this windows retained122; transferred50 belong to receiving window.','approved_configurations':len(rows),'approved_appearances':len({r['appearance_id'] for r in rows}),'pending_review':0,'retained_unstaged':0,'retained_active_blocks':0,'delegated_configurations':len(delegated),'delegated_historical_failures_not_current_status':blocks['delegated_historical_count'],'active_own_jobs':active,'own_devices_in_use':in_use,'max_cover_bytes':max(r['cover']['bytes'] for r in rows),'max_cover_ms':max(r['cover']['duration_ms'] for r in rows),'all_cover_detail_mp4_raw_archives_present':True,'validation_scope':'Fresh counts, limits, file existence and cover bytes; original media/source SHA checks remain in per-item reviews and exact approval receipts, no redundant whole-archive rehash.','records':rows}
(stage/'收口核对_20261120.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='records'},ensure_ascii=False))
