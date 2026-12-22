"""Freeze the remaining60 self-reviewed configurations into6 exact10-ID review batches."""
import copy,json,hashlib,argparse,subprocess,sys
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';OUT=A/'后续报审_六批10ID_0151'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
m=read(A/'manifest.json');rows=[r for r in m['records'] if r['qualified'] and not r['ready_for_gallery']]
assert len(rows)==60 and m['leader_accepted_count']==94 and len({r['id'] for r in rows})==60
ap=argparse.ArgumentParser();ap.add_argument('--seal-reviewed',action='store_true');ap.add_argument('--report-sealed',action='store_true');args=ap.parse_args()
if args.report_sealed:
 index=read(OUT/'报审批次索引.json');assert index.get('visual_review')=='passed' and index.get('exact_ID_partition_passed')
 if index.get('submitted_at'):print('ALREADY_SUBMITTED');raise SystemExit(0)
 sent=index.setdefault('reported_batches',[])
 for g in index['groups']:
  if g['batch'] in sent:continue
  assert hashlib.sha256(Path(g['manifest']).read_bytes()).hexdigest()==g['manifest_sha256']
  msg=f"后续报审第{g['batch']}批，本批精确ID=[{','.join(g['ids'])}]，固定10配置；原资源自验已过，实际GIF四时点接触表已逐看，封面6s/<=3MiB、全长GIF/原生MP4/PNG见详情。独立冻结manifest={g['manifest']}；同目录实际GIF封面_四时点.png。该批ID/媒体SHA/接触表SHA已封存，不随总manifest追加；ready=false待leader按精确列表验收。只是重组已自验素材报审，本轮新A/B/C=0/0/0；当前累计已批94、待验60、阻塞18；网页未动。"
  subprocess.run([sys.executable,'-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1f316-d2da-7420-be35-e7b1cfa90582','--status','已提交','--msg',msg],check=True,capture_output=True,encoding='utf-8');sent.append(g['batch']);write(OUT/'报审批次索引.json',index);print('REPORTED',g['batch'],','.join(g['ids']),flush=True)
 index['submitted_at']=datetime.now().astimezone().isoformat();write(OUT/'报审批次索引.json',index);raise SystemExit(0)
if args.seal_reviewed:
 index=read(OUT/'报审批次索引.json');all_ids=[];now=datetime.now().astimezone().isoformat()
 assert not index.get('sealed_at'),'Keep sealed batch manifests immutable'
 for g in index['groups']:
  p=Path(g['manifest']);batch=read(p);assert batch['ids']==g['ids'] and len(batch['records'])==10 and all(not r['ready_for_gallery'] for r in batch['records'])
  batch.update(actual_decoded_cover_visual_review='passed: all6 batch contact sheets inspected; original body/highlight changes recognizable; no source effects fabricated',contact_sha256=hashlib.sha256(Path(g['contact']).read_bytes()).hexdigest(),sealed_at=now);write(p,batch);g['manifest_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();all_ids.extend(g['ids'])
 assert len(all_ids)==len(set(all_ids))==60 and set(all_ids)=={r['id'] for r in rows}
 index.update(sealed_at=now,visual_review='passed',exact_ID_partition_passed=True);write(OUT/'报审批次索引.json',index)
 state_path=R/'美术资产/交付暂存/DW_20261119/01a1f316_夜班/夜班状态.json';state=read(state_path);state['current_files']['LW_pending_review_index']=str(OUT/'报审批次索引.json');write(state_path,state)
 print(json.dumps({'result':'PASS','groups':6,'unique_pending_ids':60,'index':str(OUT/'报审批次索引.json')},ensure_ascii=False));raise SystemExit(0)
assert not OUT.exists(),'Keep submitted exact-ID review batches immutable'
OUT.mkdir();font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15);groups=[];stamp=datetime.now().astimezone().isoformat()
for offset in range(0,60,10):
 group=copy.deepcopy(rows[offset:offset+10]);number=4+offset//10;folder=OUT/('批'+str(number).zfill(2));folder.mkdir();(folder/'逐款JSON').mkdir();sheet=Image.new('RGB',(1024,240*10),(85,97,111));draw=ImageDraw.Draw(sheet)
 for i,r in enumerate(group):
  assert r['self_visual_review'].startswith('passed') and not r['ready_for_gallery'];p=Path(r['cover']['path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['cover']['sha256'] and p.stat().st_size<=3*2**20
  for key in ['details','original_frames','original_render_frames_mp4']:assert Path(r[key]['path']).is_file()
  elapsed=0;samples={};targets=[0,2000,4000,5900]
  with Image.open(p) as gif:
   for f in ImageSequence.Iterator(gif):
    hold=f.info.get('duration',0)
    for j,target in enumerate(targets):
     if j not in samples and elapsed<=target<elapsed+hold:samples[j]=f.convert('RGB').copy()
    elapsed+=hold
  assert elapsed==6000
  for j,target in enumerate(targets):
   im=samples[j];im.thumbnail((230,210));x=j*256;sheet.paste(im,(x+(256-im.width)//2,i*240+(210-im.height)//2));draw.text((x+4,i*240+213),r['id']+' src '+str(round(r['cover_excerpt_start_seconds']+target/1000,2))+'s',font=font,fill='white')
  write(folder/'逐款JSON'/(r['id']+'.json'),r)
 ids=[r['id'] for r in group];sheet.save(folder/'实际GIF封面_四时点.png');write(folder/'manifest.json',{'at':stamp,'batch_number':number,'ids':ids,'configuration_count':10,'appearance_count':10,'records':group,'review_batch_frozen':True,'ready_for_gallery':False,'leader_verdict':'pending','self_review':'passed','source_root_manifest_at':m['at'],'actual_cover_contact':str(folder/'实际GIF封面_四时点.png'),'website_modified':False})
 groups.append({'batch':number,'ids':ids,'manifest':str(folder/'manifest.json'),'contact':str(folder/'实际GIF封面_四时点.png')})
write(OUT/'报审批次索引.json',{'at':stamp,'self_verified_total':154,'leader_accepted':94,'pending_configurations':60,'groups':groups,'new_A_B_C':[0,0,0],'website_modified':False})
lines=['# 剩余60：固定6批报审','', '这60配置已完成原资源自验，仍待leader。每批10个精确ID及媒体SHA已冻结，后续追加总manifest不改变本批范围。实际GIF封面四时点接触表在各批目录；全长GIF/MP4/PNG按manifest原指针取。','']
for g in groups:lines.append('第'+str(g['batch'])+'批：'+', '.join(g['ids'])+'；批'+str(g['batch']).zfill(2)+'/manifest.json。')
lines += ['', '本轮只是按01:15要求拆出固定ID报审，不重复计新增A；当前已批94、待验60、阻塞18。补录16184/16189/16215另列替换候选，不混入这60新配置，不覆盖已批版。网页未改。']
(OUT/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(groups,ensure_ascii=False))
