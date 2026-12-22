"""Validate the11 revised covers, preserved older covers/details and scoped leader body verdict."""
import json,hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageSequence
import numpy as np
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';B=A/'首批11_高光封面_2353'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
plan=read(A/'首批11_高光选窗_2353.json');batch=read(B/'manifest.json');master=read(A/'manifest.json');current={r['id']:r for r in master['records']};records=[]
assert len(master['records'])==154 and len(master['blocked'])==18
assert set(plan['windows'])=={r['id'] for r in batch['records']} and len(batch['records'])==11
for row in batch['records']:
 sid=row['id'];assert row['qualified'] and row['leader_body_verdict']=='passed' and row['ready_for_gallery']==current[sid]['ready_for_gallery']
 assert current[sid]['cover']['sha256']==row['cover']['sha256'] and row['cover_excerpt_start_seconds']==plan['windows'][sid]['start_seconds']
 assert row['cover_label']=='节选，完整周期见详情'
 for key in ['cover','details','original_frames','original_render_frames_mp4','supersedes_cover']:
  media=row[key];assert hashlib.sha256(Path(media['path']).read_bytes()).hexdigest()==media['sha256'],(sid,key)
 total=0;edges=0
 with Image.open(row['cover']['path']) as gif:
  for frame in ImageSequence.Iterator(gif):
   total+=frame.info.get('duration',0);rgb=np.asarray(frame.convert('RGB'));mask=np.any(rgb!=[85,97,111],axis=2)
   assert tuple(rgb[0,0])==(85,97,111)
   edges=max(edges,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()))
 assert total==6000 and Path(row['cover']['path']).stat().st_size==row['cover']['bytes']<=3*2**20 and edges==0
 records.append({'id':sid,'source_start_seconds':row['cover_excerpt_start_seconds'],'source_end_seconds':row['cover_excerpt_start_seconds']+6,'cover_bytes':row['cover']['bytes'],'actual_duration_ms':total,'decoded_background_and_edges_passed':True,'older_cover_sha_unchanged':True,'full_GIF_MP4_PNG_SHA_unchanged':True,'leader_body_verdict':'passed','leader_final_release':'passed' if row['ready_for_gallery'] else 'pending','ready_for_gallery':row['ready_for_gallery']})
accepted=all(r['ready_for_gallery'] for r in records)
batch.update(leader_body_accepted_count=11,leader_cover_verdict='passed under00:52 approved48 scope' if accepted else 'highlight revision self-verified; pending final leader release',cover_label='节选，完整周期见详情',decoded_cover_contact=str(A/'首批11_高光封面实际抽样_2353.png'))
(B/'manifest.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf-8')
report={'at':datetime.now().astimezone().isoformat(),'result':'PASS','scope_count':11,'cover_max_bytes':max(r['cover_bytes'] for r in records),'cover_total_bytes':sum(r['cover_bytes'] for r in records),'duration_ms':6000,'new_A_B_C':[0,0,0],'self_verified_A_total':154,'blocked_total':18,'leader_body_accepted_count':11,'ready_for_gallery':False,'records':records}
report['ready_for_gallery']=accepted
(B/'封面修订自验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 首批11：高光封面修订','', 'leader23:53首批11主体/原Timeline已通过；本次只改6秒原速封面。已实际解码目视，最终接库放行待leader，ready=false。','', '| ID | 原区间（秒） | 封面字节 |','|---|---|---:|']
if accepted:lines[2]='首11所在的48配置已获leader00:52验收通过，ready=true。高光6秒封面按23:53指令修订并自验，当前媒体SHA已冻结在../leader验收_0052.json；后续换媒体不自动继承放行。'
lines += [f"| {r['id']} | {r['source_start_seconds']:g}–{r['source_end_seconds']:g} | {r['cover_bytes']:,} |" for r in records]
lines += ['', '统一标“节选，完整周期见详情”。manifest.json的cover指向本目录新封面；details、原生帧MP4、PNG ZIP仍指原文件，SHA实读核对不变；旧封面保留。16150小主体取景按leader原接受口径保留。16151/16155继续阻塞。', '', '封面修订自验.json为字节/时长/全解码背景边界/原长版不变证据；../首批11_高光封面实际抽样_2353.png为实际GIF四时点接触表；../首批11_高光选窗_2353.json存选窗理由。封面重做不新增A，后半仍154自验/18阻塞。']
(B/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='records'},ensure_ascii=False))
