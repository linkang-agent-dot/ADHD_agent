"""Exact-root original director and empty-Default facts; no runtime/resource modifications."""
import argparse,hashlib,json,sys,warnings
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+',required=True);args=ap.parse_args()
root=Path(__file__).resolve().parent.parent;base=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119\night');stage=root/'美术资产/交付暂存/A主城_20261119'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
scope=read(stage/'LW_前半_范围与进度.json');assert set(args.ids)<={r['id'] for r in scope['records']}-set(scope.get('delegation',{}).get('ids',[]))
for sid in args.ids:
    audit=read(root/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'/(sid+'.json'));source=Path(audit['source']['path']);assert hashlib.sha256(source.read_bytes()).hexdigest()==audit['source']['sha256']
    env=UnityPy.load(source.read_bytes());original=next(o for o in env.objects if str(o.path_id)==audit['root_path_id']);objects=original.assets_file.objects
    transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'}
    todo=[(next(pid for pid,t in transforms.items() if t['m_GameObject']['m_PathID']==original.path_id),[],True)];paths={};active={}
    while todo:
        tid,path,parent_active=todo.pop();t=transforms[tid];gid=t['m_GameObject']['m_PathID'];gt=objects[gid].read_typetree();paths[gid]=path;active[gid]=parent_active and gt['m_IsActive']
        todo.extend((c['m_PathID'],path+[i],active[gid]) for i,c in enumerate(t['m_Children']))
    directors=[];empty=[]
    for obj in objects.values():
        if obj.type.name not in ['PlayableDirector','MonoBehaviour']:continue
        t=obj.read_typetree();gid=t['m_GameObject']['m_PathID']
        if gid not in paths:continue
        if obj.type.name=='PlayableDirector':
            directors.append({'path':paths[gid],'source_component_path_id':str(obj.path_id),'gameobject':objects[gid].read_typetree()['m_Name'],'source_active_in_hierarchy':bool(active[gid]),'fields':t})
        else:
            script=t['m_Script']
            if script['m_FileID'] or objects[script['m_PathID']].read_typetree()['m_ClassName']!='SimpleAnimation':continue
            states=t.get('m_States',[])
            if not t['m_Clip']['m_PathID'] and states and all(not s['clip']['m_PathID'] for s in states):
                empty.append({'path':paths[gid],'source_component_path_id':str(obj.path_id),'source_active_in_hierarchy':bool(active[gid]),'source_enabled':t['m_Enabled'],'source_play_automatically':t['m_PlayAutomatically'],'source_m_Clip':t['m_Clip'],'source_states':states,'all_source_clips_empty':True})
    refs={(d['fields']['m_PlayableAsset']['m_FileID'],d['fields']['m_PlayableAsset']['m_PathID']) for d in directors}
    for director in directors:
        ref=director['fields']['m_PlayableAsset']
        if ref['m_FileID'] or not ref['m_PathID']:continue
        asset=objects[ref['m_PathID']].read_typetree();tracks=[];todo=list(asset.get('m_Tracks',[]));seen=set()
        while todo:
            ptr=todo.pop()
            if ptr['m_FileID'] or not ptr['m_PathID'] or ptr['m_PathID'] in seen:continue
            seen.add(ptr['m_PathID']);track=objects[ptr['m_PathID']].read_typetree();todo.extend(track.get('m_Children',[]));clips=[]
            for clip in track.get('m_Clips',[]):
                cr=clip.get('m_Asset',{})
                if cr.get('m_FileID',1) or not cr.get('m_PathID'):continue
                ct=objects[cr['m_PathID']].read_typetree();sp=ct['m_Script'];st=objects[sp['m_PathID']].read_typetree() if not sp['m_FileID'] else {}
                if st.get('m_ClassName')=='ControlPlayableAsset':clips.append({'source_clip':clip,'original_control_asset':ct})
            if clips:tracks.append({'name':track['m_Name'],'source_track_id':str(ptr['m_PathID']),'control_clips':clips})
        director['playable_asset_name']=asset.get('m_Name');director['original_control_tracks']=tracks
    value={'id':sid,'source':audit['source'],'root_path_id':audit['root_path_id'],'directors':directors,'all_directors_same_local_asset':len(refs)==1 and next(iter(refs))[0]==0 if refs else False,'source_empty_default_specs':empty,'scope':'Original serialized facts only. Empty original clips are not replaced or forced; multiple authored directors still require native binding/count/clock verification.'}
    target=base/(sid+'_playback_topology.json');target.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'id':sid,'proof':str(target),'directors':[{'path':d['path'],'enabled':d['fields']['m_Enabled'],'active':d['source_active_in_hierarchy'],'initial_state':d['fields']['m_InitialState'],'wrap':d['fields']['m_WrapMode'],'asset':d['fields']['m_PlayableAsset'],'name':d.get('playable_asset_name'),'control_tracks':len(d.get('original_control_tracks',[]))} for d in directors],'same_local_asset':value['all_directors_same_local_asset'],'empty_default_specs':empty},ensure_ascii=False))
