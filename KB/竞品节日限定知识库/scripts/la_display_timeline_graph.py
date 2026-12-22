"""Resolve actual native Timeline/animation PPtrs from the retrieved dependency closure."""
import json,re,sys
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
OUT=Path(r'D:\gamelab_cache\la_display_chain_20261117')
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
def cab_of(s):return str(s).rsplit('/',1)[-1].lower()
def main():
    manifest=json.loads((SRC/'restore_pack/manifest.json').read_text(encoding='utf-8'))
    worlds=json.loads((SRC/'original_display_components.json').read_text(encoding='utf-8'))
    objects={};asset_externals={};cab_bundles={};environments=[]
    for file in manifest['files']:
        raw=Path(file['path']).read_bytes();raw=raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw
        env=UnityPy.load(raw);environments.append(env)
        for o in env.objects:
            cab=cab_of(o.assets_file.name);objects[(cab,o.path_id)]=o;asset_externals[cab]=[cab_of(x.path) for x in o.assets_file.externals];cab_bundles[cab]=file['bundle']
    def key_ptr(cab,ptr):
        fid=ptr.get('m_FileID',0);pid=ptr.get('m_PathID',0)
        return ((asset_externals[cab][fid-1] if fid else cab),pid) if pid else None
    def find_refs(t,path=''):
        if isinstance(t,dict):
            if 'm_FileID' in t and 'm_PathID' in t:yield path,t
            else:
                for k,v in t.items():
                    if k in ['m_GameObject','m_Script','m_CorrespondingSourceObject','m_PrefabInstance','m_PrefabAsset']:continue
                    yield from find_refs(v,path+'/'+k)
        elif isinstance(t,list):
            for i,v in enumerate(t):yield from find_refs(v,path+'/'+str(i))
    def walk(root):
        q=[root];seen=set();result=[]
        while q:
            key=q.pop(0)
            if not key or key in seen:continue
            seen.add(key);o=objects.get(key)
            if o is None:result.append({'cab':key[0],'pathId':key[1],'unresolved':True});continue
            if o.type.name not in ['MonoBehaviour','AnimationClip','AnimatorController','AnimatorOverrideController']:continue
            try:t=o.read_typetree()
            except Exception as ex:result.append({'cab':key[0],'pathId':key[1],'type':o.type.name,'error':str(ex)[:300]});continue
            row={'cab':key[0],'pathId':key[1],'type':o.type.name,'name':t.get('m_Name'),'bundle':cab_bundles[key[0]],'references':[]}
            if o.type.name=='AnimationClip':
                muscle=t.get('m_MuscleClip',{});row.update(sample_rate=t.get('m_SampleRate'),start=muscle.get('m_StartTime'),stop=muscle.get('m_StopTime'),event_count=len(t.get('m_Events',[])))
            else:
                row['data']=t
                for field,ptr in find_refs(t):
                    target=key_ptr(key[0],ptr)
                    row['references'].append({'field':field,'target':target})
                    if target and target not in seen:q.append(target)
            result.append(row)
        return result
    rows=[]
    for skin in worlds:
        for path,ref in skin['sources'].items():
            if not path.endswith('_ui.prefab'):continue
            b=next(b for b in skin['bundles'] if b['bundle']==ref['bundle'])
            cab=ref['cab'];selected=json.loads((OUT/'selected_prefab_hierarchies.json').read_text(encoding='utf-8'))
            hi=next(x for x in selected if x['assetPath']==skin['assetPath']);ids={c['id'] for v in hi['variants'] if v['context']=='UI' for n in v['nodes'] for c in n['components'] if c['type']=='PlayableDirector'}
            for item in b['components']:
                if item['id'] not in ids:continue
                t=item['data'];root=key_ptr(cab,t['m_PlayableAsset']);graph=walk(root)
                row={'assetPath':skin['assetPath'],'source_prefab':path,'director_id':item['id'],'wrapMode':t['m_WrapMode'],'updateMode':t['m_DirectorUpdateMode'],'initialTime':t['m_InitialTime'],'sceneBindings':t['m_SceneBindings'],'exposedReferences':t['m_ExposedReferences'],'root':root,'graph':graph};rows.append(row)
                print(skin['assetPath'],'records',len(graph),'names',[(r.get('type'),r.get('name'),r.get('stop'),r.get('error')) for r in graph][:18],flush=True)
    (OUT/'timeline_graphs.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
