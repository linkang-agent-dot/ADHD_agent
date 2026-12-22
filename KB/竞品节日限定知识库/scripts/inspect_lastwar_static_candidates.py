"""Inspect original render materials for four component-negative city roots."""
import hashlib,json,sys,warnings,re
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.helpers import CompressionHelper
UnityPy.config.FALLBACK_UNITY_VERSION='2019.4.41f1';warnings.filterwarnings('ignore',message='No valid Unity version found.*')
ROOT=Path(__file__).resolve().parent.parent;BASE=Path(r'D:\gamelab_cache\last_war\city_dlc_20261119')
proof=json.loads((BASE/'root_download_17001_17002_17003_17004_dependencies.json').read_text(encoding='utf-8'))
assert all(r['accepted'] for r in proof['receipts'])
loaded={};cabmap={};sources={}
for r in proof['receipts']:
    p=Path(r['path']);env=UnityPy.load(p.read_bytes());loaded[p.name]=env;sources[p.name]=r
    for o in env.objects:cabmap[o.assets_file.name.lower()]=(p.name,o.assets_file)
def resolve(owner,ptr):
    if not ptr['m_PathID']:return None,None
    if not ptr['m_FileID']:return owner.assets_file.objects[ptr['m_PathID']],None
    cab=owner.assets_file.externals[ptr['m_FileID']-1].path.rsplit('/',1)[-1].lower()
    b,sf=cabmap[cab];return sf.objects[ptr['m_PathID']],b
batch=json.loads((ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/DLC原根判定/batch_0_348.json').read_text(encoding='utf-8'))
rows=[]
for r in batch['records']:
    if r['has_dynamic']!='未确定':continue
    env=loaded[Path(r['source']['path']).name];mats=[]
    objects=next(o.assets_file.objects for o in env.objects if o.path_id==int(r['root_path_id']))
    transforms={o.path_id:o.read_typetree() for o in objects.values() if o.type.name=='Transform'}
    root_tr=next(pid for pid,t in transforms.items() if t['m_GameObject']['m_PathID']==int(r['root_path_id']))
    todo=[root_tr];gos=set()
    while todo:
        t=transforms[todo.pop()];gos.add(t['m_GameObject']['m_PathID']);todo.extend(p['m_PathID'] for p in t['m_Children'])
    for o in env.objects:
        if o.type.name!='MeshRenderer':continue
        renderer=o.read_typetree()
        if renderer['m_GameObject']['m_PathID'] not in gos:continue
        for ptr in renderer['m_Materials']:
            m,mb=resolve(o,ptr);mt=m.read_typetree();s,sb=resolve(m,mt['m_Shader']);st=s.read_typetree()
            code=[]
            if 9 in st['platforms']:
                i=st['platforms'].index(9)
                field=lambda k:st[k][i] if isinstance(st[k][i],list) else [st[k][i]]
                compressed=bytes(st['compressedBlob'])
                for off,size,length in zip(field('offsets'),field('compressedLengths'),field('decompressedLengths')):
                    blob=CompressionHelper.decompress_lz4(compressed[off:off+size],length)
                    code.extend(x.decode('ascii') for x in re.findall(rb'[\x09\x0a\x0d\x20-\x7e]{20,}',blob) if b'#version' in x)
            text='\n\n--- ORIGINAL GLES ---\n\n'.join(dict.fromkeys(code));shader_file=BASE/(str(s.path_id)+'_original_gles.txt');shader_file.write_text(text,encoding='utf-8')
            mats.append({'material_name':mt['m_Name'],'material_path_id':str(m.path_id),'material_source':sources.get(mb) or r['source'],
                'shader_name':st['m_ParsedForm']['m_Name'],'shader_path_id':str(s.path_id),'shader_source':sources.get(sb),
                'keywords':mt.get('m_ShaderKeywords'),'valid_keywords':mt.get('m_ValidKeywords'),'properties':mt['m_SavedProperties'],
                'shader_platforms':st['platforms'],'original_gles':str(shader_file),'programs':len(code),
                'time_lines':list(dict.fromkeys(line.strip() for line in text.splitlines() if re.search(r'\b(_Time|_SinTime|_CosTime|unity_DeltaTime)\s*\.',line))),
                'dynamic_token_lines':list(dict.fromkeys(line.strip() for line in text.splitlines() if any(k in line.lower() for k in ['_gpuskin','_animtex','_uvspeed','_scrollspeed','_time.','_sintime.','_costime.'])))})
    rows.append({'id':r['id'],'name':r['name'],'component_counts':r['component_counts'],'materials':mats,'has_dynamic':'未确定'})
out=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/四款静态候选_原材质.json'
out.write_text(json.dumps({'records':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'rows':[{'id':r['id'],'materials':[{'name':m['material_name'],'shader':m['shader_name'],'keywords':m['keywords'],'programs':m['programs'],'time_lines':m['time_lines'][:8],'dynamic_lines':m['dynamic_token_lines'][:8]} for m in r['materials']]} for r in rows]},ensure_ascii=False))
