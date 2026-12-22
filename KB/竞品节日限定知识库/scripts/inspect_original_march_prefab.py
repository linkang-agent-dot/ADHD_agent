"""Read actual source Prefab component/PPtr chains, not the flattened model export."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
from collect_eight_game_assets import CACHE,get

GAME='dark_war_survival'
LIBS=Path(r'D:\gamelab_cache\tools\python-libs')
if LIBS.is_dir():sys.path.insert(0,str(LIBS))
import UnityPy

def main():
    indices=CACHE/GAME/'march_motion/original_index'
    cab_map=json.loads((indices/'cab_to_bundle.json').read_text(encoding='utf-8'))
    meta=json.loads((indices/'bundles_meta.json').read_text(encoding='utf-8'))
    models=json.loads((CACHE/'march_original_models.json').read_text(encoding='utf-8'))
    selected=[r for r in models if r['model'] in ['WorldTroopSkin_Dva02','WorldTroopSkin_Jingche','WorldTroopSkin_FoodCar','WorldTroopSkin_Huochetou','WorldTroop_PurpleBoss']]
    source=selected[0]['report']['source'];cab=source.split('::')[-1].rsplit(':',1)[0]
    value=cab_map[cab];print(json.dumps({'source_cab':cab,'mapping':value},ensure_ascii=False)[:1500],flush=True)
    bundle=value if isinstance(value,str) else value[0] if isinstance(value,list) else value.get('bundle')
    info=meta[bundle]
    print(json.dumps({'bundle':bundle,'size':info.get('size'),'dependency_count':len(info.get('deps_bundle',[])),'keys':list(info)},ensure_ascii=False),flush=True)
    parent=Path(bundle).parent.as_posix()
    if not parent.startswith('raw/'):parent='raw/bundles/'+parent
    listing=get(GAME,'entries','march_motion/raw_prefab_directory.json',path=parent)
    entry=next(r for r in listing['items'] if r['name']==Path(bundle).name)
    path=get(GAME,'download','march_motion/raw_source/'+entry['name'],parse=False,url=entry['url'])
    raw=path.read_bytes();skip=8 if raw.startswith(b'UnityRawUnityFS\0') else 0
    env=UnityPy.load(raw[skip:]);objects={o.path_id:o for o in env.objects}
    print(json.dumps({'bundle_objects':len(objects),'types':dict(Counter(o.type.name for o in objects.values()))},ensure_ascii=False),flush=True)
    asset_file=next(iter(objects.values())).assets_file
    externals=[str(x.path) for x in asset_file.externals]
    result={'bundle':bundle,'local_bundle':str(path),'cab':cab,'externals':externals,'models':[]}
    trees={}
    def tree(ident):
        if ident not in trees:trees[ident]=objects[ident].read_typetree()
        return trees[ident]
    for model in selected:
        root_id=int(model['report']['source'].rsplit(':',1)[-1]);root=tree(root_id)
        record={'key':model['key'],'name':model['name'],'root_id':root_id,'objects':[]}
        queue=[root_id];seen=set()
        while queue:
            ident=queue.pop(0)
            if ident in seen or ident not in objects:continue
            seen.add(ident);obj=objects[ident];d=tree(ident)
            if obj.type.name=='GameObject':
                row={'id':ident,'name':d['m_Name'],'components':[]}
                for c in d.get('m_Component',[]):
                    ptr=c.get('component',c);pid=ptr.get('m_PathID')
                    if ptr.get('m_FileID')==0 and pid in objects:
                        comp=objects[pid]
                        row['components'].append({'id':pid,'type':comp.type.name})
                        if comp.type.name not in ['Transform','RectTransform','Animator','Animation','ParticleSystem','TrailRenderer']:continue
                        ct=tree(pid)
                        if comp.type.name in ['Transform','RectTransform']:
                            for child in ct.get('m_Children',[]):
                                if child.get('m_FileID')==0 and child['m_PathID'] in objects:
                                    child_t=tree(child['m_PathID']);queue.append(child_t['m_GameObject']['m_PathID'])
                        if comp.type.name in ['Animator','Animation','ParticleSystem','TrailRenderer']:
                            row.setdefault('motion_components',[]).append({'type':comp.type.name,'id':pid,'data':ct})
                record['objects'].append(row)
        result['models'].append(record)
        motion=[{'name':n['name'],'type':m['type'],'controller':m['data'].get('m_Controller'),'avatar':m['data'].get('m_Avatar'),'legacy_animations':m['data'].get('m_Animations')} for n in record['objects'] for m in n.get('motion_components',[])]
        print(json.dumps({'march':record['name'],'nodes':len(record['objects']),'motion_components':motion},ensure_ascii=False)[:3500],flush=True)
    out=CACHE/'march_prefab_original_components.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
