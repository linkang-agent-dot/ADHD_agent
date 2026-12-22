"""One observed LA action per short exclusive device job; no account/data/paid actions."""
import argparse,json,os,re,subprocess,time
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--launch',action='store_true');ap.add_argument('--tap',nargs=2,type=int);ap.add_argument('--swipe',nargs=5,type=int);ap.add_argument('--wait',type=int,default=3);ap.add_argument('--output-tag',required=True);args=ap.parse_args()
assert os.environ.get('ANDROID_SERIAL')=='5a6cd7d3' and 0<=args.wait<=60
assert re.fullmatch(r'la_step_[a-f0-9]{12}',args.output_tag)
adb=os.environ.get('AWM_ADB','adb');out=Path('out')/args.output_tag;out.mkdir(parents=True,exist_ok=True);pkg='com.phs.global'
def call(*a,timeout=40):return subprocess.check_output([adb,*a],timeout=timeout)
info=call('shell','dumpsys','package',pkg).decode();assert re.search(r'versionCode=108\b',info) and 'versionName=1.0.108' in info
for identity_field in ('firstInstallTime','lastUpdateTime'):
    match=re.search(r'\b'+identity_field+r'=([^\r\n]+)',info)
    assert match and match.group(1).strip()=='2026-11-18 09:06:04','Original guest installation identity changed; refusing input'
selected=[line.strip() for line in info.splitlines() if any(k in line for k in ['versionCode=','versionName=','firstInstallTime=','lastUpdateTime=','installerPackageName='])]
(out/'package-summary.txt').write_text('\n'.join(selected),encoding='utf-8')
if args.launch:
    call('shell','am','start','-n',pkg+'/com.games37.sdk.AtlasPluginDemoActivity')
elif args.tap or args.swipe:
    current=call('shell','dumpsys','activity','activities').decode()
    assert any(pkg in line for line in current.splitlines() if 'mResumedActivity:' in line or 'topResumedActivity=' in line),'LA is not foreground; refusing tap'
    if args.tap:call('shell','input','tap',str(args.tap[0]),str(args.tap[1]))
    else:
        assert 0<args.swipe[4]<=4000
        call('shell','input','swipe',*map(str,args.swipe))
time.sleep(args.wait)
current_before_capture=call('shell','dumpsys','activity','activities').decode()
assert any(pkg in line for line in current_before_capture.splitlines() if 'mResumedActivity:' in line or 'topResumedActivity=' in line),'LA is not foreground; refusing unrelated/account screenshot'
(out/'screen.png').write_bytes(call('exec-out','screencap','-p'))
current=call('shell','dumpsys','activity','activities').decode();focused=[line.strip() for line in current.splitlines() if 'mResumedActivity:' in line or 'topResumedActivity=' in line]
(out/'action.json').write_text(json.dumps({'launch':args.launch,'tap':args.tap,'swipe':args.swipe,'wait_seconds':args.wait,'package':pkg,'focused':focused,'no_install_clear_or_account_api':True},indent=2),encoding='utf-8')
print(json.dumps({'job':os.environ['AWM_JOB_ID'],'action':{'launch':args.launch,'tap':args.tap},'screenshot':str(out/'screen.png')}))
