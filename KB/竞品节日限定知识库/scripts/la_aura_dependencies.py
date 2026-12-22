"""Follow only small exact Spine/mesh/NGUI dependencies; reuse cached 13MB shader bundle."""
import hashlib
import json
import re
import sys
from pathlib import Path
from la_aura_probe import fetch,BASE
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库'); OUT=KB/'美术资产/LA_主城特效原链'
INDEX=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
rows=json.loads((OUT/'六款原根_原生组件与引用.json').read_text(encoding='utf-8'))
listing=json.loads((INDEX/'rawdir_8803c3cc0718.json').read_text(encoding='utf-8-sig'))
urls={i['name']:i['url'] for i in listing['items']}; meta=json.loads((INDEX/'original_index/bundles_meta.json').read_text(encoding='utf-8-sig'))
small=set(d['bundle'] for r in rows for d in r['deps_bundle'] if d['bytes'] < 1_000_000)
files={r['source_root']['bundle']:Path(r['original_file']) for r in rows}
for bundle in sorted(small):
    cached=INDEX/'restore_pack/bundles'/bundle
    if cached.exists():files[bundle]=cached; continue
    path=BASE/'native'/bundle.split('/')[-1]
    if not path.exists():fetch('download','native/'+path.name,parse=False,url=urls[path.name])
    assert path.stat().st_size==meta[bundle]['size'];files[bundle]=path
shader=INDEX/'restore_pack/bundles/ABAsset/shader_a.assetbundles'; assert shader.exists(); files['ABAsset/shader_a.assetbundles']=shader
objects={}; externals={}; ownership={}; environments=[]
for bundle,file in files.items():
    data=file.read_bytes(); env=UnityPy.load(data[8:] if data.startswith(b'UnityRawUnityFS') else data);environments.append(env)
    for o in env.objects:
        cab=str(o.assets_file.name).rsplit('/',1)[-1].lower();objects[(cab,o.path_id)]=o;ownership[cab]=bundle
        externals[cab]=[x.path.rsplit('/',1)[-1].lower() for x in o.assets_file.externals]
def target(cab,p):
    pid=int(p['m_PathID']);fid=p['m_FileID']
    return ((externals[cab][fid-1] if fid else cab),pid) if pid else None
def binary_version(data):
    pos=8; length=0; shift=0
    while True:
        byte=data[pos];pos+=1;length|=(byte&127)<<shift
        if not byte&128:break
        shift+=7
    assert 1<length<=13
    return data[pos:pos+length-1].decode('ascii')
spines=[]; shaders={}; unresolved=[]; summaries=[]
for (cab,pid),o in objects.items():
    if o.type.name!='TextAsset':continue
    t=o.read_typetree();name=t.get('m_Name','')
    if not name.endswith('.skel'):continue
    content=t['m_Script']; raw=content.encode('utf-8','surrogateescape') if isinstance(content,str) else bytes(content)
    spines.append(dict(bundle=ownership[cab],cab=cab,path_id=str(pid),name=name,version=binary_version(raw),header_hex=raw[:32].hex(),byte_count=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
for r in rows:
    cab=r['source_root']['cab'];track_summary=[];max_end=0
    for m in r['monobehaviours']:
        clips=m['data'].get('m_Clips')
        if clips is None:continue
        simple=[dict(start=c['m_Start'],duration=c['m_Duration'],time_scale=c['m_TimeScale'],display=c.get('m_DisplayName'),asset=c['m_Asset']) for c in clips]
        max_end=max([max_end]+[c['m_Start']+c['m_Duration'] for c in clips])
        track_summary.append(dict(class_name=m['class_name'],assembly=m['assembly'],name=m['name'],clips=simple))
    used=[]
    for material in r['materials']:
        key=target(cab,material['shader'])
        if not key:unresolved.append(dict(skin_id=r['skin_id'],material=material['name'],reason='null shader PPtr'));continue
        shader_obj=objects.get(key)
        if shader_obj is None:unresolved.append(dict(skin_id=r['skin_id'],material=material['name'],shader_cab=key[0],shader_path_id=str(key[1]),reason='not in selected cached source set'));continue
        cache_key=key[0]+':'+str(key[1])
        if cache_key not in shaders:
            data=shader_obj.read_typetree();shaders[cache_key]=dict(cab=key[0],path_id=str(key[1]),bundle=ownership[key[0]],name=data.get('m_ParsedForm',{}).get('m_Name'),platforms=data.get('platforms',data.get('m_Platforms')),type=shader_obj.type.name)
        used.append(dict(material=material['name'],material_path_id=material['path_id'],shader=shaders[cache_key]))
    summaries.append(dict(skin_id=r['skin_id'],name=r['name'],tracks=track_summary,computed_max_clip_end_seconds=max_end,computed_end_is_not_runtime_director_duration=True,material_shaders=used))
local=Path(r'C:\x3-project\client\Library\PackageCache')
packages=[]
for name in ['com.esotericsoftware.spine.spine-csharp@6adfde3c0f','com.esotericsoftware.spine.spine-unity@6adfde3c0f']:
    path=local/name/'package.json'; data=json.loads(path.read_text(encoding='utf-8')); packages.append(dict(path=str(path),name=data['name'],version=data['version'],sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
timeline_matches=list(local.glob('com.esotericsoftware.spine*/**/SpineAnimationStateTrack.cs'))+list((Path(r'C:\x3-project\client\Assets')).rglob('SpineAnimationStateTrack.cs'))
report=dict(spine_binary_data=spines,shaders=list(shaders.values()),unresolved_shader_references=unresolved,root_summaries=summaries,local_spine_packages=packages,local_spine_timeline_source_matches=[str(p) for p in timeline_matches],new_download_bytes=sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()),source_files=[dict(bundle=b,path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),downloaded_in_this_task=p.is_relative_to(BASE)) for b,p in files.items()])
assert report['new_download_bytes']<20_000_000
(OUT/'Timeline_Spine_Shader依赖核查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
print(json.dumps(dict(spine=spines,local=packages,shaders=list(shaders.values()),unresolved=unresolved,clip_ends=[(r['skin_id'],r['computed_max_clip_end_seconds']) for r in summaries],new_bytes=report['new_download_bytes']),ensure_ascii=False,indent=2))
