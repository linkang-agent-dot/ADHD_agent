"""Compress leader-approved trail approximations for detail-only web use.

Reuses approved body/trail passes; no new rendering or native-client work.
Original fifteen cover GIFs and full-size trail sources remain untouched.
"""
import json,hashlib,math
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/LastZ_20261119'
SRC=ROOT/'地痕补渲_基准直线'
OUT=ROOT/'地痕详情_轻量_1843'
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\native_20261119')
BG=(211,214,205);FPS=20;LIMIT=3*2**20
LABEL='地痕版·基准直线近似（speed0.9，非真机路径）'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def loaded(p):
 with Image.open(p) as im:return im.convert('RGBA')
def encode(frames,p,size,colors):
 small=[im.resize((size,size),Image.Resampling.LANCZOS) for im in frames]
 atlas=Image.new('RGB',(8*96,math.ceil(len(small)/8)*96),BG)
 for i,im in enumerate(small):atlas.paste(im.resize((96,96)),(i%8*96,i//8*96))
 pal=atlas.quantize(colors=colors,dither=Image.Dither.NONE)
 indexed=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in small]
 indexed[0].save(p,save_all=True,append_images=indexed[1:],duration=50,loop=0,disposal=1,optimize=True)
 expected=[hashlib.sha256(im.convert('RGB').tobytes()).hexdigest() for im in indexed]
 actual=[];durations=[]
 with Image.open(p) as im:
  for i in range(im.n_frames):
   im.seek(i);actual.extend([hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(im.info['duration']//50));durations.append(im.info['duration'])
  assert im.size==(size,size)
 assert actual==expected,'Decoded optimized GIF must preserve every quantized display frame'
 assert sum(durations)==len(frames)*50
 return small,indexed,len(durations)
def compact(r):
 e=read(Path(r['render_evidence']));out=OUT/r['id'];out.mkdir(parents=True,exist_ok=True)
 source_n=e['frames'];source_fps=e['fps'];cycle=source_n/source_fps
 # Preserve complete body cycles, include at least the 3.2s trail-age range,
 # and obey the requested six-second cap; UV need not close on the last frame.
 cycles=max(1,math.ceil((3.2-1e-6)/cycle));duration=round(cycle*cycles,6)
 assert 3.2-1e-6<=duration<=6
 count=round(duration*FPS);assert abs(count/FPS-duration)<1e-6
 indices=[round(i/FPS*source_fps) for i in range(count)]
 bodies={i:loaded(Path(e['frames_dir'])/f'{i:04d}.png') for i in set(t%source_n for t in indices)}
 trails=[loaded(Path(e['trail_phases_dir'])/f'{i:04d}.png') for i in range(e['trail_phase_count'])]
 ground=[Image.alpha_composite(Image.new('RGBA',(512,512),(*BG,255)),im) for im in trails]
 frames=[Image.alpha_composite(ground[t%len(trails)],bodies[t%source_n]).convert('RGB') for t in indices]
 gif=out/(r['id']+'_地痕版_基准直线近似_详情.gif')
 for size,colors in [(384,128),(384,96),(320,128),(320,96),(256,96)]:
  small,indexed,gif_frames=encode(frames,gif,size,colors)
  if gif.stat().st_size<=LIMIT:break
 assert gif.stat().st_size<=LIMIT,(r['id'],gif.stat().st_size)
 indexed[0].convert('RGB').save(out/'首帧.png');indexed[len(indexed)//2].convert('RGB').save(out/'中帧.png')
 sheet=Image.new('RGB',(6*160,2*182),BG);dr=ImageDraw.Draw(sheet)
 for j in range(12):
  i=round(j*(count-1)/11);x=j%6*160;y=j//6*182
  sheet.paste(indexed[i].convert('RGB').resize((160,160)),(x,y));dr.text((x+4,y+162),f'{i/FPS:.2f}s',fill=(20,30,25))
 sheet.save(out/'12帧接触表.png')
 cover=read(ROOT/r['id']/(r['id']+'.json'))
 row={'id':r['id'],'name':r['name'],'model':r['model'],'label':LABEL,'usage':'detail_only','cover_gif':cover['gif'],'cover_gif_sha256':cover['gif_sha256'],'detail_gif':str(gif),'gif':str(gif),'gif_sha256':sha(gif),'gif_bytes':gif.stat().st_size,'MiB':round(gif.stat().st_size/2**20,3),'duration_seconds':duration,'frames':count,'gif_frames':gif_frames,'fps':FPS,'width':size,'height':size,'palette_colors':colors,'first_frame':str(out/'首帧.png'),'middle_frame':str(out/'中帧.png'),'contact_sheet':str(out/'12帧接触表.png'),'source_full_gif':r['gif'],'source_full_gif_sha256':r['gif_sha256'],'render_evidence':r['render_evidence'],'render_evidence_sha256':sha(Path(r['render_evidence'])),'sampling':'Nearest existing30fps pose at20fps; resize only, no crop/interpolation/speedup; complete body cycles; UV seam allowed, no LCM requirement','body_cycles':cycles,'source_run_seconds':cycle,'full_spatial_trail_fade_preserved':True,'temporal_birth_death_simulated':False,'loop_seam':'Body cycle closes; source UV phase may jump at restart because requested short excerpt does not require LCM','leader_approximation_accepted_at':'2026-11-19T18:43:00+08:00','leader_accepted':True,'native_runtime_equivalent':False,'type_gain':'1','default_acquisition':True,'nondefault_B_count':0,'decoded_gif_matches_quantized_excerpt':True,'website_modified':False}
 write(out/(r['id']+'.json'),row)
 print('COMPACT',r['id'],duration,'s',size,'px',row['MiB'],'MiB',flush=True);return row
def main():
 OUT.mkdir(parents=True,exist_ok=True);old=read(SRC/'交付清单.json');rows=[compact(r) for r in old['records']]
 assert len(rows)==11 and all(r['duration_seconds']<=6 and r['gif_bytes']<=LIMIT for r in rows)
 covers=read(ROOT/'交付冻结.json');assert len(covers['records'])==15 and all(sha(Path(r['path']))==r['sha256'] for r in covers['records'])
 assert all(sha(Path(r['source_full_gif']))==r['source_full_gif_sha256'] for r in rows)
 font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
 sheet=Image.new('RGB',(1040,math.ceil(len(rows)/2)*296),(238,241,235));dr=ImageDraw.Draw(sheet)
 for i,r in enumerate(rows):
  x=i%2*520;y=i//2*296;dr.text((x+8,y+3),r['id']+' '+r['name']+' / 地痕近似·详情',font=font,fill=(20,45,46))
  for j,key in enumerate(['first_frame','middle_frame']):
   with Image.open(r[key]) as im:sheet.paste(im.resize((240,240)),(x+8+j*252,y+30))
  dr.text((x+8,y+271),f"{r['duration_seconds']}s / {r['MiB']}MiB / {r['width']}px·20fps",font=font,fill=(20,45,46))
 sheet.save(OUT/'首中帧接触表.png')
 summary={'updated_at':datetime.now().astimezone().isoformat(),'count':11,'label':LABEL,'usage':'detail_only','records':rows,'total_bytes':sum(r['gif_bytes'] for r in rows),'total_MiB':round(sum(r['gif_bytes'] for r in rows)/2**20,3),'maximum_seconds':max(r['duration_seconds'] for r in rows),'maximum_MiB':max(r['MiB'] for r in rows),'limits_pass':True,'original_15_cover_gif_sha_unchanged':True,'original_full_trail_gif_sha_unchanged':True,'contact_sheet':str(OUT/'首中帧接触表.png'),'website_modified':False}
 write(OUT/'交付清单.json',summary)
 write(ROOT/'网页接库映射_1843.json',{'instruction':'原15款轻量主体GIF继续作封面；本批11款压缩地痕GIF只在详情按需加载，不预载全部或替换封面','website_owner':'夜班01a1ef08','label':LABEL,'records':[{k:r[k] for k in ['id','cover_gif','cover_gif_sha256','detail_gif','gif_sha256','gif_bytes','duration_seconds','label']} for r in rows],'50016':'原粒子41待补，非原资源缺；到此为止','website_modified':False})
 (OUT/'README.md').write_text('# Last Z 地痕版：详情轻量交付\n\nleader18:43已验11款双痕位置、渐隐和完整主体；统一标“'+LABEL+'”。网页封面继续用原15款主体GIF；本目录GIF只进详情按需加载，由夜班唯一写者接库。\n\n11款每款≤6秒、≤3MiB，20fps、当前均'+str(rows[0]['width'])+'方图，总'+str(summary['total_MiB'])+'MiB，最长'+str(summary['maximum_seconds'])+'秒、最大'+str(summary['maximum_MiB'])+'MiB。以逐款清单实测字段为准。\n\n从已验源body/trail passes复合，完整画布等比缩小、不裁切、不调速、不插帧；取整段原主体周期并保留完整双痕空间渐隐。稳态地痕不是新模拟出生消亡；短片不凑LCM，允许UV在重播处有相位跳变，不宣称首尾完整原循环。原118MiB地痕长版与原15款封面均保留且SHA核实不变。\n\n[逐款清单](交付清单.json) · [首中帧接触表](首中帧接触表.png)；根目录网页接库映射_1843.json列封面与详情的精确对应路径。脚本KB/scripts/lz_trail_compact_20261119.py，仅重编码现有帧，不运行Blender/Unity/AWM。50016继续标“原粒子41待补，非原资源缺”，不在11款内。\n',encoding='utf-8')
 print('COMPACT_DONE',json.dumps({k:summary[k] for k in ['count','total_MiB','maximum_seconds','maximum_MiB','original_15_cover_gif_sha_unchanged']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
