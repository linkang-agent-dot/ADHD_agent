"""Record completed human visual review and independently re-read staged GIF/source evidence."""
import hashlib,json,math
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageChops,ImageStat
from lz_march_delivery_20261119 import C,OUT,ART,sha,write,batch_sheet
def main():
 inv=json.loads((C/'inventory.json').read_text(encoding='utf-8'));manifest=json.loads((OUT/'交付清单.json').read_text(encoding='utf-8'));rows=manifest['records'];checks=[]
 assert len(rows)==15
 for r in rows:
  source=next(s for s in inv['records'] if s['id']==r['id']);renderers={c['path']:c for c in source['components'] if c['type']=='ParticleSystemRenderer'}
  for a in r['effects_audit']:
   if a['type']=='ParticleSystem':a['renderer_enabled']=renderers.get(a['path'],{}).get('data',{}).get('m_Enabled')
  active=[a for a in r['effects_audit'] if a['type']=='ParticleSystem' and a['active_in_hierarchy'] and a['emission_enabled'] and a['renderer_enabled'] is not False]
  r['initial_visible_emitting_particle_count']=len(active)
  p=Path(r['gif']);assert sha(p)==r['gif_sha256'];assert sha(Path(r['evidence']))==r['evidence_sha256'];assert sha(Path(r['source_prepared']))==r['source_prepared_sha256'];assert sha(Path(r['source_prefab']))==r['source_prefab_sha256'];assert sha(Path(r['source_clip_bundle']))==r['source_clip_bundle_sha256']
  durations=[];changes=0;first=None;last=None
  with Image.open(p) as im:
   assert im.size==(512,512);assert im.n_frames==r['gif_frames']
   for i in range(im.n_frames):
    im.seek(i);cur=im.convert('RGB');durations.append(im.info['duration'])
    if last is not None and ImageChops.difference(cur,last).getbbox():changes+=1
    if first is None:first=cur.copy()
    # Four extreme corners must stay at the same clean background palette color.
    assert len({cur.getpixel(xy) for xy in [(0,0),(511,0),(0,511),(511,511)]})==1
    last=cur.copy()
  assert changes>0;assert abs(sum(durations)/1000-r['duration_seconds'])<.001;assert abs(r['source_duration_seconds']-r['duration_seconds'])<.006
  e=json.loads(Path(r['evidence']).read_text(encoding='utf-8'));framefolder=Path(e.get('frames_dir',str(Path(r['evidence']).parent/'frames')));bboxes=[]
  for i in range(r['rendered_frames']):
   with Image.open(framefolder/f'{i:04d}.png') as im:
    bbox=im.getchannel('A').getbbox();assert bbox and bbox[0]>0 and bbox[1]>0 and bbox[2]<512 and bbox[3]<512;bboxes.append(bbox)
  r.update(body_original_run_accepted=True,reviewed_all_frames=True,visual_reviewed_at=datetime.now().astimezone().isoformat(),visual_review_basis='逐款打开全周期接触表；首中帧总表；透明材质修复后复核004车系同帧及全周期。原网格/贴图/原run齐，主体在全部原帧内完整可辨。')
  nofx=not active and not r['initial_visible_trail_count'];r['source_initial_visible_component_set_complete']=nofx
  # Game runtime is a separate claim from the offline appearance review.
  r['complete_game_presentation_accepted']=False
  if active:r['qualification']='主体原run可审；原粒子与地面尾迹待补，完整表现未过'
  elif r['initial_visible_trail_count']:r['qualification']='主体原run通过；轮胎地面尾迹待补，完整表现未过'
  else:r['qualification']='原本体动作与已知初始可见组件通过；原客户端Shader/镜头等价未证'
  r['leader_verdict']='待leader复核';r['leader_note']=''
  if r['id']=='50016':
   r['gaps'][0]=f'{len(active)}个原初始激活、Emission启用且Renderer开启的粒子节点未还原；不能算完整表现'
  r['verification']={'sha256_ok':True,'decoded_frames':r['gif_frames'],'changed_frame_transitions':changes,'decoded_duration_seconds':sum(durations)/1000,'all_native_frame_alpha_bounds_inside_canvas':True,'source_frames_checked':len(bboxes),'clean_four_corners_all_gif_frames':True}
  write(OUT/r['id']/(r['id']+'.json'),r);checks.append({'id':r['id'],'result':'PASS','body_review':r['qualification'],'particle_gap':len(active),'trail_gap':r['initial_visible_trail_count'],**r['verification']})
 manifest.update(records=rows,body_original_run_accepted_count=15,known_initial_visible_components_complete_count=sum(r['source_initial_visible_component_set_complete'] for r in rows),complete_game_presentation_count=0,full_effects_gap_count=sum(not r['source_initial_visible_component_set_complete'] for r in rows),leader_review_pending=True)
 manifest['contact_sheet']=str(batch_sheet(rows));write(OUT/'交付清单.json',manifest)
 first10={**manifest,'records':rows[:10],'count':10,'body_original_run_accepted_count':10,'full_effects_gap_count':sum(not r['source_initial_visible_component_set_complete'] for r in rows[:10]),'contact_sheet':str(batch_sheet(rows[:10]))};write(OUT/'首批10款_交接.json',first10)
 write(OUT/'验收结果.json',{'result':'PASS','scope':'来源、原周期编码、主体完整性；不把粒子/地痕缺口或原客户端运行当作通过','records':checks,'frames':sum(r['rendered_frames'] for r in rows),'gif_bytes':sum(r['gif_bytes'] for r in rows),'body_accepted':15,'source_component_complete':manifest['known_initial_visible_components_complete_count'],'game_runtime_complete':0})
 print(json.dumps({'count':15,'frames':sum(r['rendered_frames'] for r in rows),'body':15,'component_complete':manifest['known_initial_visible_components_complete_count'],'ps':[{'id':r['id'],'missing':r['initial_visible_emitting_particle_count']} for r in rows if r['initial_visible_emitting_particle_count']],'trails':sum(r['initial_visible_trail_count']>0 for r in rows),'gif_mib':round(sum(r['gif_bytes'] for r in rows)/2**20,2),'first10_sheet':first10['contact_sheet']},ensure_ascii=False))
if __name__=='__main__':main()
