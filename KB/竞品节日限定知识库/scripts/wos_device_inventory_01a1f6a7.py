"""Sequential, leased, read-only WOS package checks; never launches or changes apps."""
import json,os,re,subprocess,sys,time
from datetime import datetime
from pathlib import Path

ROOT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库')
OUT=Path(r'E:\CompetitorRender\WOSLive_01a1f6a7_20261120\package_inventory')
AWM=Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe'
LEASE=ROOT/'scripts/la_device_original_lease.py'
OWNER='Codex01a1f6a7 / WOS真机'
REQUEST='10:33授权WOS真机路线：只读com.gof.global安装版本核验，不启动/截图/修改应用；逐台串行'
LEDGER=Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json')

def call(args,timeout=40):
    p=subprocess.run(args,capture_output=True,encoding='utf-8',errors='replace',timeout=timeout)
    if p.returncode:raise RuntimeError(p.stdout[-1000:]+p.stderr[-1000:])
    return p.stdout

def awm(*args):return call([str(AWM),*args])

def release_unsubmitted():
    proof=json.loads((OUT/'submission_argument_rejection.json').read_text(encoding='utf-8-sig'))
    assert proof['submitted'] is False and proof['job'] is None
    serial=proof['serial'];raw=LEDGER.read_text(encoding='utf-8-sig');before=json.loads(raw)
    d=before['devices'][serial]
    if d['state']=='released':print('OWN_RESERVATION_ALREADY_RELEASED');return
    assert d['state']=='in_use' and d['current_owner']==OWNER
    stamp=datetime.now().astimezone().isoformat();receipt=OUT/'unsubmitted_reservation_released.json'
    row={'at':stamp,'serial':serial,'owner':OWNER,'operation':'release_only_own_unsubmitted_local_reservation',
         'proof':proof,'backend_called_or_modified':False,'device_state':'not asserted while AWM TLS unavailable'}
    receipt.write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf-8')
    d.update(state='released',current_owner=None,started_at=None,request=None,expected_return=None,receipt=str(receipt))
    match=re.search('"'+re.escape(serial)+r'"\s*:\s*',raw);start=match.end();_,length=json.JSONDecoder().raw_decode(raw[start:]);end=start+length
    updated=raw[:start]+json.dumps(d,ensure_ascii=False,indent=1).replace('\n','\n  ')+raw[end:]
    match=re.search(r'"history"\s*:\s*',updated);start=match.end();history,length=json.JSONDecoder().raw_decode(updated[start:]);end=start+length
    event={'at':stamp,'serial':serial,'owner':OWNER,'state_after':'released','scope':'own_unsubmitted_reservation_only','receipt':str(receipt),'backend_untouched':True}
    updated=updated[:end-1]+(',' if history else '')+'\n  '+json.dumps(event,ensure_ascii=False)+'\n '+updated[end-1:]
    after=json.loads(updated)
    assert all(after['devices'][s]==v for s,v in before['devices'].items() if s!=serial)
    assert LEDGER.read_text(encoding='utf-8-sig')==raw,'Concurrent update; reread'
    LEDGER.write_text(updated,encoding='utf-8');print(json.dumps(row,ensure_ascii=False))

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    devices=json.loads(awm('devices','--json'))
    stamp=datetime.now().strftime('%Y%m%d_%H%M%S')
    (OUT/('devices_'+stamp+'.json')).write_text(json.dumps(devices,ensure_ascii=False,indent=2),encoding='utf-8')
    if not (OUT/'devices_at_start.json').exists():
        (OUT/'devices_at_start.json').write_text(json.dumps(devices,ensure_ascii=False,indent=2),encoding='utf-8')
    code=';'.join([
      'import os,subprocess,json,re',
      'a=[os.environ["AWM_ADB"],"-s",os.environ["ANDROID_SERIAL"]]',
      'p=subprocess.run(a+["shell","pm","path","com.gof.global"],capture_output=True,encoding="utf-8",errors="replace",timeout=15)',
      'd=subprocess.run(a+["shell","dumpsys","package","com.gof.global"],capture_output=True,encoding="utf-8",errors="replace",timeout=15)',
      'v={k:(re.search(pattern,d.stdout).group(1) if re.search(pattern,d.stdout) else None) for k,pattern in [("versionCode",r"\\bversionCode=(\\d+)"),("versionName",r"\\bversionName=([^\\s]+)"),("firstInstallTime",r"firstInstallTime=([^\\r\\n]+)"),("lastUpdateTime",r"lastUpdateTime=([^\\r\\n]+)")]}',
      'print("WOS_PACKAGE_IDENTITY "+json.dumps({"serial":os.environ["ANDROID_SERIAL"],"job":os.environ["AWM_JOB_ID"],"package":"com.gof.global","installed":any(l.startswith("package:") for l in p.stdout.splitlines()),"identity":v,"read_only":True,"launched":False}))'])
    # The remote argument is a single Python line; subprocess preserves it without shell interpolation.
    code=code.replace('\\\\','\\')
    summary_file=OUT/'inventory.json'
    rows=json.loads(summary_file.read_text(encoding='utf-8'))['rows'] if summary_file.exists() else []
    completed={r['serial'] for r in rows if 'installed' in r}
    for device in devices:
        if device['platform']!='android' or device['status'] not in ['ready','asleep'] or device.get('job') or device.get('locked'):continue
        serial=device['serial']
        if serial in completed:continue
        current=json.loads(awm('devices','--json'))
        fresh=next(d for d in current if d['serial']==serial)
        leases=json.loads(LEDGER.read_text(encoding='utf-8-sig'))['devices']
        if fresh['status'] not in ['ready','asleep'] or fresh.get('job') or fresh.get('locked') or leases.get(serial,{}).get('state')!='released':
            rows.append({'serial':serial,'skipped':'became_busy_or_registered'})
            summary_file.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'rows':rows,'scope':'sequential ready Android devices only; busy devices untouched'},ensure_ascii=False,indent=2),encoding='utf-8')
            continue
        call([sys.executable,'-X','utf8',str(LEASE),'--serial',serial,'--owner',OWNER,'--request',REQUEST])
        job=None;terminal=False
        try:
            events=awm('run','--detach','--json','--no-source','--no-project-config','--worker','mac13','--device','serial:'+serial,'--timeout','45s','--','python3','-c',code)
            parsed=[json.loads(line) for line in events.splitlines() if line.startswith('{')]
            job=next(x['job'] for x in parsed if x.get('event')=='start')
            (OUT/(serial+'_submit.jsonl')).write_text(events,encoding='utf-8')
            deadline=time.monotonic()+35
            while time.monotonic()<deadline:
                status=json.loads(awm('status',job,'--json'))
                if status['state'] in ['passed','failed','cancelled','error','lost']:
                    terminal=True;break
                time.sleep(1)
            if not terminal:
                awm('cancel',job)
                for _ in range(12):
                    status=json.loads(awm('status',job,'--json'))
                    if status['state'] in ['passed','failed','cancelled','error','lost']:terminal=True;break
                    time.sleep(1)
            if not terminal:raise RuntimeError('Own package probe cancellation not terminal: '+job)
            log=awm('logs',job,'--tail','30')
            (OUT/(serial+'_log.txt')).write_text(log,encoding='utf-8')
            line=next((line.removeprefix('WOS_PACKAGE_IDENTITY ') for line in log.splitlines() if line.startswith('WOS_PACKAGE_IDENTITY {')),None)
            row=json.loads(line) if line else {'serial':serial,'job':job,'no_identity':True}
            row['terminal_state']=status['state'];rows.append(row)
            receipt=OUT/(serial+'_receipt.json');receipt.write_text(json.dumps({'status':status,'identity':row},ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(row,ensure_ascii=False),flush=True)
            call([sys.executable,'-X','utf8',str(LEASE),'--release','--serial',serial,'--owner',OWNER,'--request',REQUEST,'--receipt',str(receipt),'--ended-job',job])
        except Exception:
            print('STOP_PACKAGE_PROBE',serial,job,'terminal',terminal,flush=True)
            raise
        (OUT/'inventory.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'rows':rows,'scope':'sequential ready Android devices only; busy devices untouched'},ensure_ascii=False,indent=2),encoding='utf-8')
    print('INVENTORY_DONE',len(rows),'INSTALLED',[r['serial'] for r in rows if r.get('installed')],flush=True)

def recover():
    rows=[]
    for path in OUT.glob('*_log.txt'):
        line=next((line.removeprefix('WOS_PACKAGE_IDENTITY ') for line in path.read_text(encoding='utf-8').splitlines() if line.startswith('WOS_PACKAGE_IDENTITY {')),None)
        if not line:continue
        row=json.loads(line);status=json.loads(awm('status',row['job'],'--json'))
        assert status['state'] in ['passed','failed','cancelled','error','lost']
        row['terminal_state']=status['state'];rows.append(row)
        receipt=OUT/(row['serial']+'_receipt.json');receipt.write_text(json.dumps({'status':status,'identity':row},ensure_ascii=False,indent=2),encoding='utf-8')
        lease=json.loads(LEDGER.read_text(encoding='utf-8-sig'))['devices'][row['serial']]
        if lease.get('current_owner')==OWNER:
            call([sys.executable,'-X','utf8',str(LEASE),'--release','--serial',row['serial'],'--owner',OWNER,'--request',REQUEST,'--receipt',str(receipt),'--ended-job',row['job']])
        print('RECOVERED',json.dumps(row,ensure_ascii=False),flush=True)
    (OUT/'inventory.json').write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')

def ios_reservation(release_job=None):
    from datetime import timedelta
    serial='00008140-001C15C82262401C'
    raw=LEDGER.read_text(encoding='utf-8-sig');before=json.loads(raw);d=before['devices'][serial]
    fresh=next(v for v in json.loads(awm('devices','--json')) if v['serial']==serial)
    assert d['platform']=='ios'
    stamp=datetime.now().astimezone();event={'at':stamp.isoformat(),'serial':serial,'owner':OWNER,'request':'WOS只读iPhone安装清单，不装包、不启动、不看账号'}
    if release_job:
        assert d['current_owner']==OWNER and d['state']=='in_use'
        status=json.loads(awm('status',release_job,'--json'))
        assert status['state'] in ['passed','failed','cancelled','error','lost'] and status['device']['serial']==serial
        receipt=OUT/'ios_return.json';receipt.write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
        d.update(state='released',current_owner=None,started_at=None,request=None,expected_return=None,receipt=str(receipt))
        event.update(state_after='released',ended_job=release_job,receipt=str(receipt))
    else:
        assert fresh['status']=='ready' and not fresh.get('job') and d['state']=='released'
        d.update(state='in_use',current_owner=OWNER,started_at=stamp.isoformat(),request=event['request'],expected_return=(stamp+timedelta(minutes=10)).isoformat())
    match=re.search('"'+re.escape(serial)+r'"\s*:\s*',raw);start=match.end();_,length=json.JSONDecoder().raw_decode(raw[start:]);end=start+length
    updated=raw[:start]+json.dumps(d,ensure_ascii=False,indent=1).replace('\n','\n  ')+raw[end:]
    if release_job:
        match=re.search(r'"history"\s*:\s*',updated);start=match.end();history,length=json.JSONDecoder().raw_decode(updated[start:]);end=start+length
        updated=updated[:end-1]+(',' if history else '')+'\n  '+json.dumps(event,ensure_ascii=False)+'\n '+updated[end-1:]
    after=json.loads(updated);assert all(after['devices'][k]==v for k,v in before['devices'].items() if k!=serial)
    assert LEDGER.read_text(encoding='utf-8-sig')==raw,'Concurrent update'
    LEDGER.write_text(updated,encoding='utf-8');print(json.dumps(event,ensure_ascii=False))

if __name__=='__main__':
    if sys.argv[1:]==['--release-unsubmitted']:release_unsubmitted()
    elif sys.argv[1:]==['--recover']:recover()
    elif sys.argv[1:]==['--reserve-ios']:ios_reservation()
    elif len(sys.argv)==3 and sys.argv[1]=='--release-ios':ios_reservation(sys.argv[2])
    else:main()
