"""Clone an already verified APK set and tested safe-capture runner to a fresh D input.

References are immutable prior case inputs. Fails if their template shape changes.
No download, credentials, device access, overwrites or package resigning.
"""
import argparse,json,re
from pathlib import Path

ap=argparse.ArgumentParser(__doc__)
for name in ['apks','runner-template','probe-template','out']:
    ap.add_argument('--'+name,type=Path,required=True)
ap.add_argument('--package',required=True)
ap.add_argument('--seconds',type=int,default=60)
ap.add_argument('--permission-app-name',action='append',default=[],help='Only refuse a native notification prompt naming this game; never grant permissions')
args=ap.parse_args()
assert re.fullmatch(r'[a-zA-Z][a-zA-Z0-9_.]+',args.package)
assert 15<args.seconds<=1800  # Up to 30m observation; end early once the needed state is observed.
assert args.out.resolve().is_relative_to(Path('D:/gamelab_cache').resolve())
assert not args.out.exists(),'Fresh input directory required'
apk_paths=sorted(args.apks.glob('*.apk'));assert apk_paths
raw_checks=(args.apks/'apk-inputs.sha256').read_bytes()
assert b'\r' not in raw_checks
checks={line.split('  ',1)[1]:line.split('  ',1)[0] for line in raw_checks.decode('ascii').splitlines()}
assert set(checks)=={p.name for p in apk_paths}
assert all(re.fullmatch('[0-9a-f]{64}',v) for v in checks.values())
runner=args.runner_template.read_text(encoding='utf-8')
runner,count=re.subn(r'^PKG=[A-Za-z0-9_.]+$', 'PKG='+args.package,runner,flags=re.M);assert count==1
runner,count=re.subn(r'^adb_one install-multiple [^\n]+ > out/install.txt 2>&1$', 'adb_one install-multiple *.apk > out/install.txt 2>&1',runner,flags=re.M);assert count==1
assert 'python3 guest_probe.py' in runner
probe=args.probe_template.read_text(encoding='utf-8')
assert "pkg='com.phs.global'" in probe and probe.count('time.sleep(45)')==1
assert 'third-party/native account UI' in probe
probe=probe.replace("pkg='com.phs.global'","pkg="+repr(args.package)).replace('time.sleep(45)',f'time.sleep({args.seconds-15})').replace('after_cancel_60s',f'after_cancel_{args.seconds}s')
if args.permission_app_name:
    permission_code="""tree=ui()
labels=' '.join(n.get('text','') for n in tree.iter('node')).lower()
game_names=__GAME_NAMES__
is_controller=any(n.get('package','').endswith('permissioncontroller') for n in tree.iter('node'))
actions=[]
if is_controller and 'notification' in labels and any(x.lower() in labels for x in game_names):
    nodes=[n for n in tree.iter('node') if n.get('resource-id')=='com.android.permissioncontroller:id/permission_deny_button' and n.get('clickable')=='true' and n.get('enabled')=='true']
    if len(nodes)==1:
        b=nodes[0].get('bounds','');v=[int(x) for x in re.findall(r'\\d+',b)];assert len(v)==4
        run('shell','input','tap',str((v[0]+v[2])//2),str((v[1]+v[3])//2))
        actions.append({'id':'com.android.permissioncontroller:id/permission_deny_button','bounds':b,'scope':'this game notification request only'})
        time.sleep(6)
(out/'permission_actions.json').write_text(json.dumps(actions,indent=2))
tree=ui()
rid=""".replace('__GAME_NAMES__',repr(args.permission_app_name))
    assert probe.count('tree=ui()\nrid=')==1
    probe=probe.replace('tree=ui()\nrid=',permission_code)
guard="""def ancestry():
    pid=os.getpid();chain=[]
    for _ in range(10):
        if pid<=1:break
        chain.append(pid)
        pid=int(subprocess.run(['ps','-o','ppid=','-p',str(pid)],capture_output=True,check=True).stdout.strip())
    return tuple(chain)
initial_ancestry=ancestry()
"""
probe=probe.replace('def run(*args):',guard+"def run(*args):\n    assert ancestry()==initial_ancestry,'Worker ancestry changed; stop ADB'")
checkpoint="""tree=ui()
checkpoint={'job':os.environ.get('AWM_JOB_ID'),'package':pkg,'saved_initial_game_image':policy[0]['saved'],'packages':sorted({n.get('package','') for n in tree.iter('node')}),'native_surface':[{k:n.get(k) for k in ['resource-id','class','package','bounds']} for n in tree.iter('node') if n.get('resource-id')==pkg+':id/unitySurfaceView']}
(out/'probe_checkpoint.json').write_text(json.dumps(checkpoint,indent=2))
print('PROBE_CHECKPOINT '+json.dumps(checkpoint),flush=True)
"""
wait=f'time.sleep({args.seconds-15})'
marker="policy=[capture('after_cancel_15s',ui())]\n"+wait
assert probe.count(marker)==1
probe=probe.replace(marker,"policy=[capture('after_cancel_15s',ui())]\n"+checkpoint+wait)
if 'job_parent=' not in runner:
    runner=runner.replace('installed=0',"job_parent=$(ps -o ppid= -p $$ | tr -d '[:space:]')\ninstalled=0")
    runner=runner.replace('if [ "$installed" = 1 ]; then',"if [ \"$installed\" = 1 ] && [ \"$(ps -o ppid= -p $$ | tr -d '[:space:]')\" = \"$job_parent\" ]; then")
    runner=runner.replace('python3 guest_probe.py',"test \"$(ps -o ppid= -p $$ | tr -d '[:space:]')\" = \"$job_parent\"\npython3 guest_probe.py")
compile(probe,'guest_probe.py','exec')
args.out.mkdir(parents=True)
for p in apk_paths:(args.out/p.name).hardlink_to(p)
(args.out/'apk-inputs.sha256').write_bytes(raw_checks)
(args.out/'run.sh').write_bytes(runner.encode('utf-8'))
(args.out/'guest_probe.py').write_bytes(probe.encode('utf-8'))
report={'package':args.package,'observation_seconds':args.seconds,'final_image':f'after_cancel_{args.seconds}s.png','apks':[{ 'name':p.name,'bytes':p.stat().st_size,'expected_sha256':checks[p.name]} for p in apk_paths],'runner_reference':str(args.runner_template),'capture_reference':str(args.probe_template),'verification':'APK expected fingerprints reused from verified set; remote checksum and AWM snapshot verification still required.'}
(args.out.parent/(args.out.name+'-preparation.json')).write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
print(json.dumps({'input':str(args.out),'files':len(apk_paths),'seconds':args.seconds,'image':report['final_image']},ensure_ascii=False))
