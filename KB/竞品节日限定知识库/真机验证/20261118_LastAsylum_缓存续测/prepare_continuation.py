"""Reuse the exercised WOS ownership/recovery/cleanup recipe for this retained LA."""
import hashlib,json
from pathlib import Path
case=Path(__file__).parent
origin=json.loads((case/'origin-proof.json').read_text(encoding='utf-8'))
assert origin['package']=='com.phs.global' and origin['original_absent'] is True and origin['install_success'] is True
reference=Path(r'D:\gamelab_cache\_awm\20261117\wos_smoke\permission_recovery_input\recover.py')
out=Path(r'D:\gamelab_cache\_awm\20261117\last_asylum_smoke\continuation_owned')
assert not out.exists()
source=reference.read_text(encoding='utf-8')
source=source.replace('Resume and clean only this session\'s verified newly installed WOS after worker restart.',
    'Resume and clean only this session\'s retained originally-absent Last Asylum installation.')
source=source.replace('import json,os,re,subprocess,time','import argparse,json,os,re,subprocess,time')
source=source.replace("pkg=proof['package']", "pkg=proof['package']\nassert pkg=='com.phs.global' and proof['session']=='01a1e464-9a53-7820-ab4a-07991a9452ab'\nap=argparse.ArgumentParser(__doc__);ap.add_argument('--cleanup-only',action='store_true');args=ap.parse_args()")
marker="assert version and int(version[1])==proof['versionCode'] and install and update"
assert source.count(marker)==1
source=source.replace(marker,marker+"\n    assert install[1]==proof['expected_firstInstallTime'] and update[1]==proof['expected_lastUpdateTime'],'Installation changed; do not touch'\n    assert zone==proof['expected_zone'],'Device time zone changed; stop for review'")
source=source.replace("['whiteout','寒霜','寒霜啟示錄']","['last asylum','last asylum: plague']")
source=source.replace('requester_matches_wos','requester_matches_game')
source=source.replace("packages={n.get('package','') for n in tree.iter('node')}","packages={n.get('package') for n in tree.iter('node') if n.get('package')}")
marker="safe=pkg in packages and 'com.google.android.gms' not in packages"
assert source.count(marker)==1
source=source.replace(marker,"safe=pkg in packages and packages.issubset({pkg,'com.android.systemui'})")
start=source.index('try:\n')+len('try:\n');end=source.index('\nfinally:',start)
body=source[start:end]
source=source[:start]+'    if not args.cleanup_only:\n'+''.join('    '+line+'\n' for line in body.splitlines()).rstrip()+source[end:]
compile(source,'resume.py','exec')
runner=b'#!/bin/sh\nset -eu\ntest -n "${ANDROID_SERIAL:-}" && test -n "${AWM_ADB:-}"\npython3 resume.py "$@"\n'
out.mkdir(parents=True)
(out/'resume.py').write_bytes(source.encode('utf-8'))
(out/'run.sh').write_bytes(runner)
(out/'origin-proof.json').write_bytes((case/'origin-proof.json').read_bytes())
report={'reference':str(reference),'reference_sha256':hashlib.sha256(reference.read_bytes()).hexdigest(),
    'source':str(out),'package':origin['package'],'origin_job':origin['origin_job'],
    'ownership_checks':['original absence and install Success','package/version','exact first/last install times and time zone','narrow original install window','stable worker ancestry before each ADB call'],
    'cleanup':'Recheck same installation before scoped force-stop/uninstall; verify package paths empty. No other application touched.',
    'prepared_only':True}
(case/'continuation-preparation.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({'prepared':str(out),'package':origin['package'],'files':3,'no_device_action':True},ensure_ascii=False))
