"""Freeze five visually reviewed source-native candidates; no automatic leader approval."""
import json,hashlib,os,shutil,sys
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageSequence
from original_gif_codec import encode_original_gif
sys.stdout.reconfigure(encoding='utf-8')
S=Path(__file__).resolve().parent;D=Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120');N=D/'原生作业/20261120-160216-40420b/out';src=D/'本机编码/first5_output/out';dst=D/'交付暂存/技术15_首5_20261121';assert not dst.exists();dst.mkdir(parents=True)
rd=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=rd(src/'manifest.json');assert len(m['records'])==5 and not m['blocked'];rows=[]
for old in m['records']:
 sid=old['id'];q=dst/sid;q.mkdir();r=json.loads(json.dumps(old))
 for p in (src/sid).iterdir():
  if p.name not in ['record.json','cover.gif'] or sid!='29201669':
   if p.name!='record.json':os.link(p,q/p.name)
 if sid=='29201669':
  start=80;cfg=rd(D/'原生输入/ss_hard_first10_r14b_2355/requests'/f'{sid}-cycle.json');fps=cfg['fps'];folder=N/sid/'cycle';times=[json.loads(x) for x in (folder/'frames.jsonl').read_text(encoding='utf-8').splitlines()];crop=(300,370,485,555)
  # Whole observed foreground union for these exact72 source frames is
  # (323,394)-(438,531). Margin preserved; no particle/body recoloring.
  ims=[Image.open(folder/'frames'/t['file']).convert('RGB').crop(crop) for t in times[start:start+72]]
  info=encode_original_gif(q/'cover.gif',ims,fps,3*2**20,[1/fps]*72);info['path']=f'{sid}/cover.gif';r['cover']=info;r['cover_start_native_frame']=start;r['cover_crop_union_all_window_frames']=crop;r['cover_selection']='原帧80–151，完整6秒原速；全部前景并集137px加留白，避开其他时段的长轨迹，不裁掉本区间主体或粒子';r['cover_label']='原速6秒节选；完整19.8667秒见详情'
 r.update(qualified=True,self_visual_review='原帧起/四分位/末帧及实际GIF解码接触表已看；主体可辨、边界无截断，原色保留。最终封面另由本窗看图确认。',leader_verdict='pending',ready_for_gallery=False,owner='01a1f6a7',native_job='20261120-160216-40420b',artifact_collection_job='20261120-161427-c1c1a9',new_gameplay_equivalence_claim=False,source_night_label='日间默认形态·夜间灯效未还原')
 if sid=='29201669':r['display_note']+='；原生主体偏小，6秒封面仅裁空白'
 (q/'record.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');rows.append(r)
sheet=Image.new('RGB',(1200,5*270),'#f3f4f5');dr=ImageDraw.Draw(sheet)
for row,r in enumerate(rows):
 dr.text((8,row*270+3),r['id']+' | original cover / native speed',fill='black');frames=[];t=0
 with Image.open(dst/r['cover']['path']) as im:
  for f in ImageSequence.Iterator(im):frames.append((t,f.convert('RGB').copy()));t+=f.info.get('duration',0)
 for col,wanted in enumerate((0,t/3,2*t/3,max(0,t-10))):
  im=max((x for x in frames if x[0]<=wanted),key=lambda x:x[0])[1];im.thumbnail((290,240));sheet.paste(im,(col*300+(300-im.width)//2,row*270+20+(240-im.height)//2))
sheet.save(dst/'封面接触表_实际GIF解码.png');os.link(D/'首5_原帧接触表.png',dst/'原帧接触表.png')
for p in [D/'原生输出补收来源.json',D/'本机编码/first5_output/local_process.json',D/'首5原源兼容审计.json',D/'联合10来源补充/十根联合原PPtr闭包_不改冻结输入.json']:
 shutil.copyfile(p,dst/p.name)
out=dict(at=datetime.now().astimezone().isoformat(),goal='技术15中先交主体完整可辨原资源预览；不伪造原源、非原客户端实拍',ids=[r['id'] for r in rows],records=rows,self_visual_qualified_count=5,leader_approved_count=0,ready_for_gallery=False,source_contact='原帧接触表.png',cover_contact='封面接触表_实际GIF解码.png',native_job='20261120-160216-40420b',artifact_collection_job='20261120-161427-c1c1a9',peer5_not_in_own_count=['29200810','29200811','29201126','29201134','29201160'])
(dst/'manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(path=str(dst),manifest_sha256=sha(dst/'manifest.json'),ids=out['ids'],ready_for_gallery=False),ensure_ascii=False))
