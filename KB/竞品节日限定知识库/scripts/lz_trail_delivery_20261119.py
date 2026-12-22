"""Composite native ground/body passes and encode exact combined UV/run period."""
import json,hashlib,math,sys
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
import lz_march_delivery_20261119 as original
C=original.C;OUT=original.OUT/'地痕补渲_基准直线';BG=(211,214,205)
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def finish(folder):
 ep=folder/'render_complete_trail_reference_r1.json';e=json.loads(ep.read_text(encoding='utf-8'));d=json.loads((C/'models'/e['model']/'prepared.json').read_text(encoding='utf-8'))
 out=OUT/e['id'];out.mkdir(parents=True,exist_ok=True)
 n=e['frames'];ph=e['trail_phase_count'];count=math.lcm(n,ph);fps=e['fps']
 bodies=[Image.open(Path(e['frames_dir'])/f'{i:04d}.png').convert('RGBA') for i in range(n)]
 trails=[Image.open(Path(e['trail_phases_dir'])/f'{i:04d}.png').convert('RGBA') for i in range(ph)]
 assert all(im.getchannel('A').getbbox() is not None for im in bodies+trails)
 bounds=[im.getchannel('A').getbbox() for im in bodies+trails]
 assert all(b[0]>0 and b[1]>0 and b[2]<512 and b[3]<512 for b in bounds),bounds
 ground=[Image.alpha_composite(Image.new('RGBA',(512,512),(*BG,255)),im) for im in trails]
 frames=[Image.alpha_composite(ground[i%ph],bodies[i%n]).convert('RGB') for i in range(count)]
 atlas=Image.new('RGB',(12*96,math.ceil(count/12)*114),BG);dr=ImageDraw.Draw(atlas)
 for i,im in enumerate(frames):
  x=i%12*96;y=i//12*114;atlas.paste(im.resize((96,96)),(x,y));dr.text((x+2,y+97),f'{i/fps:.3f}s',fill=(20,30,25))
 palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
 durations=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)]
 gif=out/(e['id']+'_'+e['model']+'_原行进_地痕基准直线.gif')
 indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,disposal=2,optimize=False)
 expected=[]
 for im,dur in zip(indexed,durations):expected.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(dur//10))
 actual=[]
 with Image.open(gif) as im:
  gifframes=im.n_frames
  for i in range(gifframes):im.seek(i);actual.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(im.info['duration']//10))
 assert actual==expected
 frames[0].save(out/'首帧.png');frames[count//2].save(out/'中帧.png');atlas.save(out/'完整周期接触表.png')
 # First ten phases retain trail changes with one fixed body frame for review.
 sample=Image.new('RGB',(5*256,2*280),BG);sdr=ImageDraw.Draw(sample)
 for i in range(ph):
  x=i%5*256;y=i//5*280;im=Image.alpha_composite(ground[i],bodies[0]).convert('RGB');sample.paste(im.resize((256,256)),(x,y));sdr.text((x+5,y+260),f'UV phase {i}/10',fill=(20,30,25))
 sample.save(out/'地痕10相位.png')
 trailhashes={hashlib.sha256(im.tobytes()).hexdigest() for im in trails};assert len(trailhashes)>1
 row={'id':e['id'],'name':d['name'],'model':e['model'],'type_gain':'1','default_acquisition':True,'skin_count_nondefault':0,'qualification':'地痕基准直线候选，待leader验收；主体原run已通过','gif':str(gif),'gif_sha256':sha(gif),'gif_bytes':gif.stat().st_size,'frames':count,'gif_frames':gifframes,'fps':fps,'duration_seconds':count/fps,'body_original_cycle_frames':n,'trail_uv_cycle_frames':ph,'combined_period_basis':'LCM(original run frames, ten source UV phases), both wrap at endpoint','decoded_timeline_matches_rendered_quantized_frames':True,'all_alpha_bounds_inside_canvas':True,'trail_distinct_phase_images':len(trailhashes),'first_frame':str(out/'首帧.png'),'middle_frame':str(out/'中帧.png'),'contact_sheet':str(out/'完整周期接触表.png'),'trail_phase_sheet':str(out/'地痕10相位.png'),'render_evidence':str(ep),'render_evidence_sha256':sha(ep),'trail_reference':e['trail_reference'],'source_body_prepared_sha256':e['source_prepared_sha256'],'website_modified':False,'leader_accepted':False,'original_client_runtime_verified':False}
 write(out/(e['id']+'.json'),row);print('TRAIL_STAGED',e['id'],count,row['duration_seconds'],len(trailhashes),flush=True);return row
def manifest(rows):
 font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18);sheet=Image.new('RGB',(1040,math.ceil(len(rows)/2)*296),(238,241,235));dr=ImageDraw.Draw(sheet)
 for i,r in enumerate(rows):
  x=i%2*520;y=i//2*296;dr.text((x+8,y+4),r['id']+' '+r['name']+' / 原地痕基准直线',font=font,fill=(20,45,46))
  for j,key in enumerate(['first_frame','middle_frame']):
   with Image.open(r[key]) as im:sheet.paste(im.resize((240,240)),(x+8+j*252,y+31))
  dr.text((x+8,y+272),str(r['duration_seconds'])+'秒 / 0.9基准 / 待leader验收',font=font,fill=(20,45,46))
 p=OUT/'首中帧接触表.png';sheet.save(p);write(OUT/'交付清单.json',{'updated_at':datetime.now().astimezone().isoformat(),'count':len(rows),'records':rows,'contact_sheet':str(p),'classification':'11款全type_gain1默认获取，不计非默认B','website_modified':False})
 (OUT/'README.md').write_text('# Last Z 原地痕补渲：基准直线候选\n\n'+str(len(rows))+'款。原主体run、原轮胎位置/TRS、原宽度/渐隐/贴图、原UberFX无关键词分支及UV(-3,0)已用于离线候选。原代码两组交替启用，本次取初始等状态分支的Trail_1两条，未重复叠四条。\n\n展示输入为源码归一基准speed=0.9、稳态直线，time=3.2/(speed/0.9)。这是可复核的离线场景，不是实测服务器速度或真机轨迹。带纹理的带状网格为解析重建，Unity逐帧点插入、Tile相位、地形与原相机仍未实机核对。地痕地面层与原主体层共用固定相机合成；背景改为浅灰便于看清原棕黑地痕，未增强原颜色/Alpha。\n\nGIF周期取原run与10帧UV周期的最小公倍数，原30fps。主体与地痕均完整留在画布内。候选另存，原已验15款不覆盖。11款仍属默认获取；50016另有原粒子41个缺口，不在本批。\n\n入口：[交付清单](交付清单.json) · [首中帧](首中帧接触表.png)。逐款附全周期表及10相位表；待leader决定是否接库/保留参考限定。\n',encoding='utf-8')
if __name__=='__main__':
 args=sys.argv[1:];rows=[]
 for folder in sorted((C/'trail_reference_r1').iterdir()):
  if not (folder/'render_complete_trail_reference_r1.json').is_file():continue
  e=json.loads((folder/'render_complete_trail_reference_r1.json').read_text(encoding='utf-8'))
  old=OUT/e['id']/(e['id']+'.json')
  if args and e['id'] not in args:
   if old.is_file():rows.append(json.loads(old.read_text(encoding='utf-8')))
   continue
  rows.append(finish(folder))
 if rows:
  manifest(sorted(rows,key=lambda r:r['id']))
  print('TRAIL_MANIFEST',len(rows),'frames',sum(r['frames'] for r in rows),'MiB',round(sum(r['gif_bytes'] for r in rows)/2**20,2),flush=True)
