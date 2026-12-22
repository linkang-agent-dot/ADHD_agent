"""Prepare/final-check five retake candidates, preserving approved media and full details."""
import argparse,copy,hashlib,json
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageSequence
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/LW_后半_01a1f316';E=Path('E:/CompetitorRender/LWHalf_01a1f316_20261120/交付')
OUT=A/'主体回补_5根候选_0221';MEDIA=('cover','details','original_frames','original_render_frames_mp4')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def samples(row):
 result={};elapsed=0
 with Image.open(row['cover']['path']) as gif:
  for frame in ImageSequence.Iterator(gif):
   hold=frame.info.get('duration',0)
   for n,target in enumerate((0,2000,4000,5900)):
    if n not in result and elapsed<=target<elapsed+hold:result[n]=frame.convert('RGB').copy()
   elapsed+=hold
 assert elapsed==6000 and len(result)==4
 return result
ap=argparse.ArgumentParser();ap.add_argument('--seal-reviewed',action='store_true');args=ap.parse_args()
ids=['16176','16203','16255','16274','16309'];now=datetime.now().astimezone().isoformat()
if not args.seal_reviewed:
 assert not OUT.exists(),'Keep review batch/version immutable'
 OUT.mkdir();(OUT/'逐款JSON').mkdir()
 selected={r['id']:r for r in read(E/'宽画幅5根_高光6秒_0221/manifest.json')['records']}
 selected['16203']=read(E/'宽画幅16203_尾段6秒_0221/manifest.json')['records'][0]
 master={r['id']:r for r in read(A/'manifest.json')['records']};gaps={r['id']:r for r in read(A/'阻塞清单.json')['records']}
 rows=[];sheet=Image.new('RGB',(1024,240*10),(85,97,111));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15)
 for k,sid in enumerate(ids):
  if sid in master:old=master[sid]
  else:old=next(r for r in read(Path(gaps[sid]['candidate_manifest']))['records'] if r['id']==sid)
  row=copy.deepcopy(selected[sid]);row.update(qualified=False,self_visual_review='pending final comparison',ready_for_gallery=False,leader_verdict='pending',display_label='主体偏小·待重取景',display_warnings=['主体偏小·待重取景'],retake_goal_assessment='六秒完整前景封面可辨性改善；完整周期仍按原粒子展开固定宽取景，未宣称全周期主体放大已解决',comparison_baseline_cover=copy.deepcopy(old['cover']))
  row['retake_requested_ids']=ids
  full=row['crop_union_all_frames'];window=row['cover_crop_union_selected_interval'];row['cover_linear_gain_vs_same_native_full_crop']=max(full[2]-full[0],full[3]-full[1])/max(window[2]-window[0],window[3]-window[1])
  for sub,source in enumerate((old,row)):
   for j,im in samples(source).items():
    im.thumbnail((230,210));x,y=j*256,(2*k+sub)*240;sheet.paste(im,(x+(256-im.width)//2,y+(210-im.height)//2));draw.text((x+4,y+213),sid+(' OLD ' if sub==0 else ' NEW ')+str((0,2,4,5.9)[j])+'s',font=font,fill='white')
  write(OUT/'逐款JSON'/(sid+'.json'),row);rows.append(row)
 sheet.save(OUT/'旧新实际GIF_对照.png')
 write(OUT/'manifest.json',{'at':now,'ids':ids,'records':rows,'configuration_count':5,'appearance_count':5,'new_configuration_ids':['16176','16203','16274'],'cover_replacement_only_ids':['16255','16309'],'ready_for_gallery':False,'leader_verdict':'pending','self_review':'pending final actual-GIF comparison','website_modified':False,'prior_three_R7_candidates':str(A/'R7回补三根_六秒裁空白_0115/manifest.json')})
 print(str(OUT/'旧新实际GIF_对照.png'));raise SystemExit(0)
m=read(OUT/'manifest.json');assert m['ids']==ids and not m.get('sealed_at')
snapshot=read(A/'主体回补_0221/任务与进度.json')['approved_media_at_start'];current={r['id']:r for r in read(A/'manifest.json')['records']}
for sid,media in snapshot.items():assert all(current[sid][k]['sha256']==media[k] for k in MEDIA),'Approved media must remain unchanged'
audit=[]
for row in m['records']:
 for key in MEDIA:assert sha(Path(row[key]['path']))==row[key]['sha256']
 assert row['max_foreground_edge_pixels']==row['exact_error_magenta_pixels']==0 and row['motion_changed_pixels']>0
 assert row['camera']['euler']==[45,0,0] and row['camera']['FOV']==10 and row['background_rgb']==[85,97,111]
 edge=0;elapsed=0
 with Image.open(row['cover']['path']) as gif:
  for frame in ImageSequence.Iterator(gif):
   a=np.asarray(frame.convert('RGB'));mask=np.any(a!=[85,97,111],axis=2);edge=max(edge,int(mask[0].sum()+mask[-1].sum()+mask[:,0].sum()+mask[:,-1].sum()));elapsed+=frame.info.get('duration',0)
 assert elapsed==6000 and edge==0 and Path(row['cover']['path']).stat().st_size<=3*2**20
 audit.append({'id':row['id'],'source_window':[row['cover_excerpt_start_seconds'],row['cover_excerpt_start_seconds']+6],'cover_bytes':row['cover']['bytes'],'decoded_ms':elapsed,'decoded_edge_pixels':edge,'source_foreground_removed':0,'linear_gain_vs_same_native_full_crop':row['cover_linear_gain_vs_same_native_full_crop'],'full_interval_body_size_fixed':False,'ready_for_gallery':False})
m.update(sealed_at=now,self_review='passed: actual decoded new GIFs and old/new four-timepoint comparison inspected; source/native/full-frame checks passed; full-interval small-body caveat retained')
write(OUT/'manifest.json',m)
write(OUT/'回补自验.json',{'at':now,'result':'PASS for original source/native capture and clearer six-second cover candidates; full interval size not claimed fixed','ids':ids,'records':audit,'actual_comparison':str(OUT/'旧新实际GIF_对照.png'),'new_A_B_C_after_checkpoint':[3,0,0],'new_configuration_ids':m['new_configuration_ids'],'old_approved_media_replaced':False,'website_modified':False})
(OUT/'README.md').write_text('''# 02:21主体回补：五根新候选

精确ID：16176、16203、16255、16274、16309。前三个是原阻塞的新增自验候选；16255/16309仅封面替换，不新增外观。全数ready=false待leader，旧已批版及主体偏小提醒保留。实际解码四时点与旧版同尺寸对照已看，详见回补自验.json。

两台空闲手机用既有R8 APK/R7像素取景原逻辑，1536×1024宽画幅重录完整原Timeline，原Euler45/0/0 FOV10、RGB85/97/111、原动画/PS/DLL保持。原生5根全帧0触边/粉色、原组件与时序齐；源指纹匹配、本人临时工具卸载Success且两台已归还。没有新Unity构建。

封面原速6秒：16176取7~13、16203最终13~19、16255取6~12、16274取10~16、16309取12~18秒；覆盖完整主体/高光。仅裁所选72原帧前景并集之外纯背景，删除原前景0。16203的10~16秒仍偏小，留历史，最终采用末6秒紫球/收束完整段。全长GIF/原生MP4/PNG ZIP按manifest指针保留，未声称全周期主体尺寸已经修好；本批只证明所选封面可辨性改善。

另外16184/16189/16215已有R7实录与六秒前景裁空白候选，夜班LW回补三根封面_交付与接管_20261120.md记leader02:57已批封面替换，小主体标签仍保留。本次复用原证据，不重复相同参数。完整8ID请求在../主体回补_0221/任务与进度.json。

E:/CompetitorRender/LWHalf_01a1f316_20261120保存本窗新输入、原生暂存与大媒体；交付目录中的同名目录连接仅指向本窗新E目录，原历史缓存不动不删。没有C盘新大媒体堆积，没有改网页。接库前由leader按本5ID与SHA批准，再由夜班替换；来源是中性原通道预览，不是完整原客户端实拍。
''',encoding='utf-8')
print(json.dumps({'result':'PASS','ids':ids,'audit':audit,'manifest':str(OUT/'manifest.json')},ensure_ascii=False))
