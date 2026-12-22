"""Refresh live SS pending/remaining pointers after a batch; frozen submissions remain untouched."""
import argparse,hashlib,json
from collections import Counter
from datetime import datetime
from pathlib import Path
from ss_scope_guard_01a1f316_20261120 import current_scope
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def classify_native_error(err):
 for phrase,label in [('Original Night AssetManager.LoadAsset required','original_Night_dynamic_Sprite_load_unclosed'),('Exact magenta','original_native_exact_magenta'),('Missing/unsupported original material','original_native_material_unsupported'),('No fresh completion','native_no_fresh_completion')]:
  if phrase in err:return label
 return 'native_pixels_touch_edge' if 'Rendered original pixels touch' in err else 'original_native_failed'
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
ap=argparse.ArgumentParser();ap.add_argument('--revision',required=True);ap.add_argument('--native-group',action='append',default=[]);args=ap.parse_args();assert '/' not in args.revision and '\\' not in args.revision
scope=current_scope();root=read(A/'manifest.json');done={r['id'] for r in root['records'] if r['id'] in scope['active'] and r.get('qualified')};assert not done&scope['completed']
pointer=read(A/'当前剩余.json');m=read(Path(pointer['manifest']));remaining=[r for r in m['records'] if r['id'] in scope['active']-done];assert {r['id'] for r in remaining}==scope['active']-done
D=A/('当前剩余_'+args.revision);index=A/('待审索引_'+args.revision)/'manifest.json';assert not D.exists() and not index.exists();at=datetime.now().astimezone().isoformat()
if args.native_group:
 reg=read(A/'批量原生作业.json');byid={r['id']:r for r in remaining};E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120')
 for group in args.native_group:
  task=reg['jobs'][group];receipt_path=E/'导出作业'/task['encode_job']/'out/device_receipt.json';receipt=read(receipt_path);assert receipt['uninstall']=='Success' and not receipt['viewer_present_after']
  for row in receipt['runs']:
   if row['captured']:continue
   sid=row['id'];assert sid in byid;err=row.get('error','');rec=byid[sid];rec['prior_blocker']=rec['blocker'];rec['blocker']=classify_native_error(err);rec['latest_native_attempt']={'group':group,'job':task['native_job'],'receipt':str(receipt_path),'receipt_sha256':hashlib.sha256(receipt_path.read_bytes()).hexdigest(),'error':err,'qualified':False,'original_resource_bytes_unchanged':True}
for rec in remaining:write(D/'逐款JSON'/(rec['id']+'.json'),rec)
m.pop('prepared_native_pending_count',None);pointer.pop('prepared_native_pending_count',None)
m.update(at=at,global_completed_count=len(scope['completed']),own_unapproved_count=len(scope['active']),self_verified_count=len(done),own_leader_pending_count=len(done),remaining_count=len(remaining),ids=[r['id'] for r in remaining],records=remaining,counts=dict(Counter(r['blocker'] for r in remaining)));write(D/'manifest.json',m)
write(A/'当前剩余.json',dict(pointer,at=at,global_completed_count=len(scope['completed']),own_unapproved_count=len(scope['active']),manifest=str(D/'manifest.json'),sha256=hashlib.sha256((D/'manifest.json').read_bytes()).hexdigest(),remaining=len(remaining),own_pending_review=len(done),counts=m['counts']))
write(index,{'at':at,'ids':sorted(done),'records':[r for r in root['records'] if r['id'] in done],'leader_pending_count':len(done),'ready_for_gallery':False,'globally_approved_ids_excluded':True})
write(A/'当前待审索引.json',{'at':at,'manifest':str(index),'count':len(done),'globally_approved_ids_excluded':True})
statefile=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(statefile);state.update(checkpoint_at=at,SS_own_assigned_self_verified_ids=sorted(done),SS_own_leader_pending_count=len(done),phase=f'SS本窗未批{len(scope["active"])}={len(done)}自验待leader+{len(remaining)}未通过；已批{len(scope["completed"])}闭集不重复计数。设备租约与卸载按逐组当前状态及原回执，媒体见SS待审索引。');write(statefile,state)
print(json.dumps({'own_unapproved':len(scope['active']),'self_reviewed_pending':len(done),'remaining':len(remaining),'global_completed':len(scope['completed']),'new_count_events_added_by_reconcile':0,'remaining_manifest':str(D/'manifest.json')},ensure_ascii=False))
