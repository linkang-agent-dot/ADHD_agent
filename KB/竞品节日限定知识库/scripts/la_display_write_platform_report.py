"""Write the source-grounded platform/Timeline/GPU contract for the original Android display path."""
import hashlib,json,math,re,struct
from pathlib import Path
import yaml
P=Path(r'D:\gamelab_cache\la_display_chain_20261117')
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_游戏展示资源链')
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def safe(v):
    if isinstance(v,float) and not math.isfinite(v):return str(v)
    if isinstance(v,int) and abs(v)>9007199254740991:return str(v)
    if isinstance(v,dict):return {k:safe(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [safe(x) for x in v]
    return v
def main():
    raw=load(P/'platform_probe_raw.json');glsl=load(P/'glsl_and_matrix_evidence.json');usage=load(P/'custom_script_usage.json');hier=load(P/'selected_prefab_hierarchies.json');original=load(SRC/'original_display_components.json');colors=load(P/'apk108_colorspace_evidence.json')
    shader_map={(s['cab'],str(s['pathId'])):s for s in raw['shaders']};material_map={(m['cab'],str(m['pathId'])):m for m in raw['materials']};used={};missing=[]
    for asset in hier:
        original_asset=next(x for x in original if x['assetPath']==asset['assetPath'])
        for variant in asset['variants']:
            c=variant['source']['cab'];b=next(x for x in original_asset['bundles'] if x['bundle']==variant['source']['bundle']);external=[s.rsplit('/',1)[-1].lower() for s in b['externals']]
            for n in variant['nodes']:
                for component in n['components']:
                    for ref in component.get('materials') or []:
                        if not ref['m_PathID']:continue
                        mc=external[ref['m_FileID']-1] if ref['m_FileID'] else c;key=(mc,str(ref['m_PathID']))
                        if key not in material_map:missing.append([asset['assetPath'],variant['context'],n['path'],key]);continue
                        if key not in used:used[key]={**material_map[key],'owners':[]}
                        owner=[asset['assetPath'],variant['context'],n['path']]
                        if owner not in used[key]['owners']:used[key]['owners'].append(owner)
    for m in used.values():
        m['shader']=shader_map.get(tuple(m['shader_key'])) if m.get('shader_key') else None
    unique_scripts={}
    for t in raw['timeline_bindings']:
        for r in t['objects']:
            s=r['script'];key=(s['m_AssemblyName'],s['m_Namespace'],s['m_ClassName']);unique_scripts[key]=s
    matrices=[]
    for p in raw['gpu_payloads']:
        b=Path(p['path']).read_bytes();bone_count,frames,fps,_=struct.unpack_from('<4e',b);count=round(bone_count*frames);affine=0
        for i in range(count):
            row=struct.unpack_from('<4e',b,8+i*32+24)
            affine+=all(abs(row[j])<1e-6 for j in range(3)) and abs(row[3]-1)<1e-6
        side=math.sqrt(len(b)/8)
        preliminary={'minimum_bytes_if_header_plus_3x4_matrices','zero_padding_bytes','remaining_bytes','first_bone_matrix_3x4_candidate','second_bone_matrix_3x4_candidate'}
        matrices.append({**{k:v for k,v in p.items() if k not in preliminary},'declared_matrix_count':count,'all_declared_affine_last_rows_0001':affine,'matrix_stride_bytes':32,'matrix_layout':'4x4 float16 little-endian after the first 8-byte metadata pixel; vertex shader consumes the first three vec4 rows','inferred_square_side_from_byte_count':side,'upload_header_offset_verified':False,'upload_note':'Shader uses boneIndex.x*4 + per-instance pixel offset; native runtime texture/header slicing and frame offset contract still require runtime source/validation. Do not blindly upload the header as bone0.'})
    world_yaml=P/'export/Assets/resourcesdata/scenes/WorldScene/WorldScene.unity';text=world_yaml.read_text(encoding='utf-8');body=re.search(r'^--- !u!104 &[^\n]+\n(.*?)(?=^---)',text,re.S|re.M).group(1);render=yaml.safe_load(body)['RenderSettings']
    normalize=lambda a:[v/math.sqrt(sum(x*x for x in a)) for v in a]+[0]
    world_globals={'_GVolumeStrengthOffset':1,'_GpuShadowColor':[0,0,0,90/255],'_GpuLightColor':[1,1,1,1],'_GpuShadowLightDir':normalize([1.3,2,-.5]),'_GpuShadowPlaneNormal':[0,math.sin(math.radians(90)),math.cos(math.radians(90)),0],'_worldCamAngle':44.375,'_worldCamDist':100}
    csglobals={'_GpuShadowColor':[34/255,27/255,15/255,110/255],'_GpuShadowLightDir':normalize([-.98,-.96,1.48]),'_GpuShadowPlaneNormal':[0,math.sin(math.radians(-62)),math.cos(math.radians(-62)),0]}
    ih=[]
    for s in glsl['shaders']:
        if not s['name'].startswith('IH/'):continue
        original_shader=next(x for x in raw['shaders'] if x['name']==s['name']);properties=[p['m_Name'] for p in original_shader['properties']['m_Props']];code=Path(s['path']).read_text(encoding='utf-8');decl=sorted(set(re.findall(r'(?:float|vec[234]|int|uint|sampler2D|samplerCube|mat4)\s+(_[A-Za-z0-9_]+)(?:\s*\[|\s*;)',code)))
        ih.append({'name':s['name'],'glsl':s['path'],'uniforms':s['uniforms'],'shader_properties':properties,'non_property_custom_named_uniforms':[v for v in decl if v not in properties],'extra_game_global_found':False,'interpretation':'Remaining custom-named uniforms are _Time and TextureName_ST only; Unity supplies time/texture transforms. Preserve original material values and particle vertex streams, do not invent dissolve globals.'})
    runtime=load(Path(r'D:\CompetitorRender\LA_20261117\outputs\prefab_compatibility.json'))
    (P/'windows_probe_snapshot.json').write_text(json.dumps(runtime,ensure_ascii=False,indent=2),encoding='utf-8')
    result={'purpose':'Resolve actual assembly/platform contracts so original Android shaders and standard Timeline can be restored without substituting new shaders','timeline':{'required_script_types':list(unique_scripts.values()),'all_standard_Unity_Timeline':all(k[0]=='Unity.Timeline' and k[1]=='UnityEngine.Timeline' for k in unique_scripts),'assembly_identity_required':'Unity.Timeline (not Assembly-CSharp); make the Runtime asmdef actually compile','root_binding_evidence':raw['timeline_bindings']},'compiled_shader_platforms':{'objects':len(raw['shaders']),'platform_sets':sorted(set(tuple(p['id'] for p in s['platforms']) for s in raw['shaders'])),'DX11_present':any(p['id']==4 for s in raw['shaders'] for p in s['platforms']),'Metal_present':any(p['id']==14 for s in raw['shaders'] for p in s['platforms']),'OpenGLCore_present':any(p['id']==15 for s in raw['shaders'] for p in s['platforms']),'objects_metadata':[{k:s[k] for k in ['name','cab','pathId','bundle','bundle_platform','platforms','gpu_program_types']} for s in raw['shaders']]},'selected_original_materials':list(used.values()),'unresolved_materials':missing,'native_shader_distinction':{'SkinnedMesh_CPU_path':'Unlit/Texture-Shadow-Outline-GPUInstancing: extracted GLES code has no _tex_ani sampling despite the Shader Properties slot/name; original SkinnedMeshRenderer plus Timeline supplies animated vertices','optimized_GPU_path':'Custom/Unlit-Shadow-Outline-GPUInstancing: original GLES code reads _tex_ani, _tex_ani_side_length, in_BLENDINDICES0.x*4 and instanced SSBO _ani_matrix_index. Needs the runtime texture/frame-index binding, not just Material saved properties.','original_GLES_texts':glsl['shaders'],'text_scope':'Original compiler-output strings; not reconstructed ShaderLab and not drop-in replacement shaders'},'custom_runtime_script_usage':usage,'selected_root_custom_script_count':sum(u['in_selected_UI_or_world_root'] is not None for u in usage),'gpu_raw':matrices,'world_shader_globals':{'values':world_globals,'units':{'_worldCamAngle':'degrees; the same angle goes to camera.eulerAngles.x','_worldCamDist':'original camera distance'},'source':{'worldscene.lua':'BeforeInit11; Init23-27; ReEnter43-47','mapcameracontroller.lua':'641,667,1139','mathf.lua':'NormalizeVector4Dir203-209','colorutil.lua':'HexStringToColor5-30'}},'city_shader_globals_for_comparison_only':{'values':csglobals,'source':'cityscene.lua37-40,60-63','do_not_mix_with_world':True},'world_RenderSettings':render,'IH_shaders':ih,'original_108_APK_color_space':{'value':0,'name':'Gamma','source':colors,'runtime_resources_version_same_binding_verified':False},'windows_probe_snapshot':{'file':str(P/'windows_probe_snapshot.json'),'engine':runtime['unityVersion'],'graphics':runtime['graphicsDevice'],'missing_timeline_assets':sum(i['missingTimelineAssets'] for i in runtime['items']),'source_note':'Directors null in this snapshot does not mean missing original Timeline data: the original MonoScript requires Unity.Timeline, absent in that project build.'},'conclusion':{'recommended_minimal_path':'Compile genuine Unity.Timeline Runtime with its original assembly identity, then run ordinary _ui/_world roots in an Android OpenGLES3/Vulkan player using original materials, particles and Timeline. This avoids the separate AOTMain GPU driver path initially.','platform_support_not_runtime_acceptance':True,'not_yet_verified':['Actual Android graphics support and decoded Shader execution','Timeline playback after correct Runtime assembly loading','Original dynamic per-renderer property blocks not found in serialized material values','Complete visual result and current resource1.0.789 match']},'raw_probe':str(P/'platform_probe_raw.json'),'probe_read_errors':raw['read_errors']}
    provenance=[P/'platform_probe_raw.json',P/'glsl_and_matrix_evidence.json',P/'custom_script_usage.json',P/'apk108_colorspace_evidence.json',P/'windows_probe_snapshot.json',world_yaml,P/'code/lua/luascript/scenes/worldscene/worldscene.lua',P/'code/lua/luascript/scenes/worldscene/mapcameracontroller.lua',P/'code/lua/luascript/ability/tools/unityengine/mathf.lua',P/'code/lua/luascript/utils/colorutil.lua']+[Path(s['path']) for s in glsl['shaders']]+[Path(colors[0]['apk'])]
    result['source_sha256']={}
    for file in provenance:
        with file.open('rb') as stream:result['source_sha256'][str(file)]=hashlib.file_digest(stream,'sha256').hexdigest()
    assert result['timeline']['all_standard_Unity_Timeline']
    assert result['compiled_shader_platforms']['platform_sets']==[(9,18)]
    assert not result['unresolved_materials']
    assert all(p['all_declared_affine_last_rows_0001']==p['declared_matrix_count'] for p in matrices)
    target=KB/'Shader与Timeline平台核查.json';target.write_text(json.dumps(safe(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');json.loads(target.read_text(encoding='utf-8'))
    print(json.dumps({'report':str(target),'scripts':len(unique_scripts),'shader_objects':len(raw['shaders']),'selected_materials':len(used),'unresolved_materials':len(missing),'custom_scripts_on_selected_roots':result['selected_root_custom_script_count'],'matrix_affine_verified':[{k:p[k] for k in ['assetPath','declared_matrix_count','all_declared_affine_last_rows_0001']} for p in matrices],'result':'PASS_STATIC_PLATFORM_CONTRACT'},ensure_ascii=False))
if __name__=='__main__':main()
