"""Publish only fresh online-verified capture counts to the shared handoff index."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--verification',type=Path,default=CACHE/'city_client_verification/online-verification.json');a=ap.parse_args()
proof=json.loads(a.verification.read_text(encoding='utf-8'));assert proof['online'] is True and proof['result']=='PASS'
target=CACHE/'demo/index.html';actual=hashlib.sha256(target.read_bytes()).hexdigest()
assert proof['views'][0]['tested_targets'][str(target)]==actual,'Online proof predates current local page; wait for fresh verification'
case=ROOT/'美术资产/LA_真机展示/原客户端续取证'
ids=sorted(k.rsplit('-',1)[-1] for k in proof['original_client_previews'])
still_ids=sorted(k.rsplit('-',1)[-1] for k in proof.get('original_client_stills',{}))
stills=[json.loads((case/f'原客户端截图_{ident}.json').read_text(encoding='utf-8')) for ident in still_ids]
assert all(r['reviewed'] and r['accepted_as_screenshot'] and not r['accepted_as_video'] for r in stills)
records=[json.loads((case/f'原客户端实拍_{ident}.json').read_text(encoding='utf-8')) for ident in ids]
assert all(r.get('accepted') is True and r['reviewed'] is True for r in records)
leases=json.loads(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json').read_text(encoding='utf-8-sig'))['devices']
active=leases['5a6cd7d3']['state']=='in_use';cities=sum(int(i)<2000 for i in ids);auras=sum(2000<=int(i)<3000 for i in ids);plates=sum(3000<=int(i)<4000 for i in ids)
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'];lookup={r['key'].rsplit('-',1)[-1]:r for r in index if r['key'].startswith('last_asylum-skin-')}
kind_counts={kind:sum(lookup[i]['kind']==kind for i in ids) for kind in dict.fromkeys(lookup[i]['kind'] for i in ids)}
summary='、'.join(f'{kind}{count}' for kind,count in kind_counts.items())
p=ROOT/'美术资产/动态外显_分工进度.json';raw=p.read_text(encoding='utf-8');data=json.loads(raw)
data.update(updated_at=datetime.now().astimezone().isoformat(),la_original_client_results=records,la_original_client_verified_count=len(ids),la_original_client_city_count=cities,la_original_client_aura_count=auras,la_original_client_nameplate_count=plates,la_original_client_online_verification=str(a.verification),la_original_client_devices_released=all(leases[s]['state']=='released' for s in ['5a6cd7d3','R5CR30YEZ2F']),la_original_client_lease={k:leases['5a6cd7d3'].get(k) for k in ['state','current_owner','started_at','request','expected_return','receipt']})
data['la_original_client_kind_counts']=kind_counts
data['la_original_client_verified_still_count']=len(stills)
data['la_original_client_verified_stills']=stills
for stream in data.get('streams',[]):
    if stream.get('owner')=='la_device_presentation':stream.update(status='original_client_verified_expanding' if active else 'original_client_verified_device_released',confirmed=f'线上已核原客户端{summary}；原四目标4/4；616资源GIF另计。OnePlus'+('登记使用中' if active else '本窗口登记已释放，后台另以AWM为准')+'；S21旧LA包03:35核当时不存在，现态未重核，本轮未卸载。')
assert p.read_text(encoding='utf-8')==raw,'Shared progress changed concurrently; reread before writing'
p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'online_verified_total':len(ids),'cities':cities,'auras':auras,'nameplates':plates,'oneplus_in_use':active,'proof':str(a.verification)},ensure_ascii=False))
