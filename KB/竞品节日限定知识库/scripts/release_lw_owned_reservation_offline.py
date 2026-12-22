"""Release only our idle local reservation during a proven coordinator outage; no backend call."""
import json,re
from pathlib import Path
from datetime import datetime,timezone,timedelta
P=Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json')
OWNER='主城Codex01a1f32a / LW原资源夜班';SERIAL='R52N91BQZ0X'
OUT=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night\reservation_return_network_blocked.json')
raw=P.read_text(encoding='utf-8-sig');before=json.loads(raw);d=before['devices'][SERIAL];assert d['state']=='in_use' and d['current_owner']==OWNER
stamp=datetime.now(timezone(timedelta(hours=8))).isoformat()
receipt={'at':stamp,'serial':SERIAL,'owner':OWNER,'operation':'release_own_local_reservation_only','backend_called_or_modified':False,
    'last_observed_own_job':'20261119-121111-fcda97','last_observed_state':'passed','last_observed_finished_utc':'2026-11-19T12:11:28.459Z',
    'observation_source':'AWM status JSON returned in this session before network outage; not a fresh backend query',
    'network_evidence':'DNS awm.tap4fun.com=172.20.160.16; root HTTPS TCP connection timed out after5s; fetch/verify/log TLS timeouts',
    'physical_device_current_state':'unverified; next borrower must check fresh AWM devices','viewer_uninstall_receipt':'not yet retrieved; producer finally requests own-package uninstall',
    'source_artifacts':'await AWM fetch after coordinator connectivity recovers'}
OUT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
d.update(state='released',current_owner=None,started_at=None,request=None,expected_return=None,receipt=str(OUT))
match=re.search('"'+re.escape(SERIAL)+r'"\s*:\s*',raw);start=match.end();_,length=json.JSONDecoder().raw_decode(raw[start:]);end=start+length
block=json.dumps(d,ensure_ascii=False,indent=1).replace('\n','\n  ');updated=raw[:start]+block+raw[end:]
match=re.search(r'"history"\s*:\s*',updated);start=match.end();history,length=json.JSONDecoder().raw_decode(updated[start:]);end=start+length
record={'at':stamp,'serial':SERIAL,'owner':OWNER,'state_after':'released','scope':'own_local_reservation_only_network_outage','receipt':str(OUT),'backend_untouched':True}
insert=(',' if history else '')+'\n  '+json.dumps(record,ensure_ascii=False)+'\n '
updated=updated[:end-1]+insert+updated[end-1:];after=json.loads(updated)
assert all(after['devices'][s]==v for s,v in before['devices'].items() if s!=SERIAL)
assert P.read_text(encoding='utf-8-sig')==raw,'Concurrent lease update; reread before retry'
P.write_text(updated,encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
