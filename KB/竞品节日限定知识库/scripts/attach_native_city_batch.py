"""Attach a scoped, leader-approved native city batch; archive immutable inputs.

Only overlay is mutated, with CAS. Source producer manifests are never edited.
This is a reusable data adapter, not a renderer or a device operation.
"""
import argparse,copy,json
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');O=C/'native_appearance_overlays.json'
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--apply',action='store_true');a=ap.parse_args();E=a.evidence_dir
 raw=a.manifest.read_bytes();m=json.loads(raw);original=O.read_bytes();over=json.loads(original);idx={r['key']:r for r in json.loads((A/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']}
 assert m['configuration_count']==len(m['records'])==10 and m['appearance_count']==7
 assert {r['id'] for r in m['records']}=={'10011','10013','15001','15002','15003','15004','15009','15010','10016','15011'}
 E.mkdir(parents=True,exist_ok=True);inputs=E/'inputs';inputs.mkdir(exist_ok=True)
 digest=sha(a.manifest);snapshot=inputs/('manifest_'+digest+'.json')
 if snapshot.exists():assert snapshot.read_bytes()==raw
 else:snapshot.write_bytes(raw)
 authority={'source':'user_message.LEADER_DISPATCH','dispatch_at':'2026-11-19 23:48','leader':'linkang-25','instruction':'接库交付暂存\\A主城_20261119\\LastWar_第二批10配置7外观\\manifest.json；10配置7外观，含10011；leader已验，按增量key验收','manifest_sha256':digest,'keys':[r['key'] for r in m['records']]}
 authority_path=inputs/('approval_'+digest+'.json');authority_path.write_text(json.dumps(authority,ensure_ascii=False,indent=2),encoding='utf-8')
 checked={str(snapshot):digest,str(authority_path):sha(authority_path)}
 def file(info,gif=False):
  p=Path(info['path']);h=sha(p);assert h==info['sha256'],p;checked[str(p)]=h
  result={'path':str(p),'sha256':h,'bytes':p.stat().st_size}
  if gif:
   with Image.open(p) as im:
    duration=0
    for i in range(im.n_frames):im.seek(i);duration+=im.info.get('duration',0)
    result.update(frames=im.n_frames,width=im.width,height=im.height,duration_ms=duration)
   assert duration==info['duration_ms']
  return result
 actions=[]
 for row in m['records']:
  key=row['key'];base=idx[key];assert row['qualified'] and row['has_dynamic']=='是' and row['configured_root'] in base['resource_keys'].values()
  cover=file(row['cover'],True);detail=file(row['details'],True);video=file(row['original_render_frames_mp4']);source=file(row['original_source'])
  assert 0<cover['duration_ms']<=6000 and cover['bytes']<=3*2**20 and row['cover']['speed']==1
  out=copy.deepcopy(over.get(key,{}));previous={**base,**out};already_native=bool(previous.get('original_world_proof',{}).get('leader_approved'))
  scope='原DLC world、原SimpleAnimation.Default／原控制器及原生PS，原45度/FOV10；中性原通道宿主，非原游戏全URP场景／后处理等价，非原客户端实拍。'
  if row['id'] in ['15001','15002']:scope+=' 原9999秒持续发射器保留；详情为原Default与有限发射器区间，不宣称9999秒粒子严格回相。'
  if row.get('visual_warning'):scope+=' '+row['visual_warning']+'（leader已接受）'
  proof={'schema':'original_world_native_display_v2','source_key':key,'configured_root':row['configured_root'],'root_id':str(row['source_world_root_path_id']),
   'source_prefab':source,'source_manifest':{'path':str(snapshot),'sha256':digest,'original_path':str(a.manifest)},'approval':{'path':str(authority_path),'sha256':sha(authority_path)},
   'leader_approved':True,'accepted_native_display_interval':True,'cycle_basis':row['cycle_basis'],'camera':row['camera'],'dynamic_evidence':row['has_dynamic_evidence'],
   'same_appearance_as':row['same_appearance_as'],'scope':scope,'strict_random_pixel_phase_return_asserted':False}
  excerpt=cover['duration_ms']<detail['duration_ms']
  out.update(source_level='原主城动画与粒子还原 GIF',native_resource_key=row['configured_root'],original_world_proof=proof,
   preview_image={'path':cover['path'],'sha256':cover['sha256'],'width':cover['width'],'height':cover['height'],'frames':cover['frames'],'label':row['cover_label'],
    'source_model':row['configured_root'],'binding_role':'original_world_native_animation','binding':row['configured_root'],'description':scope},
   dynamic_review={'has_dynamic':'是','version':base['version'],'asset_path':row['configured_root'],'dynamic_evidence':row['has_dynamic_evidence'],'scope':scope,'source_sha256':source['sha256']})
  if excerpt:out['approved_cover_excerpt']={'approved':True,'authority':'LEADER_DISPATCH2026-11-19 23:48','wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,
   'duration_seconds':cover['duration_ms']/1000,'source_kind':'original_resource_particle_excerpt','full_emitter_interval_detail_seconds':detail['duration_ms']/1000,'full_interval_label':'原Default与有限发射器区间'}
  else:out.pop('approved_cover_excerpt',None)
  additions=copy.deepcopy(out.get('additional_preview_media',[]))
  for kind,media,mime,label in [('full',detail,'image/gif','原Default与有限发射器区间 · '+str(detail['duration_ms']/1000)+'秒'),('video',video,'video/mp4','原资源渲染帧 MP4（非原客户端实拍）')]:
   entry={'id':'lw-native-display-'+kind+'-'+row['appearance_id'],**media,'mime':mime,'label':label,'scope':scope,'source_kind':row['render_source'],'source_evidence':proof,'cover_excerpt':{'usage':'detail_only','accepted_native_interval':True,'strict_random_phase_return':False}}
   existing=next((v for v in additions if v['id']==entry['id']),None)
   if existing:assert existing==entry
   else:additions.append(entry)
  out['additional_preview_media']=additions;over[key]=out
  actions.append({'key':key,'name':row['name'],'root':row['configured_root'],'cover':cover,'detail':detail,'video':video,'excerpt':excerpt,'same_appearance_as':row['same_appearance_as'],'already_native':already_native,'scope':scope})
 assert len({r['root'] for r in actions})==7 and a.manifest.read_bytes()==raw and O.read_bytes()==original
 if a.apply:
  backup=E/'overlay_before.json';assert not backup.exists();backup.write_bytes(original)
  next_path=O.with_suffix('.json.next');next_path.write_text(json.dumps(over,ensure_ascii=False,indent=2),encoding='utf-8');next_path.replace(O)
 report={'result':'PASS','applied':a.apply,'keys':[r['key'] for r in actions],'actions':actions,'immutable_source':str(snapshot),'source_SHA':checked,'new_appearances':len({r['root'] for r in actions if not r['already_native']})}
 (E/('attachment.json' if a.apply else 'attachment-plan.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'result':'PASS','applied':a.apply,'configurations':10,'appearances':7,'new_appearances':report['new_appearances'],'source_files':len(checked)},ensure_ascii=False))
if __name__=='__main__':main()
