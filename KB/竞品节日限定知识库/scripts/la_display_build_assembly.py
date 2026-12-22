"""Build a source-grounded LA display assembly register for the four selected city skins."""
import csv,hashlib,json,math
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
DATA=Path(r'D:\gamelab_cache\la_display_chain_20261117')
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_游戏展示资源链')
NAMES={'build_pifu_guiyixiaowu':('1005','205','诡奇小屋'),'build_pifu_shuishanghuati':('1002','202','黑鸦堡垒'),'build_pifu_huanxiangzhicheng':('1013','213','幻想之城'),'build_pifu_haidaochuan':('1017','217','惊魂号')}
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def safe(v):
    if isinstance(v,float) and not math.isfinite(v):return str(v)
    if isinstance(v,int) and abs(v)>9007199254740991:return str(v)
    if isinstance(v,dict):return {k:safe(x) for k,x in v.items()}
    if isinstance(v,list):return [safe(x) for x in v]
    return v
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def timeline_summary(timeline,ui):
    graph={(r['cab'],r['pathId']):r for r in timeline['graph']}
    root=timeline['graph'][0];targets={n['go_id']:n['path'] for n in ui['nodes']}
    exposed=dict(timeline['exposedReferences']['m_References']);tracks=[];end=0
    for item in timeline['graph']:
        if 'm_Clips' not in item.get('data',{}):continue
        clips=[]
        for c in item['data']['m_Clips']:
            aid=c['m_Asset']['m_PathID'];asset=graph.get((item['cab'],aid));a=asset.get('data',{}) if asset else {};control=a.get('sourceGameObject');node=None
            if control:
                ref=exposed.get(str(control.get('exposedName')),control.get('defaultValue',{}));node={'exposedName':control.get('exposedName'),'reference':ref,'path':targets.get(ref.get('m_PathID'))}
            clip={k:c.get(k) for k in ['m_DisplayName','m_Start','m_Duration','m_ClipIn','m_TimeScale','m_BlendInDuration','m_BlendOutDuration','m_PostExtrapolationMode','m_PreExtrapolationMode']}
            clip.update(end=c['m_Start']+c['m_Duration'],asset_id=aid,asset_name=asset.get('name') if asset else None,controlled_node=node)
            if 'm_Clip' in a:clip['animation_clip_ref']=a['m_Clip']
            if control:clip['control_settings']={k:a.get(k) for k in ['updateParticle','particleRandomSeed','updateDirector','updateITimeControl','searchHierarchy','active','postPlayback']}
            clips.append(clip);end=max(end,clip['end'])
        tracks.append({'name':item.get('name'),'id':item['pathId'],'muted':item['data'].get('m_Muted'),'clips':clips})
    return {'timeline_name':root.get('name'),'root':timeline['root'],'duration_mode':root['data'].get('m_DurationMode'),'fixed_duration':root['data'].get('m_FixedDuration'),'editor_fps':root['data'].get('m_EditorSettings',{}).get('m_Framerate'),'max_clip_end_seconds':end,'director_wrapMode_raw':timeline['wrapMode'],'director_updateMode_raw':timeline['updateMode'],'tracks':tracks,'null_exposed_references':[k for k,v in exposed.items() if not v.get('m_PathID')],'asset_graph_records':len(timeline['graph']),'graph_errors':[r for r in timeline['graph'] if r.get('error') or r.get('unresolved')],'graph_file':str(DATA/'timeline_graphs.json')}
def mount_evidence():
    comp=load(SRC/'main_appearance_components.json')['components'];objects={r['id']:r for r in comp};gos={r['id']:r['data'] for r in comp if r['type']=='GameObject'};trans={r['data']['m_GameObject']['m_PathID']:r for r in comp if r['type'] in ['Transform','RectTransform']};result={}
    for gid,g in gos.items():
        if g['m_Name'] not in ['m_model','m_floor','m_node_fx','model_root']:continue
        cur=trans.get(gid);chain=[]
        while cur:
            t=cur['data'];chain.append({'name':gos[t['m_GameObject']['m_PathID']]['m_Name'],'transform_id':cur['id'],'position':t['m_LocalPosition'],'rotation':t['m_LocalRotation'],'scale':t['m_LocalScale']});cur=objects.get(t['m_Father']['m_PathID'])
        result[g['m_Name']]=chain
    return result
