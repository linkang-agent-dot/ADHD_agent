"""Final narrow checks: verdict delta, original media bytes, source-ready ten and own leases."""
import json,hashlib,shutil,subprocess
from pathlib import Path
from collections import Counter
from datetime import datetime
ROOT=Path(__file__).resolve().parent.parent;STAGE=ROOT/'美术资产/交付暂存/A主城_20261119'
snapshot=json.loads((STAGE/'主城判定总账_第4轮.json').read_text(encoding='utf-8'));counter=Counter(r['has_dynamic'] for r in snapshot['records']);assert counter==snapshot['counts']=={'是':434,'否':64,'未确定':429}
delta=[json.loads(p.read_text(encoding='utf-8')) for p in (STAGE/'判定JSON_第4轮LW补充').glob('*.json')];bykey={r['key']:r for r in snapshot['records']}
assert len(delta)==len({r['key'] for r in delta})==348 and all(r['has_dynamic']==bykey[r['key']]['has_dynamic'] for r in delta)
assert all(r.get('gap') for r in snapshot['records'] if r['has_dynamic']=='未确定')
media=json.loads((STAGE/'LastWar雪地主城_原静图/manifest.json').read_text(encoding='utf-8'))
acceptance=STAGE/'leader验收_1948.json'
leader_approved=acceptance.is_file() and json.loads(acceptance.read_text(encoding='utf-8'))['snow_static_approved']==2
for r in media['records']:
    p=Path(r['image']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['image_sha256'] and r['executor_visual_pass'] and r['leader_approved']==leader_approved
    original=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\static_cities')/r['id']/'original_texture.png';assert p.read_bytes()==original.read_bytes()
assert len(media['records'])==2 and Path(media['contact_sheet']).is_file()
ten=STAGE/'LastWar前10原周期取源';ready=json.loads((ten/'validation.json').read_text(encoding='utf-8'));assert ready['source_ready_records']==10 and ready['new_completed_gifs']==0 and ready['all_http_crc_size_checks_passed']
lease=json.loads(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json').read_text(encoding='utf-8-sig'))
own_leases=[s for s,d in lease['devices'].items() if '01a1f32a' in str(d.get('current_owner'))];assert not own_leases
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe';jobs=[]
for job in ['20261119-105606-a2c222','20261119-112045-dcf347']:
    state=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'));assert state['state'] in ['cancelled','passed'];jobs.append({'id':job,'state':state['state']})
result={'at':datetime.now().astimezone().isoformat(),'counts':dict(counter),'delta_json_keys_verified':348,'unresolved_rows_have_reason':429,
    'new_static_png_original_bytes_verified':2,'executor_visual_pass':2,'leader_review_pending':0 if leader_approved else 2,'leader_approved_static':2 if leader_approved else 0,'new_complete_gifs':0,'first_ten_sources_ready':10,
    'own_leases':own_leases,'awm_jobs':jobs,'disk_free_GiB':{drive:round(shutil.disk_usage(drive+':/').free/2**30,2) for drive in ['C','D','E']},
    'shared_gallery_modified':False,'complete_task':False,'remaining':'429 unresolved entries, full-cycle original GIFs, and ten-skin real-device comparison are not complete'}
(STAGE/'第4轮交付核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
