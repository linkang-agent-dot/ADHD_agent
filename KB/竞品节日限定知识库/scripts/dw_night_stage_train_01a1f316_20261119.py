"""Stage a scoped rigid-FX restoration, without promoting remaining PS gaps."""
import json,math,hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'美术资产/交付暂存/DW_20261119/01a1f316_夜班'
B=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion\batch_20261119_single_rig\four_transform')
P=B/'fresnel_night_01a1f316/WorldTroopSkin_Huochetou'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def main():
 out=OUT/'WorldTroopSkin_Huochetou';out.mkdir(parents=True,exist_ok=True)
 e=read(P/'playback_evidence.json');assert e['frames']==600 and len(e['rigid_effect_restoration']['restored_parts'])==2
 def frame(i):
  with Image.open(P/'frames'/f'{i+1:04d}.png') as im:return im.convert('RGB')
 source_frames=[frame(round(i*30/20)) for i in range(120)]
 frames=[im.resize((384,384),Image.Resampling.LANCZOS) for im in source_frames]
 atlas=Image.new('RGB',(8*96,15*96))
 for i,im in enumerate(frames):atlas.paste(im.resize((96,96)),(i%8*96,i//8*96))
 pal=atlas.quantize(colors=128,dither=Image.Dither.NONE);indexed=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in frames]
 gif=out/'荣耀蒸汽号_原run_补2原FX网格_效果仍待补.gif'
 indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=50,loop=0,disposal=1,optimize=True)
 expected=[hashlib.sha256(im.convert('RGB').tobytes()).hexdigest() for im in indexed];actual=[];ms=0
 with Image.open(gif) as im:
  for i in range(im.n_frames):
   im.seek(i);dur=im.info['duration'];ms+=dur;actual += [hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(dur//50)
 assert actual==expected and ms==6000 and gif.stat().st_size<=3*2**20
 font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',16)
 sheet=Image.new('RGB',(4*256,4*280),(23,33,46));dr=ImageDraw.Draw(sheet)
 for i in range(16):
  n=round(i*599/15);x=i%4*256;y=i//4*280;sheet.paste(frame(n).resize((256,256)),(x,y));dr.text((x+4,y+260),f'{n/30:.2f}s / 2FX meshes',font=font,fill='white')
 sheet.save(out/'20秒源周期_16帧表.png');frames[0].save(out/'首帧.png');frames[60].save(out/'中帧.png')
 row={'at':datetime.now().astimezone().isoformat(),'game':'Dark War','category':'B','model':e['model'],'name':'荣耀蒸汽号','id':'40008','id_binding':'请以原配置key核对，生成脚本随后从覆盖表绑定，不以名称猜ID','gif':str(gif),'gif_sha256':sha(gif),'gif_bytes':gif.stat().st_size,'duration_seconds':6,'fps':20,'frames':120,'width':384,'height':384,'original_clip_duration_seconds':e['skeletal_run_duration'],'combined_source_seconds':e['duration'],'source_frames':600,'restored_fx_meshes':e['rigid_effect_restoration']['restored_parts'],'source_evidence':str(P/'playback_evidence.json'),'source_evidence_sha256':sha(P/'playback_evidence.json'),'full_contact':str(out/'20秒源周期_16帧表.png'),'qualification':'本体原run+2原刚体FX网格补渲；3PS及wind_01/02仍待补，不计完整合格B','complete_visible_appearance':False,'remaining_particle_systems':3,'remaining_meshes':['wind_01','wind_02'],'shader_scope':'original GLES Fresnel/UV math in Blender additive material; exact original Unity runtime not claimed','decoded_timeline_matches_quantized_source':True,'new_qualified_A_B_C':[0,0,0],'web_modified':False}
 cov=read(ROOT/'美术资产/DW_35配置原动作GIF_覆盖与余项_20261119.json')
 binding=next(r for r in cov['records'] if r['model']==e['model']);row['records']=binding['records'];row.pop('id');row.pop('id_binding')
 row['previous_body_gif']=binding['gif'];row['previous_body_gif_sha256']=binding['gif_sha256']
 assert sha(Path(binding['gif']))==binding['gif_sha256']
 write(out/'交付.json',row)
 (OUT/'README.md').write_text('# DW夜班：01a1f316暂存交付\n\n接管原33根已上线主体，不重做冻结成品，网页仅夜班01a1ef08写。\n\n当前新增：荣耀蒸汽号补2份原刚体FX网格，原顶点/UV/贴图/Fresnel与UV公式；源20秒/600帧，共同固定镜头。详情截段6秒/384方图/20fps/128色≤3MiB；不是完整20秒循环。\n\n**仍缺3原PS及wind_01/02，不计完整合格B**。本小时新增合格A/B/C=0/0/0；只记新增补件候选1根。[逐款证据](WorldTroopSkin_Huochetou/交付.json)及20秒16帧表随附；原主体GIF SHA不变。未运行Unity/AWM Editor、未改网页或原共享索引。\n',encoding='utf-8')
 print(json.dumps({k:row[k] for k in ['model','gif','gif_bytes','duration_seconds','records','remaining_particle_systems','remaining_meshes']},ensure_ascii=False))
if __name__=='__main__':main()
