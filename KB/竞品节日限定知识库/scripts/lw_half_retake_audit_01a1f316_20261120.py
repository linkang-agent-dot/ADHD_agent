"""Audit exact3 R7 retakes and6s foreground-preserving crops without replacing approved versions."""
import json,hashlib,zipfile,io
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence
import numpy as np
from lw_half_acceptance_registry_01a1f316 import same_media,matching_acceptance
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';B=A/'R7回补三根_六秒裁空白_0115'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
master=read(A/'manifest.json');old={r['id']:r for r in read(A/'leader已批_汇总/manifest.json')['records']};root={r['id']:r for r in master['records']};batch=read(B/'manifest.json');ids=['16184','16189','16215'];assert [r['id'] for r in batch['records']]==ids
assert master['leader_accepted_count']==61 and master['leader_final_release_pending']==93
rows=[]
for row in batch['records']:
 sid=row['id'];assert row['qualified'] and not row['ready_for_gallery'] and matching_acceptance(old[sid])
 assert same_media(root[sid],old[sid]),'Never promote a pending retake over the approved version'
 for r in [old[sid],row]:
  for k in ['cover','details','original_frames','original_render_frames_mp4']:
   m=r[k];assert hashlib.sha256(Path(m['path']).read_bytes()).hexdigest()==m['sha256']
 crop=row['cover_crop_union_selected_interval'];fps=row['cover']['source_fps'];start=round(row['cover_excerpt_start_seconds']*fps);lost=0
 with zipfile.ZipFile(row['original_frames']['path']) as z:
  ts=[json.loads(s) for s in z.read('frames.jsonl').decode('utf-8').splitlines()]
  for t in ts[start:start+6*fps]:
   with Image.open(io.BytesIO(z.read('frames/'+t['file']))) as im:a=np.asarray(im.convert('RGB'))
   mask=np.any(a!=[85,97,111],axis=2);kept=mask[crop[1]:crop[3],crop[0]:crop[2]];lost+=int(mask.sum()-kept.sum())
 assert lost==0
 duration=edges=0
 with Image.open(row['cover']['path']) as gif:
  for f in ImageSequence.Iterator(gif):
   duration+=f.info.get('duration',0);a=np.asarray(f.convert('RGB'));assert tuple(a[0,0])==(85,97,111);m=np.any(a!=[85,97,111],axis=2);edges=max(edges,int(m[0].sum()+m[-1].sum()+m[:,0].sum()+m[:,-1].sum()))
 assert duration==6000 and edges==0 and row['cover']['bytes']<=3*2**20
 assert row['camera']['native_bounds_preroll_frames']==0 and row['camera']['euler']==[45,0,0] and row['camera']['FOV']==10
 before=old[sid]['camera']['position'];after=row['camera']['position'];delta=float(np.linalg.norm([after[k]-before[k] for k in 'xyz']))
 full=row['crop_union_all_frames'];gain=max(full[2]-full[0],full[3]-full[1])/max(crop[2]-crop[0],crop[3]-crop[1])
 row.update(retake_goal_assessment='R7 full-interval framing remains small; high-state6s foreground-preserving crop improves cover readability only, pending leader',retake_goal_resolved=False,retake_scope='cover readability candidate; full native interval retained unchanged',retake_evidence=str(B/'回补自验.json'))
 write(B/'逐款JSON'/(sid+'.json'),row)
 rows.append({'id':sid,'source_start_seconds':row['cover_excerpt_start_seconds'],'cover_bytes':row['cover']['bytes'],'duration_ms':duration,'selected_interval_original_foreground_pixels_removed':lost,'decoded_edge_pixels':edges,'camera_position_delta_from_approved':delta,'background_crop_linear_gain_relative_to_full_R7_crop':round(gain,3),'full_interval_body_size_fixed':False,'approved_old_media_sha_unchanged':True,'ready_for_gallery':False})
batch.update(ids=ids,report_batch_frozen=True,retake_scope='Exact3 replacement candidates; no new configurations; original approved versions remain active')
write(B/'manifest.json',batch)
receipt=read(A/'原生暂存/retake_small_r7_0115/out/receipt.json');assert receipt['uninstall']=='Success' and not receipt['viewer_present_after']
report={'at':datetime.now().astimezone().isoformat(),'result':'PASS for original native capture/time/foreground preservation; full-interval size not fixed','ids':ids,'records':rows,'leader_accepted_total':61,'leader_pending_configs':93,'new_A_B_C':[0,0,0],'source_job':receipt['job'],'own_tool_uninstalled':True,'ready_for_gallery':False,'full_interval_comparison':str(A/'R7三根_全周期前后对照.png'),'actual_cover_comparison':str(A/'R7三根_旧封面与六秒裁空白对照.png')}
write(B/'回补自验.json',report)
lines=['# R7偏小三根回补候选','', '精确ID：16184、16189、16215。新版本待leader；已批旧版仍供接库，标注保留，不自动替换。','', 'R7原生全周期补录已跑完，但全周期镜头/主体尺度没有明显改善。候选封面另选完整主体高光6秒，仅裁该6秒全部原前景并集外的纯背景；所选段原前景删除0像素，未改原动画/粒子/速度。全长GIF/MP4/PNG按原指针保留。','', '| ID | 选段 | 封面字节 | 相对全周期裁框的线性增益 |','|---|---|---:|---:|']
lines += [f"| {r['id']} | {r['source_start_seconds']:g}–{r['source_start_seconds']+6:g}s | {r['cover_bytes']:,} | {r['background_crop_linear_gain_relative_to_full_R7_crop']:.3f} |" for r in rows]
lines += ['', '全周期前后对照：../R7三根_全周期前后对照.png；实际封面解码对照：../R7三根_旧封面与六秒裁空白对照.png；回补自验.json记录时长/边界/原前景保留/旧SHA/卸载回执。', '', '这是封面可辨性候选，未宣称完整周期主体偏小已修好；仍待leader按精确3ID选择是否替换。新增A/B/C=0/0/0，网页未改。']
(B/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
