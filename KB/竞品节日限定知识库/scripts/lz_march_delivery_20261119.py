"""Encode completed Last Z native frame cycles and make reviewable staged deliveries."""
import argparse,hashlib,json,math
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';OUT=ART/'交付暂存/LastZ_20261119';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\native_20261119');BG=(23,33,46)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def rgb(p):
 with Image.open(p) as im:
  im=im.convert('RGBA');bg=Image.new('RGBA',im.size,(*BG,255));return Image.alpha_composite(bg,im).convert('RGB')
def evidence_path(folder):
 for name in ['render_complete_alpha_r3.json','render_complete_alpha_r2.json','render_complete.json']:
  if (folder/name).is_file():return folder/name
 return folder/'render_complete.json'
def finish(folder):
 d=json.loads((folder/'prepared.json').read_text(encoding='utf-8'));ep=evidence_path(folder);e=json.loads(ep.read_text(encoding='utf-8'));count=e['frames'];fps=e['fps'];out=OUT/d['id'];out.mkdir(parents=True,exist_ok=True)
 framefolder=Path(e.get('frames_dir',str(folder/'frames')))
 frames=[rgb(framefolder/f'{i:04d}.png') for i in range(count)]
 # Sample every original frame for one stable palette; encode full original timeline.
 atlas=Image.new('RGB',(8*128,math.ceil(count/8)*148),BG);draw=ImageDraw.Draw(atlas)
 for i,im in enumerate(frames):x=i%8*128;y=i//8*148;atlas.paste(im.resize((128,128)),(x,y));draw.text((x+4,y+130),f'{i/fps:.3f}s',fill='white')
 palette=atlas.quantize(colors=256,dither=Image.Dither.NONE);indexed=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames];durations=[10*(round((i+1)*100/fps)-round(i*100/fps)) for i in range(count)]
 gif=out/(d['id']+'_'+d['model']+'_原行进.gif');indexed[0].save(gif,save_all=True,append_images=indexed[1:],duration=durations,loop=0,disposal=2,optimize=False)
 expected=[]
 for im,duration in zip(indexed,durations):expected += [hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(duration//10)
 actual=[]
 with Image.open(gif) as im:
  n=im.n_frames
  for i in range(n):im.seek(i);actual += [hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()]*(im.info['duration']//10)
 assert expected==actual
 atlas.save(out/'完整周期接触表.png');frames[0].save(out/'首帧.png');frames[count//2].save(out/'中帧.png')
 inv=json.loads((C/'inventory.json').read_text(encoding='utf-8'));r=next(r for r in inv['records'] if r['id']==d['id'])
 audit=[]
 for co in r['components']:
  if co['type'] in ['ParticleSystem','TrailRenderer']:
   t=co['data'];row={'path':co['path'],'type':co['type'],'active_in_hierarchy':co['active_in_hierarchy'],'enabled':t.get('m_Enabled'),'play_on_awake':t.get('playOnAwake'),'emission_enabled':t.get('EmissionModule',{}).get('enabled'),'source_id':co['id']}
   audit.append(row)
 activeps=[a for a in audit if a['active_in_hierarchy'] and a['type']=='ParticleSystem' and a['emission_enabled']]
 trails=[a for a in audit if a['active_in_hierarchy'] and a['type']=='TrailRenderer' and a['enabled'] is not False]
 gaps=[]
 if activeps:gaps.append(f'{len(activeps)}个原初始激活且Emission启用的粒子节点未还原；不能算完整表现')
 if trails:gaps.append(f'{len(trails)}个原轮胎地面TrailRenderer未渲染；主体原run独立可审，完整游戏地面尾迹未证')
 gaps+=['原Unity Shader/场景光照未在Unity运行；本品为原网格+原贴图+原run离线还原','固定斜俯视玩家式镜头，未宣称精确复现原客户端相机']
 table=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\lastz\tables\decoration.csv')
 entry={k:d[k] for k in ['key','id','name','model','source_row','source_prefab','source_prefab_sha256','root_id','source_avatar_id']}
 entry.update(type_gain=d['source_row']['type_gain'],default_acquisition=d['source_row']['type_gain']=='1',source_table=str(table),source_table_sha256=sha(table))
 entry.update(source_clip=e['source_clip'],source_clip_id=e['source_clip_id'],source_clip_bundle=d['samples']['source_bundle'],source_clip_bundle_sha256=sha(Path(d['samples']['source_bundle'])))
 entry.update(source_duration_seconds=e['source_duration_seconds'],source_loop=e['source_loop'],duration_seconds=sum(durations)/1000,source_sample_rate=d['samples']['source_sample_rate'],rendered_frames=count,gif_frames=n)
 entry.update(gif=str(gif),gif_sha256=sha(gif),gif_bytes=gif.stat().st_size,frame_durations_ms=durations,decoded_timeline_matches_original_quantized_frames=True)
 entry.update(first_frame=str(out/'首帧.png'),middle_frame=str(out/'中帧.png'),all_frames_contact_sheet=str(out/'完整周期接触表.png'),source_prepared=str(folder/'prepared.json'),source_prepared_sha256=sha(folder/'prepared.json'))
 entry.update(has_dynamic=True,qualification='待逐款目视审查',body_original_run_accepted=False,complete_game_presentation_accepted=False,initial_visible_emitting_particle_count=len(activeps),initial_visible_trail_count=len(trails),effects_audit=audit,gaps=gaps,website_modified=False)
 entry['uv_evidence']={'original_material_offset_values':[{'path':me['path'],'material':m['name'],'floats':[(k,v) for k,v in m['data']['m_SavedProperties']['m_Floats'] if any(key in k for key in ['Offset','SheetAnimation','TFOffset'])]} for me in d['meshes'] for m in me['materials']],'method':'Use original UV0/material offsets and original wheel/bone movement; no invented tread speed. Runtime overrides remain unverified.'}
 entry.update(evidence=str(ep),evidence_sha256=sha(ep),render_revision=e.get('render_revision','native_r1'))
 write(out/(d['id']+'.json'),entry);print('STAGED',d['id'],d['name'],n,entry['duration_seconds'],'activePS',len(activeps),'trails',len(trails),flush=True);return entry
def batch_sheet(rows):
 f=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',19);sheet=Image.new('RGB',(1040,math.ceil(len(rows)/2)*300),(238,241,235));dr=ImageDraw.Draw(sheet)
 for i,r in enumerate(rows):
  x=i%2*520;y=i//2*300;dr.text((x+8,y+4),f"{r['id']} {r['name']} / {r['model'].replace('WorldTroop_','')}",font=f,fill=(20,45,46))
  for col,k in enumerate(['first_frame','middle_frame']):
   with Image.open(r[k]) as im:sheet.paste(im.resize((240,240)),(x+8+col*252,y+33))
  dr.text((x+8,y+275),f"{r['duration_seconds']}秒 / PS缺{r['initial_visible_emitting_particle_count']} / 地痕待核{r['initial_visible_trail_count']}",font=f,fill=(20,45,46))
 p=ART/'审查接触表/20261119'/f'LastZ_{len(rows)}款_首中帧_20261119.png';p.parent.mkdir(parents=True,exist_ok=True);sheet.save(p);return p
def main():
 rows=[]
 for folder in sorted((C/'models').iterdir()):
  if not evidence_path(folder).is_file():continue
  if folder.name.startswith('WorldTroop_004') and not (folder/'render_complete_alpha_r2.json').is_file():continue
  d=json.loads((folder/'prepared.json').read_text(encoding='utf-8'));delivery=OUT/d['id']/(d['id']+'.json')
  old=json.loads(delivery.read_text(encoding='utf-8')) if delivery.is_file() else None
  rows.append(old if old and old['evidence_sha256']==sha(evidence_path(folder)) else finish(folder))
 rows.sort(key=lambda r:int(r['id']));sheet=batch_sheet(rows)
 write(OUT/'交付清单.json',{'updated_at':datetime.now().astimezone().isoformat(),'records':rows,'count':len(rows),'contact_sheet':str(sheet),'website_modified':False,'default_acquisition_note':'15款常规车的原type_gain均为1；不是15款付费/节日皮肤。S4恐龙三款另列。'})
 print('MANIFEST',len(rows),str(sheet))
if __name__=='__main__':main()
