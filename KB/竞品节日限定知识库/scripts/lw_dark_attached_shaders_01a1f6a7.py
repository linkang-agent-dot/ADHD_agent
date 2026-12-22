"""Trace only materials attached to each approved original world hierarchy; cache shared Shader names."""
import argparse,hashlib,json,re,sys,warnings,zlib,shutil
from pathlib import Path
sys.path.insert(0,'D:/gamelab_cache/tools/python-libs');import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
R=Path(__file__).resolve().parent.parent;E=Path('E:/CompetitorRender/LWLight_01a1f6a7_20261120');B=Path('D:/gamelab_cache/last_war/city_dlc_20261119');A=R/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));ap=argparse.ArgumentParser();ap.add_argument('--ids',nargs='+');ap.add_argument('--retry-missing',action='store_true');args=ap.parse_args();scope=read(E/'approved_scope.json');approved={r['id']:r['approved_record'] for r in scope['records']};mapping=read(B/'city_root_dlc_map.json');byid={r['id']:r for r in mapping['records']};index=mapping['bundle_index'];out=E/'attached_shader_audits_v2';out.mkdir(exist_ok=True);cache_path=E/'shared_shader_names.json';shader_cache=read(cache_path) if cache_path.exists() else {};verified_sources={}
wanted=args.ids or [r['id'] for r in scope['records']];source_dirs=[B/'original_cdn',B/'half_01a1f316/original_cdn',B/'half_01a1f316/original_cdn_retry1',B/'half_01a1f316/original_cdn_retry2']
for sid in wanted:
    target=out/(sid+'.json')
    if target.exists():
        if not args.retry_missing or read(target).get('complete'):continue
        history=E/'original_D_missing_dependency_history';history.mkdir(exist_ok=True)
        if not (history/target.name).exists():shutil.copyfile(target,history/target.name)
    r=byid[sid];audit=read(A/(sid+'.json'));todo=[b['id'] for b in r['bundles']];seen=set()
    while todo:
        bid=todo.pop()
        if bid in seen:continue
        seen.add(bid);todo.extend(index[str(bid)]['dependencies'])
    files=[];missing=[]
    for bid in seen:
        b=index[str(bid)];name=b['name'];p=verified_sources.get(bid)
        if p is None:
            for parent in source_dirs:
                candidate=parent/name
                if candidate.is_file() and candidate.stat().st_size==b['size'] and zlib.crc32(candidate.read_bytes())==b['crc']:
                    p=candidate;verified_sources[bid]=p;break
        if p:files.append(p)
        else:missing.append(name)
    basis='original_index_size_and_CRC_verified_containers';native_input=None
    if missing:
        n=approved[sid].get('source_native_input')
        if n and Path(n).is_dir():
            native_input=Path(n);request=native_input/'requests'/(sid+'-cycle.json');cfg=read(request);files=[]
            for b in cfg['bundles']:
                p=native_input/'original-bundles'/b['file'];assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==b['sha256'];files.append(p)
            basis='leader_approved_frozen_native_containers_exact_request_SHA; original header/approved Nova type-tree wrapping retained'
        else:target.write_text(json.dumps({'id':sid,'complete':False,'missing':missing},indent=2),encoding='utf-8');print('MISSING',sid,len(missing),flush=True);continue
    env=UnityPy.load(*[str(p) for p in files]);assets={str(o.assets_file.name).casefold():o.assets_file for o in env.objects};pid=int(audit['root_path_id']);roots=[f for f in assets.values() if pid in f.objects and f.objects[pid].type.name=='GameObject'];assert len(roots)==1,(sid,len(roots));root=roots[0]
    transforms={o.path_id:o.read_typetree() for o in root.objects.values() if o.type.name=='Transform'};bygo={t['m_GameObject']['m_PathID']:tid for tid,t in transforms.items()};todo=[bygo[pid]];gids=set()
    while todo:
        t=transforms[todo.pop()];gids.add(t['m_GameObject']['m_PathID']);todo.extend(p['m_PathID'] for p in t['m_Children'] if p['m_PathID'])
    def resolve(origin,ptr):
        if not ptr['m_PathID']:return None
        f=origin.assets_file
        if ptr['m_FileID']:f=assets[f.externals[ptr['m_FileID']-1].path.replace('\\','/').split('/')[-1].casefold()]
        return f.objects[ptr['m_PathID']]
    rows=[]
    for o in root.objects.values():
        if o.type.name not in ('SkinnedMeshRenderer','MeshRenderer','ParticleSystemRenderer'):continue
        t=o.read_typetree()
        if t['m_GameObject']['m_PathID'] not in gids:continue
        go=root.objects[t['m_GameObject']['m_PathID']].read_typetree()
        for slot,ptr in enumerate(t.get('m_Materials',[])):
            mat=resolve(o,ptr)
            if mat is None:continue
            mt=mat.read_typetree();sh=resolve(mat,mt['m_Shader'])
            if sh is None:continue
            key=str(sh.assets_file.name)+':'+str(sh.path_id)
            if key not in shader_cache:shader_cache[key]={'name':sh.read_typetree().get('m_ParsedForm',{}).get('m_Name',''),'object_sha256':hashlib.sha256(sh.get_raw_data()).hexdigest()}
            shader=shader_cache[key];character=bool(re.search(r'charact?or|character',shader['name'],re.I))
            rows.append({'renderer_type':o.type.name,'renderer_path_id':str(o.path_id),'gameobject':go['m_Name'],'source_active_self':bool(go['m_IsActive']),'renderer_enabled':bool(t.get('m_Enabled',True)),'material_slot':slot,'material_name':mt['m_Name'],'material_path_id':str(mat.path_id),'material_cab':str(mat.assets_file.name),'shader':shader['name'],'shader_object_sha256':shader['object_sha256'],'character_shader':character,'body_character_material':character and o.type.name!='ParticleSystemRenderer'})
    value={'id':sid,'complete':True,'configured_root':r['configured_root'],'root_path_id':str(pid),'root_source_sha256':audit['source']['sha256'],'hierarchy_gameobjects':len(gids),'attached_materials':rows,'body_character_shaders':sorted({r['shader'] for r in rows if r['body_character_material']}),'character_shaders':sorted({r['shader'] for r in rows if r['character_shader']}),'source_bytes_changed':False,'source_basis':basis,'frozen_native_input':str(native_input) if native_input else None,'original_D_missing_dependency_count':len(missing)}
    target.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8');cache_path.write_text(json.dumps(shader_cache,ensure_ascii=False,indent=2),encoding='utf-8');print('ATTACHED',sid,value['body_character_shaders'],flush=True)
