"""Archive only our safe install marker and a narrow installation window."""
import json,os,subprocess
from datetime import datetime,timezone
from pathlib import Path
case=Path(__file__).parent
job='20261117-173528-15cad2'
awm=str(Path(os.environ['LOCALAPPDATA'])/'awm/bin/awm.exe')
def call(*a):return subprocess.run([awm,*a],capture_output=True,encoding='utf-8',check=True).stdout
status=json.loads(call('status',job,'--json'))
assert status['device']['serial']=='R5CR30YEZ2F' and status['deviceRequest']['keepApps'] is True
lines=[s.split('OWN_INSTALL_IDENTITY ',1)[1] for s in call('logs',job,'--tail','20').splitlines() if 'OWN_INSTALL_IDENTITY ' in s]
assert len(lines)==1
owner=json.loads(lines[0])
assert owner['job']==job and owner['package']=='com.phs.global' and owner['versionCode']==108
assert owner['original_absent'] is True and owner['install_success'] is True
start=datetime.fromisoformat(status['started']).astimezone(timezone.utc)
end=datetime.fromisoformat(owner['recorded_at']).astimezone(timezone.utc)
for name in ['firstInstallTime','lastUpdateTime']:
    actual=datetime.strptime(owner[name]+owner['zone'],'%Y-%m-%d %H:%M:%S%z')
    assert start<=actual<=end
proof=dict(session='01a1e464-9a53-7820-ab4a-07991a9452ab',origin_job=job,package=owner['package'],serial=owner['serial'],
    versionCode=owner['versionCode'],original_absent=True,install_success=True,
    install_window_start_utc=start.isoformat(),install_window_end_utc=end.isoformat(),
    expected_firstInstallTime=owner['firstInstallTime'],expected_lastUpdateTime=owner['lastUpdateTime'],
    expected_zone=owner['zone'],origin_fingerprint=status['fingerprint'],
    origin_state_at_capture=status['state'],scope='Install origin only, not a cleanup or game-login completion claim.')
for name,value in [('initial-install-identity.json',owner),('origin-proof.json',proof)]:
    p=case/name;assert not p.exists()
    p.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({'origin_job':job,'package':owner['package'],'versionCode':108,'original_absent':True,
    'installation_window_seconds':(end-start).total_seconds(),'final_cleanup_still_required':True},ensure_ascii=False))
