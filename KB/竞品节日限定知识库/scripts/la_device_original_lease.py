import argparse,json,re,subprocess
from datetime import datetime,timedelta,timezone
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--release',action='store_true');ap.add_argument('--receipt');ap.add_argument('--extend',action='store_true');ap.add_argument('--owner',default='夜班Codex01a1e443 / la_device_presentation 原LA续取证');ap.add_argument('--serial',default='5a6cd7d3');ap.add_argument('--request');ap.add_argument('--ended-job',help='Clear only our local registration after this own device job is terminal; never touch another backend job.');ap.add_argument('--expired-reservation-only',action='store_true',help='Clear only this owners expired local registration; never release or cancel a backend device job.');args=ap.parse_args();assert not(args.release and args.extend)
p=Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json');awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe';serial=args.serial;owner=args.owner
assert serial=='5a6cd7d3' or args.request,'Explicit scope is required for other registered Android phones'
raw=p.read_text(encoding='utf-8-sig');before=json.loads(raw);assert serial in before['devices'],'Only explicitly registered devices may be borrowed';d=before['devices'][serial];assert d.get('platform')=='android'
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'));device=next(x for x in devices if x['serial']==serial);ready=device['status'] in ('ready','asleep') and not device.get('job')
now=datetime.now(timezone(timedelta(hours=8)));stamp=now.isoformat();request=args.request or '原LA108我方访客免费引导推进与可见外观/特效预览；不购买/不登录真实账号/不碰其它游戏'
if args.ended_job:
    assert args.release and not args.extend and d['current_owner']==owner and args.receipt and Path(args.receipt).is_file()
    ended=json.loads(subprocess.check_output([awm,'status',args.ended_job,'--json'],encoding='utf-8'))
    assert ended['state'] in ['passed','failed','cancelled','error','lost'] and ended['device']['serial']==serial
    assert device.get('job')!=args.ended_job,'Our backend job is still current; do not clear registration'
elif args.expired_reservation_only:
    assert args.release and not args.extend and d['current_owner']==owner and args.receipt and Path(args.receipt).is_file()
    assert datetime.fromisoformat(d['expected_return'])<now,'Only an expired own registration can be cleared while another job is active'
else:
    assert ready,device
if args.release:
    assert d['state']=='in_use' and d['current_owner']==owner and args.receipt
    d.update(state='released',current_owner=None,started_at=None,request=None,expected_return=None,receipt=args.receipt)
elif args.extend:
    assert d['state']=='in_use' and d['current_owner']==owner,d
    d['expected_return']=(now+timedelta(minutes=25)).isoformat()
else:
    assert d['state']=='released',d
    d.update(state='in_use',current_owner=owner,started_at=stamp,request=request,expected_return=(now+timedelta(minutes=25)).isoformat())
match=re.search('"'+re.escape(serial)+r'"\s*:\s*',raw);start=match.end();_,length=json.JSONDecoder().raw_decode(raw[start:]);end=start+length
block=json.dumps(d,ensure_ascii=False,indent=1);block=block.replace('\n','\n  ')
updated=raw[:start]+block+raw[end:];updated=re.sub(r'("at"\s*:\s*)"[^"]*"',lambda m:m.group(1)+json.dumps(stamp),updated,count=1)
if args.release:
    match=re.search(r'"history"\s*:\s*',updated);start=match.end();history,length=json.JSONDecoder().raw_decode(updated[start:]);end=start+length
    record={'at':stamp,'serial':serial,'owner':owner,'request':request,'receipt':args.receipt,'state_after':'released'}
    if args.expired_reservation_only:record.update(scope='own_expired_local_registration_only',backend_job_untouched=device.get('job'),backend_status=device['status'])
    if args.ended_job:record.update(scope='own_local_registration_after_job_ended',ended_job=args.ended_job,backend_job_untouched=device.get('job'),backend_status=device['status'])
    insert=(',' if history else '')+'\n  '+json.dumps(record,ensure_ascii=False)+'\n '
    updated=updated[:end-1]+insert+updated[end-1:]
after=json.loads(updated)
assert all(after['devices'][k]==v for k,v in before['devices'].items() if k!=serial)
assert p.read_text(encoding='utf-8-sig')==raw,'Lease file changed concurrently; retry after reread'
p.write_text(updated,encoding='utf-8')
print(json.dumps({'serial':serial,'state':d['state'],'owner':d['current_owner'],'at':stamp,'device_ready':bool(ready),'backend_job_untouched':device.get('job') if args.expired_reservation_only else None},ensure_ascii=False))
