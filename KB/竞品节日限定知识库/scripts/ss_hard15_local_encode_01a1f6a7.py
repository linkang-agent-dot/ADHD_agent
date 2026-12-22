"""Local encoding of this owner's five roots from immutable joint native10 input."""
import os,sys,json,hashlib,shutil,subprocess,math
from pathlib import Path
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')
S=Path(__file__).resolve().parent
D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120')
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=rd(D/'jobs.json')['jobs']['first10'];job=j['job'];source=Path(j['input']);ids=j['own_business_ids']
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
query=lambda a:json.loads(subprocess.check_output([awm,*a],encoding='utf-8'))
status=query(['status',job,'--json']);verify=query(['verify',job,'--dir',str(source),'--no-git','--json'])
assert status['state']=='passed' and verify['matches']
N=D/'原生作业'/job/'out';receipt=rd(N/'receipt.json')
assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed']
assert all(next(r for r in receipt['runs'] if r['id']==sid)['captured'] for sid in ids)
assert shutil.disk_usage('D:/').free>=5*2**30+1200*2**20,'D needs 5GiB reserve plus encoding peak'
I=D/'本机编码/first5_input';T=D/'本机编码/first5_output';assert not I.exists() and not T.exists()
I.mkdir(parents=True);T.mkdir();(I/'tools').mkdir();(I/'requests').mkdir();(I/'native/out').mkdir(parents=True)
shutil.copyfile(S/'original_gif_codec.py',I/'original_gif_codec.py')
ff=Path(shutil.which('ffmpeg'));assert ff.is_file();os.link(ff,I/'tools/ffmpeg.exe') if ff.drive.lower()==I.drive.lower() else shutil.copyfile(ff,I/'tools/ffmpeg.exe')
batch=rd(source/'batch.json');batch['runs']=[r for r in batch['runs'] if r['id'] in ids];assert len(batch['runs'])==len(ids)==5
(I/'batch.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copyfile(N/'receipt.json',I/'native/out/receipt.json')
for sid in ids:
 shutil.copyfile(source/'requests'/(sid+'-cycle.json'),I/'requests'/(sid+'-cycle.json'))
 shutil.copytree(N/sid,I/'native/out'/sid,copy_function=os.link)
full=rd(S.parent/'美术资产/主城皮肤_批次_20261119/SS/batch.json')
meta={r['id']:r for r in full['records'] if r['id'] in ids};assert len(meta)==5
(I/'metadata.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
code=(S/'ss_city_encode_worker_01a1f316_20261120.py').read_text(encoding='utf-8-sig')
def replace(old,new):
 global code
 assert code.count(old)==1,old
 code=code.replace(old,new)
replace("assert len(batch['runs'])==10","assert len(batch['runs'])==5")
code=code.replace('10*225','5*225').replace('10*270','5*270')
replace("  assert edge==0 and magenta==0 and motion>0,('Native pixel gate',edge,magenta,motion)","""  assert edge==0,('Native foreground touches boundary',edge)
  assert motion>0,('STATIC_NATIVE_INTERVAL: deliver PNG separately, do not manufacture motion',sid)
  source_pink_candidates={'29200526','29200597','29201669'}
  for im,area in zip(frames,areas):
   count=int(np.all(np.asarray(im)==[255,0,255],axis=2).sum())
   assert not (count/(im.width*im.height)>.03 and count/area>.75),('Dominant engine-error pink requires source investigation',sid,count,area)
  assert magenta==0 or sid in source_pink_candidates,('Unexplained exact magenta',sid,magenta)
""")
anchor="  (dest/'record.json').write_text"
gate="""  if sid in ['29200647','29200648']:
   assert probe['u2dCount']==len(cfg['sourceInactiveU2D'])==2 and probe['u2dRejectedCallbacks']==0
   assert len(probe['originalU2DStates'])==2 and all('active=False' in x for x in probe['originalU2DStates'])
   assert len(probe['originalInactiveSortingStates'])==len(cfg['sourceInactiveSorting'])==4 and all('active=False' in x for x in probe['originalInactiveSortingStates'])
   assert probe['originalSortingOrderStartCalls']==probe['originalSortingOrderUpdateCalls']==0
   record['original_inactive_U2D_runtime_evidence']={k:probe[k] for k in ['u2dScope','u2dCount','u2dWidgetConstruct','u2dSpriteConstruct','u2dTextConstruct','u2dRejectedCallbacks','originalU2DStates','originalInactiveSortingStates','originalSortingOrderStartCalls','originalSortingOrderUpdateCalls']}
   record['UI_active_lifecycle_equivalence_asserted']=False
  record['preview_camera_fit_evidence']=probe.get('pixelFitFrames',[])
  record['preview_camera_fit_mode']=probe.get('framingMethod')
  record['original_color_warning']=('原像素保留，少量洋红点；须人工排除错误材质面，未补色' if magenta else '')
  record['display_note']+='；日间默认形态·夜间灯效未还原；原禁用名称栏保留禁用'
"""
replace(anchor,gate+anchor)
compile(code,str(I/'encode.py'),'exec');(I/'encode.py').write_text(code,encoding='utf-8')
proof=dict(started_at=datetime.now().astimezone().isoformat(),job=job,AWM_encoding_job=None,encoding_location='local',ids=ids,source_input=str(source),source_input_sha256=sha(source/'input.json'),verify=verify,receipt_sha256=sha(N/'receipt.json'),source_supplement=str(D/'联合10来源补充/十根联合原PPtr闭包_不改冻结输入.json'),source_supplement_sha256=sha(D/'联合10来源补充/十根联合原PPtr闭包_不改冻结输入.json'),encoder_sha256=sha(I/'encode.py'),original_color_bytes_unchanged=True,qualified_count=0)
(T/'local_process.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
env=dict(os.environ,SS_SOURCE_JOB=job,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',TEMP=str(D/'本机编码/tmp'),TMP=str(D/'本机编码/tmp'));Path(env['TEMP']).mkdir(exist_ok=True)
with (T/'stdout.log').open('w',encoding='utf-8') as out,(T/'stderr.log').open('w',encoding='utf-8') as err:
 r=subprocess.run([sys.executable,'-X','utf8','encode.py'],cwd=I,env=env,stdout=out,stderr=err)
proof.update(finished_at=datetime.now().astimezone().isoformat(),exit_code=r.returncode)
manifest=I/'out/manifest.json'
if manifest.exists():
 m=rd(manifest);proof.update(candidates=len(m['records']),blocked=m['blocked'],output_manifest_sha256=sha(manifest));os.rename(I/'out',T/'out')
proof['output']=str(T/'out');(T/'local_process.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False));assert r.returncode==0
