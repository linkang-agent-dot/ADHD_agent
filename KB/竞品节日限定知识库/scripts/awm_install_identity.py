"""Snapshot only public package identity after our originally-absent APK install.

Runs in an AWM input after filtered dumpsys/date captures. No account data, no ADB.
Used to resume and finally clean only this session's retained test application.
"""
import argparse,json,os,re
from datetime import datetime
from pathlib import Path

def parse_identity(text):
    patterns={'versionCode':r'\bversionCode=(\d+)',
        'firstInstallTime':r'firstInstallTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)',
        'lastUpdateTime':r'lastUpdateTime=(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)'}
    result={}
    for key,pat in patterns.items():
        m=re.search(pat,text);assert m,'Missing public package identity field: '+key
        result[key]=int(m[1]) if key=='versionCode' else m[1]
    return result

def main():
    ap=argparse.ArgumentParser(__doc__)
    ap.add_argument('--package',required=True)
    ap.add_argument('--version-code',type=int,required=True)
    args=ap.parse_args();out=Path('out')
    assert re.fullmatch(r'[A-Za-z][A-Za-z0-9_.]+',args.package)
    assert (out/'preflight.txt').read_text().strip()=='preexisting_target=false'
    assert any(s.strip()=='Success' for s in (out/'install.txt').read_text().splitlines())
    identity=parse_identity((out/'package_identity.txt').read_text())
    assert identity['versionCode']==args.version_code
    zone=(out/'device_timezone.txt').read_text().strip();assert re.fullmatch(r'[+-]\d{4}',zone)
    for name in ['firstInstallTime','lastUpdateTime']:
        datetime.strptime(identity[name]+zone,'%Y-%m-%d %H:%M:%S%z')
    identity.update(package=args.package,serial=os.environ['ANDROID_SERIAL'],job=os.environ['AWM_JOB_ID'],
        zone=zone,original_absent=True,install_success=True,recorded_at=datetime.now().astimezone().isoformat(),
        scope='Public package version/install times only. No credentials or player account data read.')
    target=out/'installation_identity.json';assert not target.exists()
    target.write_bytes((json.dumps(identity,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print('OWN_INSTALL_IDENTITY '+json.dumps(identity),flush=True)

if __name__=='__main__':main()
