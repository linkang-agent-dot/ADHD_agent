"""Re-encode eleven existing accepted Last Z body cycles as lightweight covers.

No new rendering, particles, trail simulation, device work, or website mutation.
Original GIFs remain byte-identical and are mapped to detail-only use.
"""
import argparse,hashlib,json,math
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
OUT=ROOT/'封面轻量_2210'
IDS=['50003','50004','50006','50007','50008','50010','50011','50012','50014','50015','50016']
FPS=20;LIMIT=3*2**20;BG=(23,33,46)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def original_rows():
 rows=[]
 for id_ in IDS:
  row=read(ROOT/id_/(id_+'.json'));assert row['id']==id_ and row['key']=='lastz-skin-'+id_
  gif=Path(row['gif']);assert sha(gif)==row['gif_sha256']
  ep=Path(row['evidence']);e=read(ep);assert sha(ep)==row['evidence_sha256']
  source=Path(e.get('frames_dir',str(ep.parent/'frames')));assert source.is_dir(),source
  assert e['source_loop'] and e['frames']/e['fps']<=6,(id_,e['frames'],e['fps'])
  assert (source/'0000.png').is_file() and (source/f"{e['frames']-1:04d}.png").is_file()
  rows.append((row,e,source))
 return rows
def rgb(p):
 with Image.open(p) as im:
  im=im.convert('RGBA');canvas=Image.new('RGBA',im.size,(*BG,255));return Image.alpha_composite(canvas,im).convert('RGB')
