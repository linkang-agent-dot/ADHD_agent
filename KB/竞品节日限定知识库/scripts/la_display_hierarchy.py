"""Extract each selected LA display Prefab's own hierarchy, not aggregate bundle counts."""
import json
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
OUT=Path(r'D:\gamelab_cache\la_display_chain_20261117')
def pointer(p):return p.get('m_PathID',p.get('fileID'))
def extract(bundle, root_id):
    objects={r['id']:r for r in bundle['components']}
    gos={r['id']:r['data'] for r in bundle['components'] if r['type']=='GameObject'}
    trs={r['id']:r['data'] for r in bundle['components'] if r['type'] in ['Transform','RectTransform']}
    t_by_go={pointer(t['m_GameObject']):i for i,t in trs.items()}
    root_t=t_by_go[root_id];queue=[(root_t,'')];seen=set();nodes=[];external=[]
    while queue:
        tid,parent=queue.pop(0)
        if tid in seen:continue
        seen.add(tid);t=trs[tid];gid=pointer(t['m_GameObject']);go=gos[gid];path=(parent+'/'+go['m_Name']).lstrip('/')
        components=[]
        for ref in go.get('m_Component',[]):
            ref=ref.get('component',ref);cid=pointer(ref)
            if ref.get('m_FileID',0)!=0 or cid not in objects:continue
            c=objects[cid]
            if c['type'] in ['Transform','RectTransform']:continue
            data=c['data'];item={'id':cid,'type':c['type']}
            if c['type']=='Animator':item.update(avatar=data.get('m_Avatar'),controller=data.get('m_Controller'),enabled=data.get('m_Enabled'))
            if c['type']=='PlayableDirector':item.update(asset=data.get('m_PlayableAsset'),bindings=data.get('m_SceneBindings'),initialState=data.get('m_InitialState'),initialTime=data.get('m_InitialTime'),wrapMode=data.get('m_WrapMode'),updateMode=data.get('m_DirectorUpdateMode'),exposedReferences=data.get('m_ExposedReferences'))
            if c['type']=='ParticleSystem':item.update(playOnAwake=data.get('playOnAwake'),looping=data.get('looping'),lengthInSec=data.get('lengthInSec'),startDelay=data.get('startDelay'))
            if c['type'] in ['ParticleSystemRenderer','MeshRenderer','SkinnedMeshRenderer']:item.update(materials=data.get('m_Materials'),enabled=data.get('m_Enabled'))
            components.append(item)
        nodes.append({'path':path,'go_id':gid,'transform_id':tid,'layer':go.get('m_Layer'),'activeSelf':go.get('m_IsActive'),'localPosition':t['m_LocalPosition'],'localRotation':t['m_LocalRotation'],'localScale':t['m_LocalScale'],'components':components})
        for p in t.get('m_Children',[]):
            cid=pointer(p)
            if p.get('m_FileID',0)==0 and cid in trs:queue.append((cid,path))
            else:external.append(p)
    return {'nodes':nodes,'external_children':external,'counts':{typ:sum(c['type']==typ for n in nodes for c in n['components']) for typ in ['ParticleSystem','ParticleSystemRenderer','Animator','PlayableDirector','MeshRenderer','SkinnedMeshRenderer']}}
def main():
    source=json.loads((SRC/'original_display_components.json').read_text(encoding='utf-8'));result=[]
    for row in source:
        item={'assetPath':row['assetPath'],'variants':[]}
        for path,ref in row['sources'].items():
            if not path.endswith(('_ui.prefab','_world.prefab')):continue
            bundle=next(b for b in row['bundles'] if b['bundle']==ref['bundle'])
            record={'context':'UI' if path.endswith('_ui.prefab') else 'world','source':{'path':path,**ref},**extract(bundle,ref['pathId'])}
            item['variants'].append(record)
            print(row['assetPath'],record['context'],'root',record['nodes'][0],'counts',record['counts'],'external',len(record['external_children']))
        result.append(item)
    OUT.mkdir(exist_ok=True);(OUT/'selected_prefab_hierarchies.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
