"""Trace target native references, preserving unsupported custom-script boundaries."""
import sys,json,struct,hashlib,math
from pathlib import Path
from collections import Counter,deque
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from dw_native_fetch import fetch,ROOT
SHARED=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\dark_war_survival\march_motion')
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\DarkWar_原资源播放链')
def canon(x):
    if isinstance(x,dict):return {k:canon(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [canon(v) for v in x]
    if isinstance(x,int) and not isinstance(x,bool) and abs(x)>2**53:return str(x)
    if isinstance(x,float) and not math.isfinite(x):return None
    return x
def pointers(x):
    if isinstance(x,dict):
        if 'm_FileID' in x and 'm_PathID' in x:
            if x['m_PathID']:yield x
        else:
            for v in x.values():yield from pointers(v)
    elif isinstance(x,list):
        for v in x:yield from pointers(v)
def states(raw):
    # Explicit byte-level evidence, not a general custom-MonoBehaviour decoder.
    assert len(raw)==256
    count=struct.unpack_from('<i',raw,60)[0];assert count==7
    out=[];pos=64
    for _ in range(count):
        fid,pid=struct.unpack_from('<iq',raw,pos);pos+=12
        n=struct.unpack_from('<i',raw,pos)[0];pos+=4
        name=raw[pos:pos+n].decode('utf8');pos=(pos+n+3)&~3
        flag=struct.unpack_from('<i',raw,pos)[0];pos+=4
        out.append({'alias':name,'clip':{'m_FileID':fid,'m_PathID':pid},'raw_trailing_int':flag})
    assert pos==len(raw) and [x['alias'] for x in out]==['Default','attack','attack_move','dead','idle','run','attack_skill']
    return out
def main():
    meta=json.loads((SHARED/'original_index/bundles_meta.json').read_text(encoding='utf8'))
    cabs=json.loads((SHARED/'original_index/cab_to_bundle.json').read_text(encoding='utf8'))
    listing=json.loads((SHARED/'raw_prefab_directory.json').read_text(encoding='utf8'))
    urls={x['name']:x['url'] for x in listing['items'] if not x['dir']}
    selected=json.loads((ROOT/'selected_original_prefabs.json').read_text(encoding='utf8'))
    loaded={};files={};unknown=[]
    def load(cab):
        if cab in loaded:return loaded[cab]
        name=cabs.get(cab)
        if name is None:raise KeyError('unmapped CAB '+cab)
        path=SHARED/'raw_source'/Path(name).name
        if not path.exists():path=fetch('download','bundles/'+Path(name).name,parse=False,url=urls[Path(name).name])
        data=path.read_bytes();wrapped=data.startswith(b'UnityRawUnityFS\0');view=data[8:] if wrapped else data
        env=UnityPy.load(view);objects=list(env.objects)
        for af in {id(o.assets_file):o.assets_file for o in objects}.values():
            key=str(af.name).lower().split('/')[-1];loaded[key]={'objects':{o.path_id:o for o in objects if o.assets_file is af},'file':af,'env':env,'bundle':name,'path':str(path)}
        files[name]={'bundle':name,'path':str(path),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'wrapper':'strip first 8 bytes in-memory' if wrapped else 'native UnityFS','source_url':urls[Path(name).name]}
        print('LOAD',name,len(data),flush=True)
        assert cab in loaded,(cab,list(loaded)[-3:])
        return loaded[cab]
    records={};resolved_roots=[];queue=deque()
    def addptr(cab,ptr):
        if not ptr['m_PathID']:return
        src=load(cab)
        target=cab if not ptr['m_FileID'] else str(src['file'].externals[ptr['m_FileID']-1].path).lower().rsplit('/',1)[-1]
        queue.append((target,ptr['m_PathID']))
    for r in selected['roots']:
        one={'key':r['key'],'name':r['name'],'root_path_id':r['root_id'],'component_counts':r['component_counts'],'subtree_go_ids':[n['go_id'] for n in r['nodes']],'simple_animation':[],'fx_nodes':[]}
        for n in r['nodes']:
            for c in n['components']:queue.append((selected['cab'],c['id']))
            queue.append((selected['cab'],n['go_id']))
            if any(c['type']=='ParticleSystem' for c in n['components']):one['fx_nodes'].append({'path':n['path'],'activeSelf':n['activeSelf'],'components':[{'id':c['id'],'type':c['type']} for c in n['components'] if c['type'] in ['ParticleSystem','ParticleSystemRenderer']]})
        resolved_roots.append(one)
    while queue:
        cab,pid=queue.popleft();key=(cab,pid)
        if key in records:continue
        if cab in ['unity default resources','unity_builtin_extra']:
            records[key]={'cab':cab,'path_id':pid,'type':'UnityBuiltinResource','resolution':'Unity runtime built-in dependency; not a missing external bundle'}
            continue
        src=load(cab);obj=src['objects'].get(pid)
        if obj is None:
            records[key]={'cab':cab,'path_id':pid,'error':'object not in observed CAB'};continue
        row={'cab':cab,'path_id':pid,'type':obj.type.name,'bundle':src['bundle']};records[key]=row
        try:data=obj.read_typetree()
        except Exception as e:
            row['strict_parse_error']=str(e)
            if obj.type.name!='MonoBehaviour':continue
            base=obj.read(check_read=False);data={'m_Script':{'m_FileID':base.m_Script.m_FileID,'m_PathID':base.m_Script.m_PathID}}
            row['base_only']=True;row['raw_sha256']=hashlib.sha256(obj.get_raw_data()).hexdigest()
            if pid in [5756160659860828041,1198865197984137536]:
                row['byte_state_table']=states(obj.get_raw_data())
                for st in row['byte_state_table']:addptr(cab,st['clip'])
                for root in resolved_roots:
                    if any(pid==c['id'] for n in next(r for r in selected['roots'] if r['key']==root['key'])['nodes'] for c in n['components']):root['simple_animation'].append({'component_path_id':pid,'states':row['byte_state_table']})
            else:unknown.append({'cab':cab,'path_id':pid,'type':obj.type.name,'error':str(e)})
        row['name']=data.get('m_Name','')
        if obj.type.name=='Shader':row.update(name=data.get('m_ParsedForm',{}).get('m_Name',row['name']),platforms=data.get('platforms'))
        if obj.type.name in ['Material','MonoScript','Animation','Animator','ParticleSystemRenderer']:row['data']=data
        if obj.type.name=='AnimationClip':row['clip_summary']={k:data.get(k) for k in ['m_Name','m_Legacy','m_Compressed','m_SampleRate','m_AnimationClipSettings']}
        if obj.type.name=='ParticleSystem':row['particle_summary']={k:data.get(k) for k in ['playOnAwake','lengthInSec','looping','moveWithTransform','EmissionModule','TrailModule']}
        refs=list(pointers(data));row['references']=refs
        for p in refs:
            # Mesh/GameObject tree references are safe. Script base only remains explicit.
            addptr(cab,p)
    result={'goal':'Native complete march roots plus original SimpleAnimation walk aliases and original FX; no GLB substitution','version':'1.250.670 / datatable1627 / lua1758 (catalog source)','engine':selected['engine_version'],'root_cab':selected['cab'],'root_bundle':selected['bundle'],'roots':resolved_roots,'files':list(files.values()),'objects':list(records.values()),'unresolved_custom_serialization':unknown,'errors':[x for x in records.values() if 'error' in x],'boundary':'Native PPtr graph from strict native components plus explicitly byte-validated two SimpleAnimation state arrays; other custom bodies remain opaque. No Unity or device visual acceptance.'}
    ROOT.mkdir(exist_ok=True);KB.mkdir(parents=True,exist_ok=True)
    target=KB/'原资源播放清单.json';target.write_text(json.dumps(canon(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    print('DONE files',len(files),'bytes',sum(f['bytes'] for f in files.values()),'objects',len(records),'opaque scripts',len(unknown),'errors',len(result['errors']),flush=True)
if __name__=='__main__':main()
