"""Only the main gallery writer attaches frozen, visually reviewed original-run previews."""
import argparse,hashlib,json
from datetime import datetime
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser();ap.add_argument('--batch',type=Path,action='append',required=True);ap.add_argument('--output',type=Path,default=ROOT/'美术资产/DW_行军原动作_批1_20261119.json');ap.add_argument('--reviewed-all-frames',action='store_true');a=ap.parse_args();assert a.reviewed_all_frames,'Main reviewer must inspect every cycle contact sheet before attaching'
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
assert not a.output.exists(),'Preserve the previous attached batch receipt; choose a fresh output path'
overlays_path=CACHE/'native_appearance_overlays.json';raw=overlays_path.read_text(encoding='utf-8');overlays=json.loads(raw)
source_rows=[]
for batch in a.batch:
    data=json.loads(batch.read_text(encoding='utf-8'))
    for r in data['records']:source_rows.append((batch,r))
assert len({r['model'] for _,r in source_rows})==len(source_rows)
result=[]
for batch,r in source_rows:
    for name,expected in r.get('frozen_files_sha256',{}).items():assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==expected,name
    track=r.get('track_restoration') or {}
    if r['revision']=='track_r2':
        assert hashlib.sha256(Path(r['track_source']).read_bytes()).hexdigest()==r['track_source_sha256']
        texture=track['source_texture'];assert hashlib.sha256(Path(texture['path']).read_bytes()).hexdigest()==texture['sha256']
        assert r['texture_wrap_verified']['m_WrapU']==r['texture_wrap_verified']['m_WrapV']==0
        assert track['renderer_initially_active'] and track['one_source_rigid_index_per_vertex']
    assert r['decoded_timeline_matches_original_quantized_frames'] and isinstance(r['root_id'],str) and isinstance(r['source_clip_id'],str)
    assert r['run_alias']['alias']=='run' and r['revision'] in ['source_basis','track_r2','four_transform_native_rest','source_r2']
    r['source_avatar_id']=str(r.get('source_avatar_id') or '0')
    gif=Path(r['gif']);assert hashlib.sha256(gif.read_bytes()).hexdigest()==r['gif_sha256']
    with Image.open(gif) as im:
        assert im.n_frames==r['gif_frames'] and im.n_frames>1;size=im.size;durations=[]
        for i in range(im.n_frames):im.seek(i);durations.append(im.info['duration'])
    if 'frame_durations_ms' in r:assert durations==r['frame_durations_ms']
    presentation_seconds=r['duration_seconds']
    assert abs(sum(durations)/1000-presentation_seconds)<=.006
    review=r.get('source_visibility_summary') or {'initial_emitting_and_renderer_enabled_count':r['initial_active_body_particle_nodes_not_restored'],'omitted_renderers':r['source_report_omitted_renderers'],'source_visibility_scope':'Original initial active/emitting/render-enabled body particles; restored tread mesh excluded from omissions; runtime toggles unverified.'}
    active=review['initial_emitting_and_renderer_enabled_count']
    omitted=review['omitted_renderers'];extra_body=[x for x in omitted if x.get('name') not in ['CheYin01','CheYin02','Shadow','DiBiao',track.get('name')]]
    complete=active==0 and not extra_body
    aliases=[x for x in records if x.get('project')=='dark_war_survival' and x['kind']=='行军外观' and (x.get('resource_keys',{}).get('model_world') or x.get('resource_keys',{}).get('model'))==r['model']]
    assert aliases,r['model']
    links=[];files=[]
    for p in dict.fromkeys([Path(r['source_prefab_bundle']),Path(r['source_clip_bundle']['path'])]):
        receipt_path=p.with_suffix(p.suffix+'.receipt.json')
        if receipt_path.is_file():
            receipt=json.loads(receipt_path.read_text(encoding='utf-8'));assert receipt['http']==200 and receipt['exit']==0 and receipt['bytes']==p.stat().st_size
            url='https://gamelab.tap4fun.com'+receipt['endpoint']
        else:
            assert p==Path(r['source_clip_bundle']['path'])
            assert hashlib.sha256(p.read_bytes()).hexdigest()==r['source_clip_bundle']['sha256']
            bundle=r['source_clip_bundle']['bundle'];assert bundle.startswith('install_time_pack/') and '..' not in Path(bundle).parts
            url='https://gamelab.tap4fun.com/api/game-files/dark_war_survival/raw/bundles/'+bundle
        links.append({'label':'原world Prefab包' if p==Path(r['source_prefab_bundle']) else '原run与骨骼层级资源包','url':url})
        files.append({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'source_url':url})
    note=f"原world模型与原run动作片段 {r['source_duration_seconds']:.3f} 秒，原采样 {r['source_sample_rate']:g}fps；原Prefab/Avatar世界基准校准，玩家斜俯视。离线骨骼/贴图还原，非客户端实拍；未恢复原UnityShader、通用阴影和行军指示圈。"
    note+=f' 当前初始启用发射且Renderer可见的{active}个粒子分支未还原，完整表现待补。' if active else ' 当前原层级初始启用发射且Renderer可见的粒子分支为0；运行时切换未核。'
    if track:
        note+=f" 已补原履带Mesh/UV/贴图，原UV速度{track['uv_speed_original']}，组合展示{presentation_seconds:g}秒。"
        if not r['source_loop_time']:note+=' 原run为非循环片段，只播放一次后保持原末姿态；原宿主重播行为未核，不将1秒原片段说成4秒骨骼循环。'
    motion_review={'reviewed':True,'reviewed_all_frames':True,'complete_visible_subject':True,'complete_original_run_segment':True,'original_clip_loop_time':r['source_loop_time'],'complete_visible_appearance':complete,'moving':True,'movement_scope':'Original SimpleAnimation.run; host world-path translation not simulated','active_visible_particle_branches_unrestored':active,'omitted_body_renderers':extra_body,'source_scope':review.get('source_visibility_scope') or review.get('scope') or '原初始激活/发射/Renderer开关；运行时切换未核。原逐根来源见manifest/evidence。','basis_fit':r.get('source_basis_fit'),'source_manifest':str(batch),'evidence':r['evidence'],'complete_game_presentation_accepted':False}
    for x in aliases:
        key=x['key'];existing=overlays.get(key,{})
        assert not existing or existing.get('native_march_batch') in [str(ROOT/'美术资产/DW_行军原动作_批1_20261119.json'),str(a.output)],key
        skeleton=('原Avatar '+r['source_avatar_id']) if r['source_avatar_id']!='0' else '原Transform层级（无Avatar，不造资产）'
        overlays[key]={'preview_image':{'path':str(gif),'label':'原行军动作还原 · 完整周期GIF'+(' · 随附效果待补' if not complete else ''),'source_url':links[0]['url'],'width':size[0],'height':size[1],'frames':r['gif_frames'],'description':note,'binding':f"decoration.id={x['skin_id']} → model_world={r['model']} → rootPathID={r['root_id']} → SimpleAnimation.run={r['source_clip_id']} ({r['source_clip']}) → {skeleton} / 原world GLB。",'source_model':r['model'],'binding_role':'actual_model_motion'},'source_level':'原行军动作还原 GIF'+(' · 随附效果待补' if not complete else ''),'asset_status':note,'native_resource_key':r['model'],'native_animation':'run','native_resource_links':links,'march_motion_review':motion_review,'prior_resource_preview':existing.get('prior_resource_preview',x.get('preview_image')),'native_march_batch':str(a.output)}
    result.append({'model':r['model'],'keys':[x['key'] for x in aliases],'names':[x['name'] for x in aliases],'gif':str(gif),'gif_sha256':r['gif_sha256'],'frames':r['gif_frames'],'durations_ms':durations,'source_duration_seconds':r['source_duration_seconds'],'presentation_duration_seconds':presentation_seconds,'complete_visible_appearance':complete,'active_visible_particle_branches_unrestored':active,'reviewed_all_frames':True,'source_manifest':str(batch),'source_files':files,'source_clip_id':r['source_clip_id'],'source_avatar_id':r['source_avatar_id'],'root_id':r['root_id'],'evidence':r['evidence'],'contact_sheet':r['contact_sheet'],'notes':note})
assert overlays_path.read_text(encoding='utf-8')==raw,'Concurrent overlay writer'
overlays_path.write_text(json.dumps(overlays,ensure_ascii=False,indent=2),encoding='utf-8')
out=a.output;assert not out.exists(),'Preserve the previous attached batch receipt; choose a fresh output path'
data={'at':datetime.now().astimezone().isoformat(),'status':'attached_pending_web_verification','published':False,'records':result,'root_gifs':len(result),'configurations':sum(len(r['keys']) for r in result),'complete_roots':sum(r['complete_visible_appearance'] for r in result),'partial_roots':sum(not r['complete_visible_appearance'] for r in result),'frames':sum(r['frames'] for r in result),'source_batches':list(map(str,a.batch)),'limits':'Original world geometry/textures and exact source run. Partial active particle effects are explicitly pending; never claimed full original Unity shader/client presentation.'};out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ['records','source_batches']},ensure_ascii=False))
