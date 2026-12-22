"""CAS attachment of leader2200 revised LW6 and leader2215 LZ11 covers."""
import argparse,copy,json
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';S=A/'交付暂存'
C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json'
D=Path(r'C:\ADHD_agent\CodexDispatch\drafts');E=A/'网页验收_LW6与LZ轻量11_20261119'
def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 raw=O.read_bytes();over=load(O);idx={r['key']:r for r in load(A/'八款游戏皮肤索引.json')['records']}
 lw_path=S/'A主城_20261119/manifest_LW原DLC首批10条_修订.json'
 z_path=S/'LastZ_20261119/封面轻量_2210/manifest.json'
 lw=load(lw_path);zs=load(z_path)['records'];assert len(lw['records'])==10 and len(lw['appearances'])==6 and len(zs)==11
 lw_auth=D/'20261119_2200_夜班_LW改用修订.md';z_auth=D/'20261119_2215_夜班_接库LZ轻量封面.md'
 assert 'leader 已验' in lw_auth.read_text(encoding='utf-8') and 'leader 已验' in z_auth.read_text(encoding='utf-8')
 inputs={str(p):sha(p) for p in [lw_path,z_path,lw_auth,z_auth]};actions=[]
 def checked(path,expected):
  path=Path(path);digest=sha(path);assert digest==expected,path;inputs[str(path)]=digest
  return {'path':str(path),'sha256':digest,'bytes':path.stat().st_size}
 def gif(path,expected,limit=False):
  result=checked(path,expected)
  with Image.open(path) as im:
   frames=im.n_frames;duration=0
   for i in range(frames):im.seek(i);duration+=im.info.get('duration',0)
   result.update(frames=frames,width=im.width,height=im.height,duration_ms=duration)
  if limit:assert result['bytes']<=3*2**20 and 0<duration<=6000,result
  return result
 def add(out,entry):
  old=next((x for x in out.get('additional_preview_media',[]) if x['id']==entry['id']),None)
  if old:assert old==entry
  else:out.setdefault('additional_preview_media',[]).append(entry)
 for row in lw['records']:
  key=row['key'];base=idx[key];assert row['configured_root'] in base['resource_keys'].values() and row['qualified'] and row['has_dynamic']=='是'
  cover=gif(row['cover']['path'],row['cover']['sha256'],True);detail=gif(row['details']['path'],row['details']['sha256'])
  source=checked(row['original_source']['path'],row['original_source']['sha256']);video=checked(row['original_render_frames_mp4']['path'],row['original_render_frames_mp4']['sha256'])
  assert detail['duration_ms']==row['details']['duration_ms']
  out=copy.deepcopy(over.get(key,{}));out.setdefault('lw6_prior_cover',copy.deepcopy(out.get('preview_image') or base.get('preview_image')))
  scope='原DLC精确world根、原Shader与原生PS，原45度/FOV10；中性预览宿主，未复现原URP全场景/后处理；非游戏客户端录屏。'
  proof={'schema':'original_world_particle_preview_v1','source_key':key,'configured_root':row['configured_root'],'source_prefab':source,
   'root_id':str(row['source_world_root_path_id']),'source_manifest':{'path':str(lw_path),'sha256':inputs[str(lw_path)]},
   'approval':{'path':str(lw_auth),'sha256':inputs[str(lw_auth)]},'leader_approved':True,'full_native_emitter_interval':True,
   'cycle_basis':row['cycle_basis'],'camera':row['camera'],'dynamic_evidence':row['has_dynamic_evidence'],'scope':scope,'same_appearance_as':row['same_appearance_as']}
  out.update(source_level='原主城粒子还原 GIF',native_resource_key=row['configured_root'],original_world_proof=proof,
   preview_image={'path':cover['path'],'sha256':cover['sha256'],'width':cover['width'],'height':cover['height'],'frames':cover['frames'],
    'label':row['cover_label'],'source_model':row['configured_root'],'binding_role':'original_world_native_particles','binding':row['configured_root'],
    'description':scope+(' 封面为6秒原速节选；完整10秒原发射器区间见详情。' if row['id']=='10010' else '')},
   dynamic_review={'has_dynamic':'是','version':base['version'],'asset_path':row['configured_root'],'dynamic_evidence':row['has_dynamic_evidence'],'scope':scope,'source_sha256':source['sha256']})
  for field in ['approved_cover_excerpt','cover_review','reference_only']:out.pop(field,None)
  common={'source_kind':'原DLC原生粒子/原Shader渲染，非游戏客户端实拍','scope':scope,'source_evidence':proof}
  add(out,dict(common,id='lw-native-emitter-full-'+row['appearance_id'],path=detail['path'],sha256=detail['sha256'],mime='image/gif',label='原发射器完整区间 · 原速'+str(detail['duration_ms']/1000)+'秒',cover_excerpt={'usage':'detail_only','duration_seconds':detail['duration_ms']/1000}))
  add(out,dict(common,id='lw-native-render-video-'+row['appearance_id'],path=video['path'],sha256=video['sha256'],mime='video/mp4',label='原资源渲染帧 MP4（非原客户端实拍）'))
  over[key]=out;actions.append({'key':key,'game':'Last War','cover':cover,'detail':detail,'render_video':video,'same_appearance_as':row['same_appearance_as'],'full_interval_approved':True,'cover_excerpt':row['id']=='10010'})
 for row in zs:
  key=row['key'];out=copy.deepcopy(over[key]);base=idx[key];assert base['default_acquisition'] and row['type_gain']=='1'
  assert sha(out['preview_image']['path'])==row['detail_original_gif_sha256']
  cover=gif(row['cover_gif'],row['cover_gif_sha256'],True);original=checked(row['detail_original_gif'],row['detail_original_gif_sha256'])
  assert row['complete_body_cycle'] and row['self_review_pass']
  previous=copy.deepcopy(out['preview_image']);picture=copy.deepcopy(previous);picture.update(path=cover['path'],sha256=cover['sha256'],width=cover['width'],height=cover['height'],frames=cover['frames'],label='原行军动作还原 GIF · 完整主体周期轻量封面')
  picture['description']=(picture.get('description','')+'；轻量版保留完整原主体周期，原30fps长版见详情；'+row['effect_gap_label'])
  out['preview_image']=picture;out['lz2210_original_cover']=previous
  add(out,{'id':'lz-original-body-full-'+row['id'],'path':original['path'],'sha256':original['sha256'],'mime':'image/gif','label':'原30fps本体长版 · 原效果缺口保留','scope':row['source_qualification']+'；'+row['effect_gap_label'],
   'source_kind':'原网格/贴图/run离线还原；非原客户端实拍','source_evidence':{'manifest':{'path':str(z_path),'sha256':inputs[str(z_path)]},'approval':{'path':str(z_auth),'sha256':inputs[str(z_auth)]},'complete_game_presentation_accepted':False},'cover_excerpt':{'usage':'detail_only'}})
  over[key]=out;actions.append({'key':key,'game':'Last Z','cover':cover,'original':original,'trail_details_preserved':True,'nondefault_B_added':0})
 assert idx['last_war-skin-17001']['is_default'] is True
 plan={'result':'PASS','applied':args.apply,'actions':actions,'keys':[r['key'] for r in actions],'source_SHA':inputs,'before_overlay_sha256':sha(O),'LW_configurations':10,'LW_appearances':6,'LZ_cover_replacements':11,'snow17001_default_preserved':True}
 if args.apply:
  assert O.read_bytes()==raw,'Another writer changed overlay'
  backup=E/'overlay_before.json';assert not backup.exists();backup.write_bytes(raw)
  tmp=O.with_suffix('.json.next');tmp.write_text(json.dumps(over,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(O)
 (E/('attachment.json' if args.apply else 'attachment-plan.json')).write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'result':'PASS','applied':args.apply,'LW_configurations':10,'LW_appearances':6,'LZ_cover_replacements':11,'source_files':len(inputs)},ensure_ascii=False))
if __name__=='__main__':main()