def main():
    KB.mkdir(parents=True,exist_ok=True)
    original=load(SRC/'original_display_components.json');hierarchies=load(DATA/'selected_prefab_hierarchies.json');timelines=load(DATA/'timeline_graphs.json');cameras=load(DATA/'scene_camera_evidence.json');pack=load(SRC/'restore_pack/manifest.json');mt={r['id']:r for r in rows(SRC.parent/'tables/modelconfiglv1.csv')}
    items=[]
    for h in hierarchies:
        key=h['assetPath'];skinid,modelid,name=NAMES[key];o=next(r for r in original if r['assetPath']==key);ui=next(v for v in h['variants'] if v['context']=='UI');timeline=timeline_summary(next(t for t in timelines if t['assetPath']==key),ui)
        variants=[]
        for v in h['variants']:
            bundle=next(b for b in o['bundles'] if b['bundle']==v['source']['bundle'])
            variants.append({'context':v['context'],'source':v['source'],'native_root':v['nodes'][0],'single_selected_root_counts':v['counts'],'bundle_aggregate_counts_not_single_effect':bundle['types'],'selected_go_ids':[n['go_id'] for n in v['nodes']],'selected_transform_ids':[n['transform_id'] for n in v['nodes']],'external_children':v['external_children'],'geometry_and_animation_nodes':[n for n in v['nodes'] if any(c['type'] in ['Animator','PlayableDirector','SkinnedMeshRenderer','MeshRenderer'] for c in n['components'])],'particle_nodes':[{'path':n['path'],'go_id':n['go_id'],'layer':n['layer'],'activeSelf':n['activeSelf'],'position':n['localPosition'],'rotation':n['localRotation'],'scale':n['localScale']} for n in v['nodes'] if any(c['type']=='ParticleSystem' for c in n['components'])]})
        items.append({'skin_id':skinid,'modelconfig_id':modelid,'name':name,'assetPath':key,'source_config':mt[modelid],'variants':variants,'timeline':timeline,'in_game_presentation_accepted':False})
    dist=100;angle=35+15*min(max((dist-50)/80,0),1)
    result={'purpose':'按真实游戏UI/大地图组合呈现四款主城；模型缩略图不算展示完成','status':'SOURCE_ASSEMBLY_VERIFIED_RUNTIME_PENDING','version_boundary':{'scene_export_claim':'目录README称1.0.108，原件来自安装包+热更缓存混合导出','native_engine_version_claim':'2022.3.62f1','same_apk_runtime_binding_verified':False,'reason':'主对话真机组发现项目根apk/base.apk为1.0.104，108安装包仍核对中；目录名不能单独证明同版。'},'items':items,'ui_mounts':mount_evidence(),'ui_runtime_rules':{'source':'uiappearcommoncell.lua:242-320','attach':'Instantiate完整_ui根→SetParent(m_model)→localPosition=zero→UIModelPreview层25','animation':'PlayableDirector.time=0; Evaluate(); Play()；保留全部sceneBindings/exposedReferences和原随机seed','position_override':'SetPosition/Update把m_model、m_floor、m_node_fx世界位置设defaultPos或Vector3.zero，不能直接把序列化父链Y偏移累加当最终世界位置','background':'isCityBg切换m_floor_tex与m_floor_tex_world；不是旋转模型','separate_aura':'Aura由独立config挂m_node_fx，不能按题材任意加到皮肤'},'camera_evidence':cameras,'world_runtime_camera':{'source':'mapcameracontroller.lua:19-27,142,1119-1166；worldmapenum.lua:288,296','projection':'perspective','FOV_degrees':10,'distance_clamp':[50,2000],'angle_formula':'35+15*clamp((cameraDist-50)/(130-50),0,1)','position_formula':'(focusX,sin(angle)*cameraDist,focusZ-cos(angle)*cameraDist)','euler_formula':'(angle,0,0)','shader_global':'_worldCamAngle = angle','default_distance':dist,'computed_default_angle':angle,'computed_default_relative_position':[0,math.sin(math.radians(angle))*dist,-math.cos(math.radians(angle))*dist],'lookAtFor3D_caution':'(1,-1,45)是配置中的物体Euler字段；Helper函数已核，尚未核新GPU路径调用点，不直接强加给_world根。'},'ui_preview_camera':{'verified':False,'reason':'三个场景共5个Camera未找到专用UIModelPreview25层相机；运行时可能创建/调整，不能把城内正交相机或登录NGUI相机冒认此镜头。'},'source_pack':{'manifest':str(SRC/'restore_pack/manifest.json'),'root_bundles':len(pack['roots']),'all_dependency_bundles':len(pack['files']),'bytes':sum(f['bytes'] for f in pack['files'])},'hierarchy_file':str(DATA/'selected_prefab_hierarchies.json')}
    result['version_boundary'].update(reason='项目根apk/base.apk为1.0.104；主对话真机组已装正确108 split，实机App Version1.0.108.108、资源Version1.0.789。场景/Bundle混合导出与该热更版本仍未逐件绑定，目录名不能单独证明同版。',device_runtime_report={'app':'1.0.108.108','resources':'1.0.789','source':'主对话真机组回报；本子任务未独立复核设备'})
    result['converted_world_model_export_limits']=load(DATA/'converted_static_export_limits.json')
    target=KB/'LA_四款_游戏展示装配.json';target.write_text(json.dumps(safe(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    sources=[SRC/'original_display_components.json',SRC/'main_appearance_components.json',SRC/'restore_pack/manifest.json',DATA/'selected_prefab_hierarchies.json',DATA/'timeline_graphs.json',DATA/'scene_camera_evidence.json']+[Path(c['local_path']) for c in cameras]
    check={'result':'PASS_STATIC_ASSEMBLY','runtime_or_GIF_verified':False,'checks':{'four_skins':len(items)==4,'eight_selected_roots':sum(len(i['variants']) for i in items)==8,'all_root_children_local':all(not v['external_children'] for i in items for v in i['variants']),'all_timeline_asset_graphs_resolved':all(not i['timeline']['graph_errors'] for i in items),'each_context_particle_total_86':all(sum(v['single_selected_root_counts']['ParticleSystem'] for i in items for v in i['variants'] if v['context']==ctx)==86 for ctx in ['UI','world']),'strict_json_reload':bool(json.loads(target.read_text(encoding='utf-8')))},'source_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    assert all(check['checks'].values()),check
    (KB/'静态核验.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'assembly':str(target),'verification':str(KB/'静态核验.json'),'skins':[{'name':i['name'],'duration':i['timeline']['max_clip_end_seconds'],'particle_nodes_UI':next(v['single_selected_root_counts']['ParticleSystem'] for v in i['variants'] if v['context']=='UI'),'control_tracks':len(i['timeline']['tracks'])-1} for i in items],'camera_default_angle':angle},ensure_ascii=False))
if __name__=='__main__':main()
