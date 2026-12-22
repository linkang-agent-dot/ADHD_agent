"""Read actual MonoScript assembly bindings, compiled Shader platforms and GPU payloads."""
import json,sys,struct,math,re
from pathlib import Path
from collections import Counter
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
OUT=Path(r'D:\gamelab_cache\la_display_chain_20261117')
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from UnityPy.enums.ShaderCompilerPlatform import ShaderCompilerPlatform
from UnityPy.enums.ShaderGpuProgramType import ShaderGpuProgramType
def safe(v):
    if isinstance(v,float) and not math.isfinite(v):return str(v)
    if isinstance(v,int) and abs(v)>9007199254740991:return str(v)
    if isinstance(v,bytes):return {'bytes':len(v),'head_hex':v[:32].hex()}
    if isinstance(v,dict):return {k:safe(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [safe(x) for x in v]
    return v
def cab(s):return str(s).rsplit('/',1)[-1].lower()
def enum_name(cls,v):
    try:return cls(v).name
    except ValueError:return str(v)
def main():
    manifest=json.loads((SRC/'restore_pack/manifest.json').read_text(encoding='utf-8'))
    graph=json.loads((OUT/'timeline_graphs.json').read_text(encoding='utf-8'))
    objects={};ext={};bundlemap={};envs=[];platforms={}
    for f in manifest['files']:
        b=Path(f['path']).read_bytes();env=UnityPy.load(b[8:] if b.startswith(b'UnityRawUnityFS\0') else b);envs.append(env)
        for o in env.objects:
            c=cab(o.assets_file.name);objects[c,o.path_id]=o;ext[c]=[cab(x.path) for x in o.assets_file.externals];bundlemap[c]=f['bundle'];platforms[c]=str(getattr(o.assets_file,'target_platform','unknown'))
    def ptr(c,p):
        fid=p.get('m_FileID',0);pid=p.get('m_PathID',0)
        return (ext[c][fid-1] if fid else c,pid) if pid else None
    scripts=[];shaders=[];materials=[];errors=[]
    for key,o in objects.items():
        if o.type.name not in ['MonoScript','Shader','Material']:continue
        try:t=o.read_typetree()
        except Exception as e:errors.append({'type':o.type.name,'cab':key[0],'pathId':key[1],'error':str(e)});continue
        row={'cab':key[0],'pathId':key[1],'bundle':bundlemap[key[0]],'bundle_platform':platforms[key[0]]}
        if o.type.name=='MonoScript':row['data']=t;scripts.append(row)
        if o.type.name=='Shader':
            rawplatform=t.get('platforms',t.get('m_Platforms',[]));types=[]
            def visit(v):
                if isinstance(v,dict):
                    for k,x in v.items():
                        if 'GpuProgramType' in k:types.append(x)
                        elif k not in ['compressedBlob','m_CompressedBlob']:visit(x)
                elif isinstance(v,list):
                    for x in v:visit(x)
            visit(t)
            row.update(name=t.get('m_Name') or t.get('m_ParsedForm',{}).get('m_Name'),keys=list(t),platforms=[{'id':x,'name':enum_name(ShaderCompilerPlatform,x)} for x in rawplatform],gpu_program_types=[{'id':x,'name':enum_name(ShaderGpuProgramType,x),'count':types.count(x)} for x in sorted(set(types))],properties=t.get('m_ParsedForm',{}).get('m_PropInfo'),dependencies=t.get('m_Dependencies'),offsets=t.get('offsets'),compressedLengths=t.get('compressedLengths'),decompressedLengths=t.get('decompressedLengths'));shaders.append(row)
        if o.type.name=='Material':
            row.update(name=t.get('m_Name'),shader_ref=t.get('m_Shader'),shader_key=ptr(key[0],t.get('m_Shader',{})),savedProperties=t.get('m_SavedProperties'),keywords=t.get('m_ShaderKeywords',t.get('m_ValidKeywords')),customRenderQueue=t.get('m_CustomRenderQueue'));materials.append(row)
    scriptmap={(r['cab'],r['pathId']):r for r in scripts};timelines=[]
    for skin in graph:
        rows=[]
        for n in skin['graph']:
            if 'm_Script' not in n.get('data',{}):continue
            sk=ptr(n['cab'],n['data']['m_Script']);rows.append({'name':n.get('name'),'object_key':[n['cab'],n['pathId']],'script_key':sk,'script':scriptmap.get(sk,{}).get('data')})
        timelines.append({'assetPath':skin['assetPath'],'objects':rows})
    payloads=[]
    for directory in (SRC/'gpu_payloads').iterdir():
        file=directory/'Action_TL.raw.bytes';bone=directory/'bone.bytes'
        if not file.is_file():continue
        b=file.read_bytes();h=struct.unpack_from('<4e',b);bs=bone.read_text(encoding='utf-8-sig').splitlines();bone_rows=[line for line in bs if line.strip()];header_bones,header_frames,fps,flags=h;expected=8+round(header_bones)*round(header_frames)*12*2
        first=[list(struct.unpack_from('<4e',b,8+i*8)) for i in range(3)];next_bone=[list(struct.unpack_from('<4e',b,8+24+i*8)) for i in range(3)]
        payloads.append({'assetPath':directory.name,'path':str(file),'bytes':len(b),'bone_file':str(bone),'bone_line_count':len(bone_rows),'half_float_header_rgba':list(h),'raw_header_hex':b[:8].hex(),'header_matches_bone_lines':round(header_bones)==len(bone_rows),'frames_over_fps':header_frames/fps,'minimum_bytes_if_header_plus_3x4_matrices':expected,'zero_padding_bytes':sum(v==0 for v in b[expected:]),'remaining_bytes':len(b)-expected,'first_bone_matrix_3x4_candidate':first,'second_bone_matrix_3x4_candidate':next_bone,'pixels_rgba_half':len(b)//8})
    report={'scripts':scripts,'timeline_bindings':timelines,'shaders':shaders,'materials':materials,'gpu_payloads':payloads,'read_errors':errors,'platform_enum_source':r'D:\gamelab_cache\tools\python-libs\UnityPy\enums\ShaderCompilerPlatform.py','gpu_enum_source':r'D:\gamelab_cache\tools\python-libs\UnityPy\enums\ShaderGpuProgramType.py'}
    (OUT/'platform_probe_raw.json').write_text(json.dumps(safe(report),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    print('SCRIPTS',[(x['data'].get('m_ClassName'),x['data'].get('m_Namespace'),x['data'].get('m_AssemblyName')) for x in scripts]);print('SHADERS',[(x['name'],x['platforms'],x['gpu_program_types']) for x in shaders]);print('MATERIALS',len(materials),'ERRORS',errors);print('GPU',[{k:x[k] for k in ['assetPath','bytes','bone_line_count','half_float_header_rgba','frames_over_fps','remaining_bytes','zero_padding_bytes']} for x in payloads])
if __name__=='__main__':main()
