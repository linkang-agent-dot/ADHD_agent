"""Attach explicit8 or a partition of the resolved immutable48-item scope."""
import argparse,copy,json,math
from pathlib import Path
from PIL import Image
from gallery_external_media import sha
R=Path(__file__).resolve().parent.parent;A=R/'美术资产';C=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117');S=A/'交付暂存/A主城_20261119/LW_后半_01a1f316';E=A/'网页验收_LW后半明确8_20261120';O=C/'native_appearance_overlays.json'

def web_safe_integers(value):
 # Web-only projection; original evidence files and their hashes stay unchanged.
 if isinstance(value,float) and not math.isfinite(value):return 'NaN' if math.isnan(value) else 'Infinity' if value>0 else '-Infinity'
 if isinstance(value,int) and abs(value)>2**53-1:return str(value)
 if isinstance(value,dict):return {k:web_safe_integers(v) for k,v in value.items()}
 if isinstance(value,list):return [web_safe_integers(v) for v in value]
 return value
def main():
 global E,O
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');ap.add_argument('--scope-file',type=Path);ap.add_argument('--keys-file',type=Path);ap.add_argument('--evidence-dir',type=Path,default=E);ap.add_argument('--overlay-file',type=Path,default=O);args=ap.parse_args();E=args.evidence_dir;O=args.overlay_file
 resolved=json.loads(args.scope_file.read_text(encoding='utf-8')) if args.scope_file else None
 source_path=Path(resolved['source_manifest_snapshot']) if resolved else S/'manifest.json'
 raw=source_path.read_bytes();master=json.loads(raw);featured_raw=(S/'封面中段精选_7款_0028/manifest.json').read_bytes();featured=json.loads(featured_raw)
 if resolved:
  assert resolved['result'] in ['RESOLVED_FROM_CHECKPOINT','EXPLICIT_APPROVED_IDS'] and sha(source_path)==resolved['source_manifest_snapshot_SHA']
  part=json.loads(args.keys_file.read_text(encoding='utf-8'));assert part['scope_SHA']==sha(args.scope_file) and set(part['keys']).issubset(resolved['approved_keys'])
  selected=[r for r in master['records'] if r['key'] in part['keys']];assert len(selected)==len(part['keys'])==part.get('expected_count',20)
 else:
  ids={r['id'] for r in featured['records']};assert ids=={'16148','16168','16173','16178','16188','16189','16194'};ids.add('16184')
  selected=[r for r in master['records'] if r['id'] in ids];assert len(selected)==8
 inputs=E/'inputs';inputs.mkdir(exist_ok=True);snap=inputs/('manifest_'+sha(source_path)+'.json');snap.write_bytes(raw)
 featured_snap=inputs/('featured7_'+sha(S/'封面中段精选_7款_0028/manifest.json')+'.json');featured_snap.write_bytes(featured_raw)
 authority=Path(resolved['authority']['leader_dispatch']) if resolved else Path(r'C:\ADHD_agent\CodexDispatch\drafts\20261120_0055_夜班_接库LW后半48.md');assert authority.is_file()
 authority_snapshot=inputs/('approval_'+sha(authority)+'.md');authority_snapshot.write_bytes(authority.read_bytes())
 original=O.read_bytes();overlay=json.loads(original);index={r['key']:r for r in json.loads((A/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']}
 checks={str(snap):sha(snap),str(featured_snap):sha(featured_snap),str(authority_snapshot):sha(authority_snapshot)}
 def checked(info,isgif=False):
  p=Path(info['path']);digest=sha(p);assert digest==info['sha256'],p;checks[str(p)]=digest;v={'path':str(p),'sha256':digest,'bytes':p.stat().st_size}
  if isgif:
   with Image.open(p) as im:
    ms=0
    for i in range(im.n_frames):im.seek(i);ms+=im.info.get('duration',0)
    v.update(frames=im.n_frames,width=im.width,height=im.height,duration_ms=ms)
   assert ms==info['duration_ms']
  return v
 cfg=json.loads((E/'batch.json').read_text(encoding='utf-8')) if (E/'batch.json').exists() else {}
 actions=[]
 for r in selected:
  key=r['key'];base=index[key];assert r['qualified'] and r['has_dynamic']=='是' and r['source_snapshot_verified'] and r['configured_root'] in base['resource_keys'].values()
  cover=checked(r['cover'],True);detail=checked(r['details'],True);video=checked(r['original_render_frames_mp4']);source=checked(r['original_source'])
  assert cover['bytes']<=3*2**20 and 0<cover['duration_ms']<=6000
  if r['id'] in {v['id'] for v in featured['records']}:
   f=next(v for v in featured['records'] if v['id']==r['id']);assert f['cover']['sha256']==cover['sha256'] and r['cover_excerpt_start_seconds']>0
  warning_ids=resolved.get('quality_warning_ids',['16184','16189']) if resolved else ['16184','16189']
  warning='主体偏小·待重取景' if r['id'] in warning_ids else ''
  scope=r['scope']+'；原Timeline/native Animator/PS完整展示区间，非原客户端实拍，不宣称独立粒子LCM严格回相。'+(' '+warning if warning else '')
  if cfg.get('require_disabled_simple_proof'):scope+=' 原Simple保持源禁用状态，Default保持零时钟/停止态；GIF展示原Timeline/粒子动态。'
  evidence=[{'component':name,'path':r['configured_root'],'count':r['source_counts'].get(field,0),'source':r['original_source']} for field,name in [('directors','PlayableDirector / Timeline'),('animators','Animator'),('particles','ParticleSystem')] if r['source_counts'].get(field,0)>0]
  assert evidence
  proof={'schema':'original_world_timeline_preview_v1','source_key':key,'configured_root':r['configured_root'],'root_id':str(r['source_root_path_id']),'source_prefab':source,
   'source_manifest':{'path':str(snap),'sha256':sha(snap),'original_path':str(S/'manifest.json')},'approval':{'path':str(authority_snapshot),'sha256':sha(authority_snapshot),'scope':(resolved.get('selection_note','Resolved48 checkpoint, explicitly enumerated partition; no later rows') if resolved else 'Only explicit featured7 plus16184; remainder48 IDs await confirmation'),'scope_file':str(args.scope_file) if resolved else None},
   'leader_approved':True,'accepted_native_display_interval':True,'timeline_source_duration_seconds':r['timeline_source_duration_seconds'],'cycle_basis':r['cycle_basis'],'source_counts':r['source_counts'],'camera':r['camera'],'scope':scope,'strict_random_pixel_phase_return_asserted':False}
  proof['source_manifest']['original_path']=cfg.get('source_manifest',str(source_path))
  for field in ['host_provenance','original_simple_clock_validation','runtime_added_required_animators','original_source_animators','retake_render_scope']:
   if field in r:proof[field]=web_safe_integers(copy.deepcopy(r[field]))
  if cfg.get('require_disabled_simple_proof'):
   from lw_disabled_simple_proof import collect
   proof['original_simple_disabled_proof']=web_safe_integers(collect(r,E,checked))
   proof['approval_overrides_source_pending_status']=True
  if r.get('original_native_empty_signal_receiver'):
   contract=copy.deepcopy(r['original_native_empty_signal_receiver']);assert contract['original_component_preserved'] and contract['bound_count']==contract['expected_count']
   proof['original_native_empty_signal_receiver']=contract
   proof['source_display_warnings']=copy.deepcopy(r.get('display_warnings',[]))
   proof['approval_overrides_source_pending_status']=True
   proof['native_component_audits']={}
   for field in ['native_component_evidence','native_guard_build_evidence']:
    path=Path(r[field]);raw_audit=path.read_bytes();digest=sha(path);snap_audit=inputs/(field+'_'+digest+'.json')
    if snap_audit.exists():assert snap_audit.read_bytes()==raw_audit
    else:snap_audit.write_bytes(raw_audit)
    checks[str(path)]=digest;checks[str(snap_audit)]=digest
    proof['native_component_audits'][field]={'source_path':str(path),'snapshot':str(snap_audit),'sha256':digest,'audit':web_safe_integers(json.loads(raw_audit)),'audit_integer_encoding':'Integers beyond JavaScript safe range are exact decimal strings; original JSON bytes and SHA retained in the source snapshot.'}
   notes=[w.replace('·待leader确认','') for w in r.get('display_warnings',[])]
   if notes:scope+=' 来源原注：'+'；'.join(notes)+'；原清单待审状态已由本次精确ID派单批准覆盖。';proof['scope']=scope
  out=copy.deepcopy(overlay.get(key,{}));out.setdefault('half_previous_cover',copy.deepcopy(out.get('preview_image') or base.get('preview_image')))
  out.update(source_level='原主城Timeline还原 GIF',native_resource_key=r['configured_root'],original_world_proof=proof,
   preview_image={'path':cover['path'],'sha256':cover['sha256'],'width':cover['width'],'height':cover['height'],'frames':cover['frames'],'label':r['cover_label']+(' · '+warning if warning else ''),'description':scope,'quality_warning':warning,'source_model':r['configured_root'],'binding_role':'original_world_native_timeline','binding':r['configured_root']},
   dynamic_review={'has_dynamic':'是','version':base['version'],'asset_path':r['configured_root'],'dynamic_evidence':evidence,'scope':scope,'source_sha256':source['sha256']})
  if cover['duration_ms']<detail['duration_ms']:out['approved_cover_excerpt']={'approved':True,'authority':resolved.get('authority_label','LEADER_DISPATCH2026-11-20 00:52, resolved48 partition') if resolved else 'LEADER_DISPATCH2026-11-20 00:52, explicit subset8','wholecycle':False,'complete_original_cycle_approved':False,'speed_multiplier':1.0,'duration_seconds':cover['duration_ms']/1000,'source_kind':'original_resource_excerpt','full_emitter_interval_detail_seconds':detail['duration_ms']/1000,'full_interval_label':'原Timeline完整区间','start_seconds':r['cover_excerpt_start_seconds']}
  else:out.pop('approved_cover_excerpt',None)
  items=copy.deepcopy(out.get('additional_preview_media',[]))
  for typ,m,mime,label in [('full',detail,'image/gif','原Timeline完整区间 · '+str(detail['duration_ms']/1000)+'秒'),('video',video,'video/mp4','原资源渲染帧 MP4（非原客户端实拍）')]:
   entry={'id':'lw-half-'+typ+'-'+r['id'],**m,'mime':mime,'label':label,'scope':scope,'source_kind':r['render_source'],'source_evidence':proof,'cover_excerpt':{'usage':'detail_only','strict_particle_LCM_return':False}}
   prior=next((v for v in items if v['id']==entry['id']),None)
   if prior:assert prior==entry
   else:items.append(entry)
  out['additional_preview_media']=items;overlay[key]=out
  actions.append({'key':key,'name':base['name'],'root':r['configured_root'],'cover':cover,'detail':detail,'video':video,'cover_start_seconds':r['cover_excerpt_start_seconds'],'quality_warning':warning})
 assert O.read_bytes()==original and source_path.read_bytes()==raw
 if args.apply:
  backup=E/'overlay_before.json';assert not backup.exists();backup.write_bytes(original);tmp=O.with_suffix('.json.next');tmp.write_text(json.dumps(overlay,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(O)
 existing={key for key,row in index.items() if row.get('source_level')=='原主城Timeline还原 GIF' and (row.get('original_world_proof') or {}).get('leader_approved')}
 remaining=len(set(resolved['approved_keys'])-existing-{r['key'] for r in actions}) if resolved else 40
 result={'result':'PASS','applied':args.apply,'approved_dispatch_count':len(resolved['approved_keys']) if resolved else 48,'observed_manifest_count':len(master['records']),'attached_subset':len(selected),'approved_remaining_after_batch':remaining,'scope_resolved':bool(resolved),'scope_file':str(args.scope_file) if resolved else None,'keys':[r['key'] for r in actions],'actions':actions,'source_SHA':checks,'immutable_manifest':str(snap)}
 (E/('attachment.json' if args.apply else 'attachment-plan.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ['actions','keys','source_SHA']},ensure_ascii=False))
if __name__=='__main__':main()
