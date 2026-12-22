"""Read the two full original march roots, including source script/animation and FX components."""
import json,sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
P=Path(r'D:\gamelab_cache\dw_native_20261117')
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
def main():
    original=json.loads((CACHE/'march_prefab_original_components.json').read_text(encoding='utf-8'));bundle_path=Path(original['local_bundle']);raw=bundle_path.read_bytes();env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw);objects={o.path_id:o for o in env.objects};af=next(iter(objects.values())).assets_file;errors=[];trees={}
    def tree(i):
        if i not in trees:trees[i]=objects[i].read_typetree()
        return trees[i]
    result={'bundle':original['bundle'],'path':str(bundle_path),'cab':original['cab'],'engine_version':str(af.unity_version),'target_platform':str(af.target_platform),'externals':[str(e.path).rsplit('/',1)[-1].lower() for e in af.externals],'roots':[]}
    for target in ['dark_war_survival-skin-40001','dark_war_survival-skin-40002']:
        source=next(r for r in original['models'] if r['key']==target);queue=[(source['root_id'],'')];seen=set();nodes=[]
        while queue:
            gid,parent=queue.pop(0)
            if gid in seen:continue
            seen.add(gid);g=tree(gid);path=(parent+'/'+g['m_Name']).lstrip('/');node={'go_id':gid,'path':path,'layer':g['m_Layer'],'activeSelf':g['m_IsActive'],'components':[]}
            for ref in g['m_Component']:
                ptr=ref.get('component',ref);cid=ptr['m_PathID'];o=objects.get(cid)
                if ptr['m_FileID'] or o is None:continue
                row={'id':cid,'type':o.type.name}
                try:data=tree(cid);row['data']=data
                except Exception as e:row['parse_error']=str(e);errors.append({'root':target,'path':path,'id':cid,'type':o.type.name,'error':str(e)})
                node['components'].append(row)
                if o.type.name in ['Transform','RectTransform'] and 'data' in row:
                    node['transform_id']=cid;node['localPosition']=data['m_LocalPosition'];node['localRotation']=data['m_LocalRotation'];node['localScale']=data['m_LocalScale']
                    for p in data['m_Children']:
                        if p['m_FileID']==0 and p['m_PathID'] in objects:queue.append((tree(p['m_PathID'])['m_GameObject']['m_PathID'],path))
            nodes.append(node)
        result['roots'].append({'key':target,'name':source['name'],'root_id':source['root_id'],'nodes':nodes,'component_counts':dict(Counter(c['type'] for n in nodes for c in n['components']))})
        print(source['name'],'nodes',len(nodes),'types',result['roots'][-1]['component_counts'],'mono_errors',sum(bool(c.get('parse_error')) for n in nodes for c in n['components']))
    result['parse_errors']=errors;P.mkdir(exist_ok=True);(P/'selected_original_prefabs.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('engine',result['engine_version'],'platform',result['target_platform'],'errors',errors)
if __name__=='__main__':main()