def encode(frames,path,size,colors):
 small=[im.resize((size,size),Image.Resampling.LANCZOS) for im in frames]
 atlas=Image.new('RGB',(8*96,math.ceil(len(small)/8)*96),BG)
 for i,im in enumerate(small):atlas.paste(im.resize((96,96)),(i%8*96,i//8*96))
 palette=atlas.quantize(colors=colors,dither=Image.Dither.NONE)
 indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in small]
 indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=50,loop=0,disposal=1,optimize=True)
 expected=[hashlib.sha256(im.convert('RGB').tobytes()).hexdigest() for im in indexed];actual=[];durations=[]
 with Image.open(path) as im:
  assert im.size==(size,size)
  for i in range(im.n_frames):
   im.seek(i);duration=im.info['duration'];assert duration%50==0
   durations.append(duration);actual += [hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(duration//50)
 assert expected==actual and sum(durations)==len(frames)*50
 assert len(set(actual))>1,'Expected original run motion, not a still'
 return indexed,len(durations)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--preflight',action='store_true');args=ap.parse_args()
 sources=original_rows()
 if args.preflight:
  print(json.dumps([{'id':r['id'],'model':r['model'],'original_MiB':round(Path(r['gif']).stat().st_size/2**20,3),'cycle_seconds':e['frames']/e['fps'],'source_revision':e.get('render_revision'),'source_frames':str(p)} for r,e,p in sources],ensure_ascii=False));return
 OUT.mkdir(exist_ok=True);rows=[];font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
 batch=Image.new('RGB',(1040,math.ceil(len(IDS)/2)*298),(238,241,235));dr=ImageDraw.Draw(batch)
 for j,(r,e,source) in enumerate(sources):
  id_=r['id'];duration=e['frames']/e['fps'];count=round(duration*FPS);assert abs(count/FPS-duration)<1e-6
  indices=[round(i*e['fps']/FPS) for i in range(count)];assert max(indices)<e['frames']
  frames=[rgb(source/f'{i:04d}.png') for i in indices]
  out=OUT/id_;out.mkdir(exist_ok=True);gif=out/f"{id_}_{r['model']}_轻量封面.gif"
  for size,colors in [(384,128),(384,96),(320,128)]:
   indexed,gif_frames=encode(frames,gif,size,colors)
   if gif.stat().st_size<=LIMIT:break
  assert gif.stat().st_size<=LIMIT and duration<=6
  indexed[0].convert('RGB').save(out/'首帧.png');indexed[count//2].convert('RGB').save(out/'中帧.png')
  contact=Image.new('RGB',(6*160,2*181),BG);cd=ImageDraw.Draw(contact)
  for i in range(12):
   n=round(i*(count-1)/11);x=i%6*160;y=i//6*181;contact.paste(indexed[n].convert('RGB').resize((160,160)),(x,y));cd.text((x+3,y+162),f'{n/FPS:.2f}s',fill='white')
  contact.save(out/'完整周期12帧表.png')
  # Keep the source qualification/gaps separate from re-encoding validation.
  row={'id':id_,'key':r['key'],'name':r['name'],'model':r['model'],'type_gain':str(r['type_gain']),'default_acquisition':True,'nondefault_B_count':0,'usage':'cover','cover_gif':str(gif),'cover_gif_sha256':sha(gif),'gif':str(gif),'gif_sha256':sha(gif),'gif_bytes':gif.stat().st_size,'MiB':round(gif.stat().st_size/2**20,3),'duration_seconds':duration,'fps':FPS,'frames':count,'gif_frames':gif_frames,'width':size,'height':size,'palette_colors':colors,'source_frames':e['frames'],'source_fps':e['fps'],'source_frame_indices':indices,'original_clip_seconds':e['source_duration_seconds'],'original_source_loop':e['source_loop'],'body_cycles':1,'complete_body_cycle':True,'sampling':'Nearest existing original30fps frame at20fps, full canvas resized, no crop, no speedup, no interpolation','detail_original_gif':r['gif'],'detail_original_gif_sha256':r['gif_sha256'],'detail_original_bytes':Path(r['gif']).stat().st_size,'source_evidence':r['evidence'],'source_evidence_sha256':r['evidence_sha256'],'source_revision':e.get('render_revision'),'source_gaps':r.get('gaps',[]),'source_qualification':r.get('qualification'),'complete_game_presentation_accepted':False,'effect_gap_label':'原粒子41待补，非原资源缺' if id_=='50016' else '主体通过；原Trail宿主表现未等价，已验基准直线地痕版仅详情','contact_sheet':str(out/'完整周期12帧表.png'),'first_frame':str(out/'首帧.png'),'middle_frame':str(out/'中帧.png'),'decoded_timeline_matches_quantized_source':True,'visual_review':'待目视','website_modified':False}
  assert sha(Path(r['gif']))==r['gif_sha256'];write(out/(id_+'.json'),row);rows.append(row)
  x=j%2*520;y=j//2*298;dr.text((x+7,y+4),f"{id_} {r['name']} / {r['model'].replace('WorldTroop_','')}",font=font,fill=(20,45,46))
  for col,i in enumerate([0,count//2]):batch.paste(indexed[i].convert('RGB').resize((240,240)),(x+7+col*252,y+31))
  dr.text((x+7,y+274),f'{duration:g}s / {row["MiB"]}MiB / {size}px·20fps',font=font,fill=(20,45,46))
  print('COVER',id_,duration,size,row['MiB'],flush=True)
 batch.save(OUT/'11款首中帧接触表.png')
 summary={'updated_at':datetime.now().astimezone().isoformat(),'authority':'leader22:09原11款超重封面轻量化，原长版改详情；不恢复LastZ原宿主/真机','count':len(rows),'records':rows,'total_MiB':round(sum(r['gif_bytes'] for r in rows)/2**20,3),'maximum_MiB':max(r['MiB'] for r in rows),'maximum_seconds':max(r['duration_seconds'] for r in rows),'limits_pass':True,'original_full_gif_sha_unchanged':True,'default_acquisition':True,'new_nondefault_B_count':0,'web_owner':'夜班01a1ef08','website_modified':False,'visual_review':'待目视','contact_sheet':str(OUT/'11款首中帧接触表.png')}
 write(OUT/'manifest.json',summary)
 mapping=[{k:r[k] for k in ['id','key','cover_gif','cover_gif_sha256','gif_bytes','duration_seconds','detail_original_gif','detail_original_gif_sha256','effect_gap_label']} for r in rows]
 write(OUT/'网页接库映射_2210.json',{'instruction':'本11款轻量GIF作封面；原长GIF转详情按需加载；其余4原封面与已验地痕详情映射保留。只交映射，不改网页。','supersedes':'18:43原15封面保持不换的口径仅这11款被22:09新授权覆盖','records':mapping,'website_modified':False})
 (OUT/'README.md').write_text('# Last Z：11款轻量封面\n\nleader22:09要求：本目录11款改作封面，原长GIF转详情按需加载。网页仅夜班01a1ef08接入；本窗口未写网页。\n\n复用已验原主体源帧，逐款完整一个原run周期，不裁切、不调速、不补帧；384²/20fps/128色优先，≤6秒/≤3MiB。当前总'+str(summary['total_MiB'])+'MiB，最大'+str(summary['maximum_MiB'])+'MiB，最长'+str(summary['maximum_seconds'])+'秒。完整源周期与采样帧号在逐款JSON。\n\n原长版不移动不覆盖，字节SHA保持；通过网页接库映射_2210.json转挂详情。11款清单见manifest.json；11款首中帧接触表.png及逐款12帧表供审。其余4封面保持；18:43已验地痕轻量详情另保留。\n\n全部type_gain=1默认获取，不新增非默认B。只改变编码与展示分工，保留原效果缺口：50016原粒子41待补、非原资源缺；其他款原Trail宿主未等价，基准直线近似仍只详情。旧冻结记录/18:43映射保存历史，本次22:09映射是这11封面的最新覆盖。\n\n工具：KB/scripts/lz_cover_compact_2210_20261119.py（--preflight可只核源）。未运行Blender/Unity/AWM。\n',encoding='utf-8')
 print('COVERS_DONE',json.dumps({k:summary[k] for k in ['count','total_MiB','maximum_MiB','maximum_seconds']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
