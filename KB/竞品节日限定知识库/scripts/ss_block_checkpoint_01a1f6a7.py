"""Fresh ownership, original-byte and no-device-lease checkpoint; no media completion claim."""
import collections,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7';E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120/来源证据')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
scope=read(D/'范围与进度.json');assert len(set(scope['ids']))==40 and len(scope['records'])==40 and scope['native_jobs']==[] and not scope['qualified_count']
front=set(read(A/'SS_01a1f316/本窗193_范围与进度.json')['ids']);back={r['id'] for r in read(A/'SS_后半_01a1f32a/范围与进度.json')['records'] if r.get('delegated_to')!='01a1f6a7'};own=set(scope['ids']);approved=set(read(A/'SS_01a1f316/leader已批_首10_0754/manifest.json')['ids'])
assert len(front|back|own|approved)==314 and sum(map(len,[front,back,own,approved]))==314
for row in scope['records']:
    p=Path(row['source_path']);assert p.is_file() and sha(p)==row['source_sha256']
    row.update(state='blocked_original_Night_runtime_not_restored',qualified=False,ready=False)
for receipt in scope['releases']:assert sha(Path(receipt['path']))==receipt['sha256']
fields=read(E/'Night20_原序列化字段.json');counter=collections.Counter(s['original_tree']['type'] for r in fields['records'] for s in r['scripts']);assert counter=={0:330}
frontfields=read(E/'前窗20_原字段复核.json');fclasses=collections.Counter(s['class'] for r in frontfields['records'] for s in r['scripts']);ftypes=collections.Counter(s['source_fields']['type'] for r in frontfields['records'] for s in r['scripts'] if s['class']=='NightElement');assert len(frontfields['records'])==20 and all(any(s['class']=='NightElement' for s in r['scripts']) for r in frontfields['records'])
lease=read(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json'));mine=[serial for serial,v in lease['devices'].items() if v.get('state')!='released' and '01a1f6a7' in str(v.get('current_owner'))];assert not mine
at=datetime.now().astimezone().isoformat();scope.update(at=at,status='blocked_original_Night_runtime',qualified_count=0,ready=False)
(D/'范围与进度.json').write_text(json.dumps(scope,ensure_ascii=False,indent=2),encoding='utf-8')
proofs={p.name:{'path':str(p),'sha256':sha(p)} for p in E.glob('*') if p.is_file()}
result={'at':at,'goal_completed':False,'status':'阻塞','counts':{'front':len(front),'back':len(back),'own':len(own),'approved':len(approved),'union':314},'no_overlap':True,'all_40_root_bytes_match_release_SHA256':True,'release_receipts_match':True,'back20_Night_type_counts':dict(counter),'front20_script_classes':dict(fclasses),'front20_Night_type_counts':dict(ftypes),'own_native_jobs':[],'active_local_device_leases':mine,'own_tool_installs_this_SS_task':0,'cover_gif':0,'detail_mp4':0,'qualified_new':0,'ready':False,'D_free_GiB':round(shutil.disk_usage('D:/').free/2**30,3),'E_free_GiB':round(shutil.disk_usage('E:/').free/2**30,3),'evidence':proofs,'resumption_inputs':['Restore original NightElement lifecycle and world daylight/runtime/quality context with real Sprite loading and native binding evidence.','Or explicit peer release of exact never-recorded roots that current frozen native host actually supports.'],'static_xref_limit':'ADRP+nearby LDR search finds five TypeInfo references in OnEnable/OnDisable; this is not proof that IsRuntimeLoad remains false or has no dynamic/reflection/hotfix writer.','catalog_limit':'176 distinct nonempty SpriteName values from back20 have no exact G/R asset-row entry, including tested _u2 suffix; absence here does not establish missing sprite pixels or authorize substitute source.'}
(D/'阻塞自检.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='evidence'},ensure_ascii=False,indent=2))
