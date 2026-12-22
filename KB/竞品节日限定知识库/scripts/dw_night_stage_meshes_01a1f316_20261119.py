"""Stage original independent-mesh FX candidates, retaining all PS limitations."""
import hashlib,json,argparse
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'美术资产/交付暂存/DW_20261119/01a1f316_夜班'
ap=argparse.ArgumentParser();ap.add_argument('--revision',choices=['r1','r2'],default='r2');REV=ap.parse_args().revision
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig')/('night_independent_meshes_01a1f316' if REV=='r1' else 'night_independent_meshes_r2_01a1f316')
MODELS={'WorldTroopSkin_Huochetou':('荣耀蒸汽号',4,3),'WorldTroopSkin_FoodCar':('汉堡餐车',2,7),'WorldTroopSkin_DiaoYuQianShuiTing':('探索者潜艇',1,5),'WorldTroopSkin_VehicleAiXinChe':('童话速递',4,10)}
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 coverage=read(ROOT/'美术资产/DW_35配置原动作GIF_覆盖与余项_20261119.json')['records'];rows=[]
 font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
 sheet=Image.new('RGB',(1024,4*280),(23,33,46));draw=ImageDraw.Draw(sheet)
 for y,(model,(name,count,ps)) in enumerate(MODELS.items()):
  source=SRC/model;e=read(source/'playback_evidence.json');fps=e['source_fps'];assert e['duration']==6 and e['frames']==round(fps*6)
  parts=e['rigid_effect_restoration']['restored_parts'];assert len(parts)==count
  out=OUT/model;out.mkdir(parents=True,exist_ok=True)
  def frame(i):
   with Image.open(source/'frames'/f'{i+1:04d}.png') as im:return im.convert('RGB')
  frames=[frame(round(i*fps/20)).resize((384,384),Image.Resampling.LANCZOS) for i in range(120)]
  atlas=Image.new('RGB',(8*96,15*96))
  for i,im in enumerate(frames):atlas.paste(im.resize((96,96)),(i%8*96,i//8*96))
  palette=atlas.quantize(colors=128,dither=Image.Dither.NONE)
  indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
  gif=out/f'{name}_原run_补{count}原FX网格_6秒节选_{REV}.gif'
  indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=50,loop=0,disposal=1,optimize=True)
  expected=[hashlib.sha256(im.convert('RGB').tobytes()).hexdigest() for im in indexed];actual=[];ms=0
  with Image.open(gif) as im:
   assert im.size==(384,384)
   for i in range(im.n_frames):
    im.seek(i);duration=im.info['duration'];ms+=duration;actual += [hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(duration//50)
  assert actual==expected and ms==6000 and gif.stat().st_size<=3*2**20,(model,gif.stat().st_size,ms)
  binding=next(r for r in coverage if r['model']==model);assert sha(Path(binding['gif']))==binding['gif_sha256']
  for x,sec in enumerate([0,1.5,3,4.5]):
   sheet.paste(frame(round(sec*fps)).resize((256,256)),(x*256,y*280));draw.text((x*256+3,y*280+258),f'{name} {sec:g}s / {count}网格',font=font,fill='white')
  frames[60].save(out/f'补网格_{REV}_中帧.png')
  row={'at':datetime.now().astimezone().isoformat(),'game':'Dark War','category':'B','model':model,'name':name,'records':binding['records'],'gif':str(gif),'gif_sha256':sha(gif),'gif_bytes':gif.stat().st_size,'duration_seconds':6,'fps':20,'width':384,'height':384,'presentation_is_excerpt':True,'source_fps':fps,'source_frames':e['frames'],'source_clip':e['clip'],'original_clip_duration_seconds':e['skeletal_run_duration'],'restored_fx_meshes':parts,'source_evidence':str(source/'playback_evidence.json'),'previous_body_gif':binding['gif'],'previous_body_gif_sha256':binding['gif_sha256'],'remaining_particle_systems':ps,'remaining_independent_meshes_in_this_source':[],'qualification':f'原主体run+{count}原独立FX网格补渲候选；{ps}原PS待补，不计完整合格B','complete_visible_appearance':False,'shader_scope':'原GLES选中keyword程序的UV/纹理/颜色运算移植；Blender混合/光栅/色彩管理不宣称等价Unity原宿主','decoded_timeline_matches_quantized_source':True,'new_qualified_A_B_C':[0,0,0],'web_modified':False}
  row['revision']=REV;row['visual_review']='待最终接触表自验'
  write(out/f'补网格_{REV}_交付.json',row);rows.append(row)
 sheet.save(OUT/f'补网格_{REV}_四款接触表.png');write(OUT/f'补网格_{REV}_清单.json',rows)
 lines=['# DW夜班：原独立FX网格补件候选','','原33根主体成品保留；网页仅01a1ef08写。以下四款均为6秒原速节选、384²、20fps、128色、≤3MiB。只交详情候选，不替换封面。','', '|款式|新增原网格|仍缺原PS|GIF MiB|','|---|---:|---:|---:|']
 for row in rows:lines.append(f"|{row['name']}|{len(row['restored_fx_meshes'])}|{row['remaining_particle_systems']}|{row['gif_bytes']/2**20:.3f}|")
 lines += ['', '**新增完整合格 A/B/C=0/0/0；新增补件候选四根/11份原MeshRenderer。** 火车新版含4网格（补齐wind_01/02），旧2网格候选保留，不重复计根。', '', '原顶点/UV/贴图/祖先TRS与原run；Almighty_D按原ShaderProgram关键词精确选分支，保留主贴图、Mask、Dissolve、Turbulence、Remap运算。车灯Quad取原APK内unity default resources，不捏造网格。原PS仍需正确Unity宿主；当前播放器2022与源2021不匹配，不能拿本轮移植补件当完整原客户端表现。', '', '逐款证据：各模型目录的`补网格_r1_交付.json`。接触表：`补网格_r1_四款接触表.png`。旧火车`交付.json`只描述早前2网格版本，请以本清单为当前候选入口。', '', '接管：`夜班接管.md`；调度：`夜班状态.json`。P&S65条/80图集GUID已定位，资源包未取到不计合格。']
 lines += ['', 'r2按原UNorm8颜色通道除255写入FLOAT_COLOR；r1因顶点色尺度错误自验退回，保留仅用于排错，不接库。']
 (OUT/'README.md').write_text('\n'.join(lines).replace('补网格_r1_',f'补网格_{REV}_')+'\n',encoding='utf-8')
 state=read(OUT/'夜班状态.json');state.update(checkpoint_at=datetime.now().astimezone().isoformat(),partial_roots=4,phase='DW四根11原独立FX网格补渲/轻量候选已交，分别仍3/7/5/10PS；P&S65非默认绑定80原图集GUID，CDN404，AWM不可达。',owned_active_blender=False)
 state['current_files']['mesh_candidates']=str(OUT/f'补网格_{REV}_清单.json');state['next_steps']=['继续P&S实际CDN资源URL拼接；先取一包核MD5，再批量','DW仅继续可证原源补件；原PS需要匹配宿主，不重复跑已证不兼容2022播放器','每整点报新增合格A/B/C；候选补件不冒充完整合格']
 write(OUT/'夜班状态.json',state)
 print(json.dumps([{'model':r['model'],'MiB':round(r['gif_bytes']/2**20,3),'parts':len(r['restored_fx_meshes']),'remaining_PS':r['remaining_particle_systems']} for r in rows],ensure_ascii=False))
if __name__=='__main__':main()
