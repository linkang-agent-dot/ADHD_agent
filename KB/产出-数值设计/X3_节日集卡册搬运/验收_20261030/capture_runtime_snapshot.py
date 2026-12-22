"""Read and freeze already-produced UI evidence; never contacts the shared Editor."""
from pathlib import Path
import json,hashlib,datetime,re,shutil,sys
R=Path(__file__).resolve().parent;E=Path('E:/X3AlbumVerification_20261030')
compile_manifest=E/'latest_compile_start.json';log=E/'latest_unity_compile.log'
c=json.loads(compile_manifest.read_text(encoding='utf8'))
hashes={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in c['targets']}
code_changes=[p for p in hashes if p.endswith('.cs') and hashes[p]!=c['targets'][p]]
assert not code_changes,('C# source changed after compile manifest',code_changes)
asset_changes=[{'path':p,'compiled_snapshot_sha256':c['targets'][p],'current_sha256':hashes[p]} for p in hashes if hashes[p]!=c['targets'][p]]
text=log.read_text(encoding='utf8',errors='replace')
proof=[line for line in text.splitlines() if 'ExitCode: 0 Duration:' in line or '*** Tundra build success' in line]
assert len(proof)>=2,proof
review=Path(sys.argv[1]) if len(sys.argv)>1 else None
navfile=E/'navigation_check/navigation_results.json'
if review:
    nav=[{'view':name,'screenshot':str(review/(name+'.png'))} for name in ('album','handbook','daily','openpack','recycle','ordinary_recycle')]
    assert all(Path(x['screenshot']).is_file() for x in nav)
else:
    nav=json.loads(navfile.read_text(encoding='utf8'))
    assert [x['view'] for x in nav]==['album','handbook','daily','openpack','recycle','shop_entry']
order=['TabAlbum','TabHandbook','BtnOpenPack','BtnDailyPack','BtnPackShop','BtnWelfare']
for x in nav:
    if 'nav' not in x:continue
    n=x['nav'];assert n['count']==1
    assert [f['name'] for f in n['frames']]==order
    assert all(f['color']==1 and f['labelColor']==1 and f['scale']==1 and f['preferred']<=f['width']+1 for f in n['frames'])
assert min(Path(x['screenshot']).stat().st_mtime for x in nav)>log.stat().st_mtime
latest_target_mtime=max(Path(p).stat().st_mtime for p in hashes)
assert min(Path(x['screenshot']).stat().st_mtime for x in nav)>latest_target_mtime,'fresh screenshots required after latest asset change; asset-only changes do not require C# recompile'
stamp=datetime.datetime.fromtimestamp(min(Path(x['screenshot']).stat().st_mtime for x in nav)).strftime('%H%M%S');dest=R/('运行截图_'+stamp);dest.mkdir(exist_ok=True)
screens=[]
for x in nav:
    p=Path(x['screenshot']);before=hashlib.sha256(p.read_bytes()).hexdigest();q=dest/p.name;shutil.copy2(p,q)
    assert hashlib.sha256(q.read_bytes()).hexdigest()==before
    assert hashlib.sha256(p.read_bytes()).hexdigest()==before,'screenshot still being written'
    screens.append({'view':x['view'],'screenshot':str(q),'sha256':before,'captured_at':datetime.datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat()})
out={'source_kind':'read-only frozen capture of UI owner evidence, not a shared-window handoff',
 'compile_manifest':str(compile_manifest),'compile_log':str(log),'compile_log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),
 'compile_proof':proof,'compiled_targets':c['targets'],'targets':hashes,'asset_changes_after_compile':asset_changes,'screenshots':screens,'navigation_results':str(navfile),
 'navigation_results_sha256':hashlib.sha256(navfile.read_bytes()).hexdigest() if not review else None,'navigation_results_data':nav,
 'navigation_driver':{'path':str(E/'check_navigation.py'),'sha256':hashlib.sha256((E/'check_navigation.py').read_bytes()).hexdigest(),'method':'EventSystem.RaycastAll; pointerDown/up/click; verifies unobstructed target'},
 'uid':30978,'server':3080,'recording_status':'awaiting owner current-version continuous MP4 and steps',
 'validated_scope':['six entry navigation','unique selected tab','no darkened non-selected icons','label widths','fixed tab order'],
 'unverified':['actual payment','inventory credit/debit','reward persistence after relog','formal deployment'],
 'captured_at':datetime.datetime.now().astimezone().isoformat()}
if review:
    video=review/'集卡册_最新修复连续复验.mp4';steps=review/'集卡册_最新修复连续复验_steps.json'
    assert video.is_file() and steps.is_file()
    out.update({'review_video':str(video),'steps':str(steps),'frame_dir':str(review/'reviewed_continuous_frames'),
      'recording_status':'owner continuous recording available; report-side decode/playback review required',
      'navigation_results':str(review/'steps.json'),
      'recording_driver':{'path':str(E/'record_latest_review.py'),'sha256':hashlib.sha256((E/'record_latest_review.py').read_bytes()).hexdigest()},
      'capture_recovery':json.loads((review/'capture_recovery.json').read_text(encoding='utf8')),
      'unowned_state':json.loads((E/'unowned_runtime_state.json').read_text(encoding='utf8')),
      'known_pending':['new black-gold combined copy localization key not yet imported','final restore-to-home outside trimmed video; bridge reconnected afterward'],
      'video_sha256':hashlib.sha256(video.read_bytes()).hexdigest()})
(R/'运行版本_只读快照.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'targets':len(hashes),'screenshots':len(screens),'copy_dir':str(dest),'compile_proof':proof,'recording':'not yet delivered'},ensure_ascii=False))
