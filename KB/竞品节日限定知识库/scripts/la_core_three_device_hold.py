"""Reserve one verified original LA guest for a bounded period of normal visible UI inspection."""
import json,os,re,subprocess,time
from pathlib import Path
assert os.environ['ANDROID_SERIAL']=='5a6cd7d3'
adb=[os.environ['AWM_ADB'],'-s',os.environ['ANDROID_SERIAL']];pkg='com.phs.global'
out=Path('out');out.mkdir(exist_ok=True)
def call(*args):return subprocess.check_output(adb+list(args),timeout=40)
raw=call('shell','dumpsys','package',pkg).decode('utf-8',errors='replace')
assert re.search(r'\bversionCode=108\b',raw) and 'versionName=1.0.108' in raw
summary={}
for key in ['firstInstallTime','lastUpdateTime']:
    m=re.search(r'\b'+key+r'=([^\r\n]+)',raw);assert m and m[1].strip()=='2026-11-18 09:06:04'
    summary[key]=m[1].strip()
summary.update(package=pkg,versionCode=108,versionName='1.0.108',job=os.environ.get('AWM_JOB_ID'),serial=os.environ['ANDROID_SERIAL'])
(out/'installation_identity.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
call('shell','am','start','-n',pkg+'/com.games37.sdk.AtlasPluginDemoActivity')
print('IDENTITY_VERIFIED '+json.dumps(summary),flush=True)
# Direct awm device operations must still check this job, fresh game screen and foreground.
time.sleep(900)
print('Normal visible UI inspection window ended; no install/clear/account/purchase/network operation',flush=True)
