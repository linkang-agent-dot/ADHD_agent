"""Fresh audit of this window's bounded172-root delivery, retaining every unresolved root."""
import json,hashlib,argparse
from pathlib import Path
from datetime import datetime
from collections import Counter
from PIL import Image
from lw_half_acceptance_registry_01a1f316 import matching_acceptance

R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316'
ap=argparse.ArgumentParser();ap.add_argument('--final',action='store_true');args=ap.parse_args()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(A/'范围与避撞.json');rows=scope['records'];master=read(A/'manifest.json');done={r['id']:r for r in master['records']};gaps={r['id']:r for r in read(A/'阻塞清单.json')['records']}
assert len(rows)==172 and [r['ordinal'] for r in rows]==list(range(173,345))
assert len({r['configured_root'] for r in rows})==172 and len(done)==len(master['records'])
assert not(set(done)&set(gaps)) and (set(done)|set(gaps))<={r['id'] for r in rows}
approved_book=read(A/'leader验收_0052.json')['approved_media'] if (A/'leader验收_0052.json').is_file() else {}
accepted_count=sum(bool(r.get('ready_for_gallery')) for r in done.values())
assert master.get('leader_accepted_count',0)==accepted_count
assert master['ready_for_gallery']==(bool(done) and accepted_count==len(done))
scope_ids={r['id']:r for r in rows};max_bytes=max_ms=0;cover_total=0;source_jobs=set();conclusions=[]
for sid,r in done.items():
 assert r['qualified'] and r['self_visual_review'].startswith('passed') and r['key']==scope_ids[sid]['key'] and r['source_snapshot_verified']
 expected_accepted=bool(matching_acceptance(r))
 assert bool(r['ready_for_gallery'])==expected_accepted and not r['website_modified']
 assert r['leader_verdict']=='passed' if expected_accepted else r['leader_verdict'] in ['pending','body_passed_media_revision_pending']
 assert r['max_foreground_edge_pixels']==0 and r['exact_error_magenta_pixels']==0 and r['motion_changed_pixels']>0
 assert r['background_rgb']==[85,97,111] and r['camera']['euler']==[45,0,0] and r['camera']['FOV']==10
 for k,source_key in [('animators','Animator'),('particles','ParticleSystem'),('directors','PlayableDirector')]:assert r['source_counts'][k]==scope_ids[sid]['component_counts'][source_key]
 c=r['cover'];p=Path(c['path']);actual=p.stat().st_size;assert actual==c['bytes'] and actual<=3*2**20
 assert hashlib.sha256(p.read_bytes()).hexdigest()==c['sha256']
 duration=0
 with Image.open(p) as gif:
  assert gif.convert('RGB').getpixel((0,0))==(85,97,111)
  for frame in range(gif.n_frames):gif.seek(frame);duration+=gif.info.get('duration',0)
 assert duration==c['duration_ms'] and 0<duration<=6000
 for k in ['details','original_frames','original_render_frames_mp4']:assert Path(r[k]['path']).is_file() and Path(r[k]['path']).stat().st_size>0
 max_bytes=max(max_bytes,actual);max_ms=max(max_ms,duration);cover_total+=actual;source_jobs.add(r['source_job'])
pending=[r['id'] for r in rows if r['id'] not in done and r['id'] not in gaps]
for r in rows:
 sid=r['id'];item={'id':sid,'key':r['key'],'name':r['name'],'ordinal':r['ordinal'],'configured_root':r['configured_root'],'status':'leader_accepted' if sid in done and done[sid].get('ready_for_gallery') else 'self_verified_leader_pending' if sid in done else 'blocked' if sid in gaps else 'pending','ready_for_gallery':bool(done.get(sid,{}).get('ready_for_gallery'))}
 if sid in done:item.update(cover=done[sid]['cover']['path'],details=done[sid]['details']['path'],original_frames=done[sid]['original_frames']['path'],reviewed_at=done[sid]['reviewed_at'],leader_body_verdict=done[sid].get('leader_body_verdict','pending'),leader_cover_verdict=done[sid].get('leader_cover_verdict','pending'))
 if sid in done and done[sid].get('display_label'):item.update(display_label=done[sid]['display_label'],retake_pending=done[sid].get('retake_pending'))
 elif sid in gaps:item['gap']=gaps[sid]
 conclusions.append(item)
receipts={}
for p in (A/'原生暂存').glob('*/out/receipt.json'):
 r=read(p)
 if r.get('job') in source_jobs:
  assert r['uninstall']=='Success' and not r['viewer_present_after'] and not r.get('preexisting_target') and r['package']=='com.tap4fun.lwcityhalf01a1f316'
  receipts[r['job']]=str(p)
assert source_jobs<=set(receipts)
lease=read(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json'))
owned_leases=[sid for sid,r in lease['devices'].items() if '01a1f316' in (r.get('current_owner') or '')]
if args.final:assert not pending and not owned_leases,'Final bounded run requires all roots accounted for and own phones returned'
stamp=datetime.now().astimezone().isoformat()
report={'at':stamp,'final_bounded_run':args.final,'scope_count':172,'self_verified_A':len(done),'B':0,'C':0,'blocked_count':len(gaps),'pending_count':len(pending),'pending_ids':pending,'gap_categories':dict(Counter(r['status'] for r in gaps.values())),'cover_max_bytes':max_bytes,'cover_max_ms':max_ms,'cover_total_bytes':cover_total,'original_native_job_receipts':receipts,'owned_leases_remaining':owned_leases,'leader_verdict':'pending','ready_for_gallery':False,'website_modified':False,'scope_note':'Original resource neutral-host previews; not original complete game client environment. Unresolved roots remain blocked, never counted as delivered.'}
report['leader_body_accepted_count']=master.get('leader_body_accepted_count',0)
report.update(leader_accepted_count=accepted_count,leader_pending=len(done)-accepted_count,leader_verdict=master['leader_verdict'],ready_for_gallery=master['ready_for_gallery'])
(A/'交付自检.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(A/'逐款结论_172.json').write_text(json.dumps({'at':stamp,'scope_count':172,'records':conclusions},ensure_ascii=False,indent=2),encoding='utf-8')
if args.final:
 text=f'''# LW后半本轮收口

{stamp}：172配置/172不同原world根已分账：自验A {len(done)}（leader已批{accepted_count}、待验{len(done)-accepted_count}），B/C 0/0；阻塞{len(gaps)}；未核0。范围固定原总账173~344；原资源中性宿主预览。

已批接库取leader已批_汇总/manifest.json；各原批次分别固定精确ID及SHA，数量与范围以leader验收_*.json为准。根manifest是混合台账不能整体接库。16184/16189/16215按01:15补录R7，新版本另验，已批旧版和小主体提醒保留。新媒体SHA不自动继承旧放行。

封面实际最长{max_ms/1000:g}s，最大{max_bytes:,}B（{max_bytes/2**20:.3f}MiB），SHA及实际解码时长新鲜核过；全长GIF/原生MP4/PNG ZIP均存在。Euler45/0/0、FOV10、底85/97/111、原组件与全帧0触边/粉色证据逐款保留。

阻塞分类：{json.dumps(report['gap_categories'],ensure_ascii=False)}。逐款结论_172.json覆盖全范围；阻塞清单.json保未交节点/原件证据，不统称原资源缺；16316全背景帧原因未等价核实，未计A。

本人临时工具已卸载并持回执还机，在途0；网页未改，不装新Unity，不删历史素材。方法、换批和目录裁决见README.md，证据见交付自检.json。
'''
 (A/'收口说明.md').write_text(text,encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='original_native_job_receipts'},ensure_ascii=False))
