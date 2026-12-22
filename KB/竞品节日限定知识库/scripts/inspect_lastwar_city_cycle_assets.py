"""Resolve first-ten original Animator/Timeline assets using only approved exact dependencies."""
import json,hashlib,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119');OUT=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar'
plan=json.loads((OUT/'前10款完整周期取源计划.json').read_text(encoding='utf-8'));wanted={r['id'] for r in plan['records']}
receipts=[]
for p in BASE.glob('root_download_*dependencies.json'):
    d=json.loads(p.read_text(encoding='utf-8'))
    if set(d['ids'])==wanted:receipts=d['receipts'];break
assert len(receipts)==230 and all(r['accepted'] for r in receipts),'Wait for the exact first-ten dependency receipt; do not fall back to unrelated bundles'
loaded={};cabmap={};source={}
for r in receipts:
    path=Path(r['path']);env=UnityPy.load(path.read_bytes());loaded[path.name]=env;source[path.name]={'path':r['path'],'sha256':r['sha256'],'bytes':r['actual_bytes']}
    for o in env.objects:cabmap[o.assets_file.name.lower()]=(path.name,o.assets_file)
def resolve(owner,ptr):
    if not ptr['m_PathID']:return None,None
    if not ptr['m_FileID']:return owner.assets_file.objects[ptr['m_PathID']],None
    cab=owner.assets_file.externals[ptr['m_FileID']-1].path.rsplit('/',1)[-1].lower();bundle,sf=cabmap[cab]
    return sf.objects[ptr['m_PathID']],bundle
def info(o,b):return {'type':o.type.name,'path_id':str(o.path_id),'source':source.get(b)}
def timeline_tracks(asset,tree):
    todo=[(asset,p,False) for p in tree.get('m_Tracks',[])];tracks=[];seen=set()
    while todo:
        owner,ptr,parent_muted=todo.pop();obj,b=resolve(owner,ptr)
        if obj is None or (obj.assets_file.name,obj.path_id) in seen:continue
        seen.add((obj.assets_file.name,obj.path_id));t=obj.read_typetree();muted=parent_muted or bool(t.get('m_Muted'));clips=[]
        for clip in t.get('m_Clips',[]):
            c={k:clip.get(k) for k in ['m_DisplayName','m_Start','m_Duration','m_TimeScale','m_ClipIn','m_Recordable']}
            c['declared_end']=clip.get('m_Start',0)+clip.get('m_Duration',0);clips.append(c)
        tracks.append(info(obj,b)|{'name':t.get('m_Name'),'muted_in_source':muted,'clips':clips})
        todo.extend((obj,p,muted) for p in t.get('m_Children',[]))
    return tracks
mapping=json.loads((BASE/'city_root_dlc_map.json').read_text(encoding='utf-8'));byid={r['id']:r for r in mapping['records']};results=[]
for row in plan['records']:
    r=byid[row['id']];bundle=r['bundles'][0]['name'];env=loaded[bundle];controllers=[];directors=[];gaps=[]
    for o in env.objects:
        if o.type.name not in ['Animator','PlayableDirector']:continue
        t=o.read_typetree()
        try:
            if o.type.name=='Animator':
                obj,b=resolve(o,t['m_Controller'])
                if obj is None:continue
                tree=obj.read_typetree();clips=[]
                for ptr in tree.get('m_AnimationClips',[]):
                    clip,cb=resolve(obj,ptr)
                    if clip is None:continue
                    ct=clip.read_typetree();settings=ct.get('m_MuscleClip',{})
                    clips.append(info(clip,cb)|{'name':ct.get('m_Name'),'sample_rate':ct.get('m_SampleRate'),
                        'start':settings.get('m_StartTime'),'stop':settings.get('m_StopTime'),'wrap_mode':ct.get('m_WrapMode')})
                controllers.append(info(obj,b)|{'name':tree.get('m_Name'),'clips':clips,'controller_graph':tree.get('m_Controller'),
                    'cycle_proven':False,'reason':'Clip inventory is not proof of active/default state or combined particle/Shader cycle.'})
            else:
                obj,b=resolve(o,t['m_PlayableAsset'])
                if obj is None:continue
                tree=obj.read_typetree();script,sb=resolve(obj,tree['m_Script']);script_tree=script.read_typetree()
                path=BASE/('timeline_'+row['id']+'_'+str(obj.path_id)+'.json');path.write_text(json.dumps(tree,ensure_ascii=False,indent=2),encoding='utf-8')
                tracks=timeline_tracks(obj,tree)
                directors.append(info(obj,b)|{'script':script_tree.get('m_ClassName'),'name':tree.get('m_Name'),'tracks':tracks,
                    'source_timeline_tree':str(path),'timeline_tree_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                    'duration_mode':tree.get('m_DurationMode'),'fixed_duration':tree.get('m_FixedDuration'),'clip_based_duration':tree.get('m_Duration'),
                    'declared_unmuted_clip_end_max':max((c['declared_end'] for track in tracks if not track['muted_in_source'] for c in track['clips']),default=0),
                    'cycle_proven':False,'reason':'原声明clip末点不代替默认运行入口、全局材质状态、子粒子尾迹/寿命及整套周期实测。'})
        except Exception as e:gaps.append({'type':o.type.name,'path_id':str(o.path_id),'reason':type(e).__name__+': '+str(e)[:250]})
    results.append({'id':row['id'],'name':row['name'],'controllers':controllers,'directors':directors,'gaps':gaps,'complete_cycle_verified':False,'gif':None})
report={'records':results,'source_dependencies':len(receipts),'new_gifs':0,'original_timing_inventory_only':True,'no_apk_install_or_download':True}
target=OUT/'前10款_原控制器与Timeline周期核查.json';target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(target),'rows':[{'id':r['id'],'controllers':len(r['controllers']),'directors':len(r['directors']),'gaps':r['gaps'],'clips':[(c['name'],c['stop']) for controller in r['controllers'] for c in controller['clips']]} for r in results]},ensure_ascii=False))
