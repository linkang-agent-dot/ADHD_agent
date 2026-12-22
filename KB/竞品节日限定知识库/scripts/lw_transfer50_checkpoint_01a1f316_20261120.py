"""Review/checkpoint only the delegated front50; original rear ledger and front owner remain untouched."""
import argparse,copy,hashlib,json
from lw_transfer50_acceptance_01a1f316_20261120 import apply_front_acceptance,aggregate
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_前半让渡_01a1f316';E=Path('E:/CompetitorRender/LWFrontTransfer_01a1f316_20261120')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--phase',required=True);ap.add_argument('--jobs',nargs='*');ap.add_argument('--review-dir',type=Path);ap.add_argument('--exclude-ids',nargs='*',default=[]);ap.add_argument('--prepare-raw',action='store_true');ap.add_argument('--visual-caveat',action='append',default=[],help='ID=visible caveat retained in the candidate and frozen review');args=ap.parse_args()
scope=read(A/'范围与避撞.json');allowed=set(scope['ids']);now=datetime.now().astimezone().isoformat()
if args.review_dir:
 directory=args.review_dir.resolve();assert directory.is_relative_to(A.resolve()) or directory.is_relative_to((E/'交付').resolve())
 p=directory/'manifest.json';m=read(p);assert not m.get('review_batch_frozen') and not m.get('sealed_at')
 caveats=dict(s.split('=',1) for s in args.visual_caveat);assert set(caveats)<=set(r['id'] for r in m['records'])
 for row in m['records']:
  assert row['id'] in allowed
  if row['id'] in args.exclude_ids:
   assert not row.get('qualified');row.update(qualified=False,self_visual_review='pending: original body/visibility still needs correction');continue
  for key in ('cover','details','original_frames','original_render_frames_mp4'):assert sha(Path(row[key]['path']))==row[key]['sha256']
  assert row['cover']['duration_ms']<=6000 and row['cover']['bytes']<=3*2**20
  assert row['background_rgb']==[85,97,111] and row['camera']['euler']==[45,0,0] and row['camera']['FOV']==10
  assert row['max_foreground_edge_pixels']==row['exact_error_magenta_pixels']==0 and row['motion_changed_pixels']>0 and row['source_snapshot_verified']
  row.update(qualified=True,self_visual_review='passed: original body and Timeline/effects inspected; full-frame/native timing/component checks passed; actual decoded cover reviewed',reviewed_at=now,ready_for_gallery=False,leader_verdict='pending')
  if row['id'] in caveats:row['visual_caveat']=caveats[row['id']]
  item=directory/'逐款JSON'/(row['id']+'.json')
  if item.is_file():write(item,row)
 m.update(self_review='passed' if all(r.get('qualified') for r in m['records']) else 'partial',ready_for_gallery=False,leader_verdict='pending');write(p,m)
all_rows={};qualified={}
for p in [*(E/'交付').glob('*/manifest.json'),*A.glob('*/manifest.json')]:
 m=read(p)
 for row in m.get('records',[]):
  if row.get('id') not in allowed:continue
  if 'cover' not in row:continue
  prior=all_rows.get(row['id'])
  if not prior or row.get('reviewed_at',m.get('at',''))>=prior[0]:all_rows[row['id']]=(row.get('reviewed_at',m.get('at','')),copy.deepcopy(row))
  if row.get('qualified') and row.get('self_visual_review','').startswith('passed'):
   old=qualified.get(row['id'])
   if not old or row.get('reviewed_at','')>=old.get('reviewed_at',''):qualified[row['id']]=copy.deepcopy(row)
if args.prepare_raw:
 write(A/'原捕获_待选窗.json',{'at':now,'records':[v[1] for v in all_rows.values()],'configuration_count':len(all_rows),'ready_for_gallery':False,'self_review':'pending actual review','website_modified':False})
records=apply_front_acceptance(sorted(qualified.values(),key=lambda r:r['ledger_ordinal']));write(A/'manifest.json',aggregate({'at':now,'scope_count':50,'configuration_count':len(records),'appearance_count':len(records),'records':records,'self_review':'passed' if records else 'pending','ready_for_gallery':False,'leader_verdict':'pending','website_modified':False}))
cap=read(A/'源审计/own_capabilities.json');gaps=[]
for row in cap['records']:
 if row['id'] in qualified:continue
 if row['director_count']!=1 or set(row['unsupported'])-{'SimpleAnimation'}:
  gaps.append({'id':row['id'],'status':'source_component_or_topology_blocked','unsupported':row['unsupported'],'director_count':row['director_count'],'reason':'原Nova/未知脚本或双导演当前宿主不覆盖；不删组件，不判原资源缺','qualified':False})
gapids={r['id'] for r in gaps};pending=[sid for sid in scope['ids'] if sid not in qualified and sid not in gapids]
state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path)
jobs=args.jobs if args.jobs is not None else state.get('owned_active_AWM_jobs',[])
progress={'at':now,'scope_count':50,'self_verified_count':len(records),'self_verified_ids':[r['id'] for r in records],'leader_accepted_count':sum(bool(r.get('ready_for_gallery')) for r in records),'leader_pending':sum(not r.get('ready_for_gallery') for r in records),'source_blocked_count':len(gaps),'source_blocked':gaps,'pending_ids':pending,'active_jobs':jobs,'phase':args.phase,'website_modified':False};write(A/'让渡进度.json',progress)
events=state.setdefault('qualified_events',[]);seen={e['key'] for e in events}
for row in records:
 if row['key'] not in seen:events.append({'at':row['reviewed_at'],'category':'A','key':row['key'],'source_manifest':str(A/'manifest.json'),'scope':'delegated front50; self-verified neutral original-resource preview, pending leader'});seen.add(row['key'])
state.update(checkpoint_at=now,phase=args.phase,LW_delivery=str(A),owned_active_AWM_jobs=jobs);state['current_files'].update(LW_manifest=str(A/'manifest.json'),LW_transfer_progress=str(A/'让渡进度.json'));write(state_path,state)
print(json.dumps({'self_verified':len(records),'raw_exported':len(all_rows),'source_blocked':len(gaps),'pending':len(pending),'jobs':jobs},ensure_ascii=False))
