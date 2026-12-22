"""Attach a reviewed original-client recording while preserving resource GIF provenance."""
import argparse,json,hashlib,subprocess,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
ap=argparse.ArgumentParser(__doc__)
ap.add_argument('--skin',choices=['1001','1002','1003','1005','1013','1014','1015','1016','1017','1018','1019','1020','1021','2004','2005','2006','2007','2008','2009']+[str(i) for i in range(3010,3021)]+['4002','4003','4004']+[str(i) for i in range(5005,5011)]+[str(i) for i in range(5024,5030)],required=True)
ap.add_argument('--motion',choices=['observed','not_observed'],help='Explicit review result for a UI appearance; continuous recording alone does not prove animation.')
for name in ['video','raw','screen']:ap.add_argument('--'+name,type=Path,required=True)
ap.add_argument('--job',required=True);ap.add_argument('--recording-id',required=True)
ap.add_argument('--reviewed',action='store_true',help='Only set after a separate tool call has displayed the recording samples and they were actually reviewed.')
a=ap.parse_args()
assert a.reviewed,'Display and review sampled frames in a separate tool call before integration'
assert all(p.is_file() for p in [a.video,a.raw,a.screen])
contact=a.video.with_name(a.video.name.replace('_original_20261119_web.mp4','_review_contact.png'))
assert contact.is_file(),'Recording contact sheet is required before integration'
def probe(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height','-of','json',str(p)],text=True,encoding='utf-8'))
raw=probe(a.raw);web=probe(a.video);duration=float(web['format']['duration'])
assert duration>=10 and abs(duration-float(raw['format']['duration']))<0.2
stream=web['streams'][0];assert stream['codec_name']=='h264' and stream['width']>=390
evidence={'skin_id':a.skin,'video_path':str(a.video),'raw_recording':str(a.raw),'screenshot':str(a.screen),'screenshot_job':a.job,'recording_id':a.recording_id,'serial':'5a6cd7d3','package':'com.phs.global','app_version':'1.0.108/code108','firstInstallTime':'2026-11-18 09:06:04','lastUpdateTime':'2026-11-18 09:06:04','capture_kind':'continuous_android_display','capture_context':'原访客 → 资料 → 改名页 → 头像框 → 领地外观；未拥有预览','duration_seconds':duration,'width':stream['width'],'height':stream['height'],'raw_sha256':hashlib.sha256(a.raw.read_bytes()).hexdigest(),'video_sha256':hashlib.sha256(a.video.read_bytes()).hexdigest(),'reviewed':True,'scope':'Original-client world preview with terrain and UI. Not activation, ownership, full collection, or proof that a complete animation cycle starts at phase zero.'}
path=CACHE/'native_appearance_overlays.json';overlays=json.loads(path.read_text(encoding='utf-8'))
evidence.update(accepted=True,review_contact=str(contact),review_coverage='Reviewed 10 sampled display frames at 0,2,...18s in a separate tool call; no overlay; visible animation phases.')
key='last_asylum-skin-'+a.skin
if overlays.get(key,{}).get('source_level')!='原资源动态还原 GIF':
    from PIL import Image
    record=next(r for r in json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records'] if r['key']==key)
    old=record.get('preview_image') or {}
    aura=record['kind']=='主城特效'
    city=record['kind']=='主城外观'
    plate=record['kind']=='铭牌'
    bubble=record['kind']=='聊天气泡'
    avatar=record['kind']=='头像框'
    assert aura or city or plate or bubble or avatar,record['kind']
    evidence['capture_context']='原访客 → 资料 → 改名页 → 头像框 → '+('特效；未拥有预览，原默认教堂宿主' if aura else '领地外观；未拥有预览')
    width,height=Image.open(a.screen).size
    overlay=overlays.setdefault(key,{})
    if old and not overlay.get('prior_resource_preview'):overlay['prior_resource_preview']=old
    overlay.update(preview_image={'path':str(a.screen),'label':'原客户端实拍 · '+('特效' if aura else '主城')+'预览截图','width':width,'height':height,'binding':'MapSkinInfo '+a.skin+'；原客户端可见名称：'+record['name'],'description':'原客户端正常未拥有预览，'+('默认教堂宿主、' if aura else '')+'地形和UI；连续MP4见“原客户端实拍”。截图不代替动画，独立资源还原另行验收。',**({'download_url':old['download_url']} if old.get('download_url') else {})},source_level='原客户端实拍 MP4',asset_status='已取得原客户端连续预览；不据此宣称独立原资源播放器还原通过。')
    if city:
        source=Path(record['source']);assert source.is_file()
        with source.open(encoding='utf-8-sig',newline='') as f:skin=next(r for r in csv.DictReader(f) if r['id']==a.skin)
        model_source=CACHE/'last_asylum/tables/modelconfiglv1.csv';assert model_source.is_file()
        with model_source.open(encoding='utf-8-sig',newline='') as f:model=next(r for r in csv.DictReader(f) if r['id']==skin['model'])
        containers_source=CACHE/'last_asylum/city_presentation/original_index/containers.json';assert containers_source.is_file()
        containers=json.loads(containers_source.read_text(encoding='utf-8'))
        matches=[p for p in containers if p.endswith('/'+model['assetPath']+'_world.prefab')];assert len(matches)==1,matches
        overlay['native_resource_key']=Path(matches[0]).stem
        if str(model['isAnimated']).lower()=='false':
            evidence['review_coverage']='Reviewed 10 display samples at 0,2,...18s; no overlay. ModelConfigLv1.isAnimated=false and no body animation observed; no motion added.'
            overlay['preview_image']['description']+=' 配置isAnimated=false；本观察段未见主体动画，不补造动效。'
        evidence['source_chain']={'mapskininfo':str(source),'skin_id':a.skin,'modelconfiglv1':str(model_source),'model_id':skin['model'],'assetPath':model['assetPath'],'isAnimated':model['isAnimated'],'containers':str(containers_source),'world_path':matches[0],'live_bundle_byte_binding_verified':False}
    if plate:
        assert a.motion is not None,'UI appearance requires an explicit sampled-motion review result'
        source=Path(record['source']);assert source.is_file()
        with source.open(encoding='utf-8-sig',newline='') as f:skin=next(r for r in csv.DictReader(f) if r['id']==a.skin)
        assert skin['name']==record['name']
        evidence.update(appearance_kind='铭牌',capture_context='原访客 → 资料 → 改名页 → 头像框 → 铭牌；未拥有预览，原默认教堂宿主',motion_observed=a.motion=='observed',scope='Original-client nameplate preview on the default church with terrain and UI. Not activation, ownership, independent asset reconstruction, or a complete-cycle claim.',review_coverage='Reviewed 10 display samples at 0,2,...18s; no overlay. '+('Nameplate animation observed.' if a.motion=='observed' else 'No nameplate animation observed in this recording; no motion added.'))
        overlay['preview_image'].update(label='原客户端实拍 · 铭牌预览截图',description='原客户端正常未拥有铭牌预览，原默认教堂宿主及UI；连续MP4见原客户端实拍。'+('本段观察到铭牌动画。' if a.motion=='observed' else '本段未观察到铭牌动画，不补造动效。'))
        overlay['native_resource_key']=skin['mapModel']
        evidence['source_chain']={'mapskininfo':str(source),'skin_id':a.skin,'ui_fields':{k:skin[k] for k in ['name','UIPic','model','mapModel','pic']},'map_ui_resource_key':skin['mapModel'],'live_bundle_byte_binding_verified':False}
    if bubble or avatar:
        assert a.motion is not None,'UI appearance requires an explicit sampled-motion review result'
        source=Path(record['source']);assert source.is_file()
        with source.open(encoding='utf-8-sig',newline='') as f:skin=next(r for r in csv.DictReader(f) if r['id']==a.skin)
        assert skin['name']==record['name'] and skin['model'] and skin['UIPic']
        label=record['kind'];context='原UI示例文字，未发送聊天' if bubble else '原默认访客头像宿主，未装备或激活'
        evidence.update(appearance_kind=label,capture_context='原访客 → 资料 → 改名页 → 头像框 → '+label+'；未拥有预览，'+context,motion_observed=a.motion=='observed',scope='Original-client '+label+' preview. '+('Built-in sample text; no chat message sent. ' if bubble else 'Default guest portrait; not equipped. ')+'Not activation, ownership, or independent resource reconstruction.',review_coverage='Reviewed 10 display samples at 0,2,...18s; no overlay. '+('Appearance animation observed.' if a.motion=='observed' else 'No appearance animation observed in this recording; no motion added.'))
        overlay['preview_image'].update(label='原客户端实拍 · '+label+'预览截图',description='原客户端正常未拥有'+label+'预览，'+context+'；连续MP4见原客户端实拍。'+('本段观察到动画。' if a.motion=='observed' else '本段未观察到动画，不补造动效。'))
        overlay['native_resource_key']=skin['model']
        evidence['source_chain']={'mapskininfo':str(source),'skin_id':a.skin,'ui_fields':{k:skin[k] for k in ['name','UIPic','model','mapModel','pic']},'ui_resource_key':skin['model'],'live_bundle_byte_binding_verified':False}
# fps=1/2 samples are approximate; a 5x2 tile may contain an unused final cell.
# Describe what was actually reviewed instead of inferring ten exact timestamps.
evidence['review_coverage']='Reviewed all populated contact-sheet samples at approximately 2s intervals in a separate tool call; no overlay in the accepted preview. Sample count and exact timestamps are not inferred from the tile layout.'
if overlays[key].get('original_client_still'):
    overlays[key]['archived_original_client_still']=overlays[key]['original_client_still']
    overlays[key]['original_client_still']=None
    evidence['previous_still_archived']=True
overlays[key]['original_client_presentation']=evidence
path.write_text(json.dumps(overlays,ensure_ascii=False,indent=2),encoding='utf-8')
out=ROOT/'美术资产/LA_真机展示/原客户端续取证'/('原客户端实拍_'+a.skin+'.json')
out.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'skin':a.skin,'duration':duration,'evidence':str(out)},ensure_ascii=False))
