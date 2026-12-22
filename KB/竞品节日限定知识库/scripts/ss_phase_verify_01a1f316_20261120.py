"""Fresh compact phase verification: exact scope, final covers, source snapshots and own-job receipts."""
import json,hashlib,re,subprocess
from pathlib import Path
from datetime import datetime
from itertools import combinations
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();scope=read(A/'本窗当前_范围与进度.json');own=set(scope['ids']);done=set(scope['self_verified_ids']);assert len(own)==173 and len(done)==46 and done<=own
doc=(A/'分工_SS_20261120.md').read_text(encoding='utf-8-sig');oldother=set(re.findall(r'\b292\d{5}\b',doc.split('## 主城窗当前精确111条（原序）')[1].split('## LZ保留精确37条')[0]));releasedother=set(read(A.parent/'SS_后半_01a1f32a/让渡Night20给01a1f6a7_1107.json')['ids']);releasedown=set(read(A/'释放20给01a1f6a7_1110.json')['ids']);other=oldother-releasedother;receiver=set(read(A.parent/'SS_01a1f6a7/范围与进度.json')['ids']);approved=set(read(A/'leader已批_首10_0754/manifest.json')['ids']);assert len(other)==91 and receiver==releasedother|releasedown and len(receiver)==40 and len(approved)==10
sets=[own,other,receiver,approved];assert all(not x&y for x,y in combinations(sets,2)) and len(set.union(*sets))==314
remaining=read(A/'当前剩余_1200/manifest.json');assert set(remaining['ids'])==own-done and remaining['remaining_count']==127 and all(not r['qualified'] and not r['ready_for_gallery'] for r in remaining['records'])
reports=[];ids=[]
for name,expected in [('报审_原VisualEffect3_1115','126861dbb253988a4a5e5bd00d13ce10e2efc31849dfdd28cf2efd19d173750e'),('报审_原空槽与FSM1474_1143','9605369a62c5a67289fa490cdf74a29df1f5e615910f55721ee96efb35e0572a'),('报审_原空槽与FSM1475_1143','6471913a88331a469377fe2bcf4880e06d455965e12821b21d9310a74b34f619')]:
 p=A/name/'manifest.json';assert sha(p)==expected;m=read(p);assert m['leader_accepted_count']==0 and not m['ready_for_gallery'];rows=[]
 for r in m['records']:
  f=Path(r['cover']['path']);assert f.is_file() and sha(f)==r['cover']['sha256'] and f.stat().st_size==r['cover']['bytes']<=3*2**20 and r['cover']['duration_ms']<=6000;assert r['source_native_input'] and r['host_provenance']['original_managed_DLL_claim'] is False;rows.append({'id':r['id'],'cover_MiB':round(f.stat().st_size/2**20,3),'duration_ms':r['cover']['duration_ms'],'warnings':r.get('warnings',[])})
  if r['id'] in ['29201474','29201475']:assert r['Animator_clocks'][0]['original_FSM_evidence']['source_state_count']==r['Animator_clocks'][0]['original_FSM_evidence']['observed_state_count']==3 and r['Animator_clocks'][0]['original_FSM_evidence']['observed_original_edges']==3
 reports.append({'manifest':str(p),'sha256':expected,'records':rows});ids+=m['ids']
assert set(ids)==set(['29200001','29200002','29200019','29201474','29201475']) and len(ids)==5
for v in ['v7','v8']:
 O=E/'UnityProject/outputs'/v;assert read(O/'build-result.json')['result']=='Succeeded' and read(O/'build-result.json')['errors']==0 and read(O/'android-process-result.json')['exitCode']==0 and read(O/'ndk-preferences-before.json')==read(O/'ndk-preferences-after.json')
assert sha(E/'原生输入/ss_native10_v4_4545_0735/SsOriginalCapture.apk')=='cbe070a9fffe3656899748fe2fb5441e7a6b3ff1485ff02cfaeed5dd5100572a'
awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe');jobs=[]
for job in ['20261120-030548-209752','20261120-032520-1b0026','20261120-033525-1745d6','20261120-031127-38ffd2','20261120-033405-9eb80d','20261120-033922-b781bc','20261120-033922-9f81da']:
 j=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8'));assert j['state']=='passed';jobs.append({'job':job,'state':j['state'],'finished':j['finished']})
for job in ['20261120-031127-38ffd2','20261120-033405-9eb80d','20261120-033922-9f81da']:
 receipt=read(E/'导出作业'/job/'out/device_receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after'] and not receipt['game_client_installed']
assert read(E/'原生作业/20261120-032352-35ab39/no_install_receipt.json')['installed'] is False
compiled=[]
for p in (R/'scripts').glob('*01a1f316*20261120.py'):
 if datetime.fromtimestamp(p.stat().st_mtime)>=datetime(2026,11,20,10,50):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec');compiled.append(p.name)
f=A/'阶段核对_1205.json';assert not f.exists();f.write_text(json.dumps({'at':datetime.now().astimezone().isoformat(),'verdict':'phase evidence passed; task incomplete and source-blocked','scope_partition':[173,91,40,10],'scope_total':314,'self_verified':46,'remaining':127,'latest_hour_new_ids':ids,'latest_reports':reports,'own_jobs_finished':jobs,'installed_tools_uninstalled':True,'ABI_rejected_tool_not_installed':True,'v4_APK_unchanged':True,'V7_V8_builds_succeeded_and_NDK_restored':True,'python_sources_compiled':compiled,'website_modified':False,'deletion_performed':False},ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'evidence':str(f),'self_verified':46,'remaining':127,'latest_hour_new':5,'max_cover_MiB':max(r['cover_MiB'] for b in reports for r in b['records']),'own_recent_jobs_passed':len(jobs),'compiled':len(compiled)},ensure_ascii=False))
