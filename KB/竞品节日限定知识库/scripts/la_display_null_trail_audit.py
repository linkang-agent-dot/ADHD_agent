"""Audit original null particle material slots; never alter original objects."""
import json,hashlib
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\last_asylum\city_presentation')
CACHE=Path(r'D:\gamelab_cache\la_display_chain_20261117')
OUT=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_游戏展示资源链')
def canon(v):
    if isinstance(v,dict):return {k:canon(x) for k,x in v.items()}
    if isinstance(v,list):return [canon(x) for x in v]
    if isinstance(v,int) and not isinstance(v,bool) and abs(v)>2**53:return str(v)
    return v
def main():
    source=json.loads((SRC/'original_display_components.json').read_text(encoding='utf-8'))
    row=next(r for r in source if r['assetPath']=='build_pifu_guiyixiaowu')
    hierarchy=next(r for r in json.loads((CACHE/'selected_prefab_hierarchies.json').read_text(encoding='utf-8')) if r['assetPath']==row['assetPath'])
    root=next(v for v in hierarchy['variants'] if v['context']=='world')
    bundle=next(b for b in row['bundles'] if b['bundle']==root['source']['bundle'])
    objects={x['id']:x for x in bundle['components']}
    probe=json.loads((CACHE/'platform_probe_raw.json').read_text(encoding='utf-8'))
    mat=next(x for x in probe['materials'] if str(x['pathId'])=='-6974914025309415905')
    shader=next(x for x in probe['shaders'] if str(x['pathId'])==str(mat['shader_key'][1]))
    rows=[]
    for node in root['nodes']:
        renderer=next((objects[c['id']]['data'] for c in node['components'] if c['type']=='ParticleSystemRenderer'),None)
        if not renderer or not any(p['m_PathID']==0 for p in renderer['m_Materials']):continue
        ps=next(objects[c['id']]['data'] for c in node['components'] if c['type']=='ParticleSystem')
        trail=ps['TrailModule']
        rows.append({'path':node['path'],'go_path_id':node['go_id'],'activeSelf':node['activeSelf'],'renderer_enabled':renderer['m_Enabled'],'renderMode':renderer['m_RenderMode'],'renderMode_name':'None' if renderer['m_RenderMode']==5 else 'UNRESOLVED','material_slots':renderer['m_Materials'],'trail':{k:trail[k] for k in ['enabled','mode','ratio','worldSpace','dieWithParticles','textureMode']},'velocity_enabled':ps['VelocityModule']['enabled'],'lengthInSec':ps['lengthInSec'],'looping':ps['looping'],'playOnAwake':ps['playOnAwake']})
    manifest=json.loads((SRC/'restore_pack/manifest.json').read_text(encoding='utf-8'))
    required={root['source']['bundle'],mat['bundle'],shader['bundle']}
    deps=[f for f in manifest['files'] if f['bundle'] in required]
    for f in deps:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
    assert len(rows)==7 and all(x['renderMode']==5 and x['trail']['enabled'] and x['material_slots'][0]['m_PathID']==0 and x['material_slots'][1]['m_PathID']==-6974914025309415905 for x in rows)
    result={'conclusion':'Seven original active trail-only particle renderers have intentional null primary particle material slots, not unresolved dependencies. Preserve all seven systems and their valid original trail material. Validate material slots by actual draw role.','source_root':root['source'],'selected_root_particle_count':root['counts']['ParticleSystem'],'enum_evidence':{'method':'Read-only .NET reflection, no Editor process','assembly':r'C:\Program Files\Unity\Hub\Editor\2022.3.61f1c1\Editor\Data\Managed\UnityEngine\UnityEngine.ParticleSystemModule.dll','ParticleSystemRenderMode':{'Billboard':0,'Stretch':1,'HorizontalBillboard':2,'VerticalBillboard':3,'Mesh':4,'None':5}},'rows':rows,'trail_material':mat,'trail_shader':{k:shader[k] for k in ['cab','pathId','bundle','name','platforms','gpu_program_types']},'required_bundles_sha_verified':deps,'validation_boundary':'Static original resource proof; Android visual output remains the player/device team acceptance task.'}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'1005_幽灵空材质槽核查.json').write_text(json.dumps(canon(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    lines=['# 1005 诡奇小屋：幽灵空材质槽核查','','7 个原生粒子系统是仅绘拖尾：`renderMode=None(5)`，主粒子材质槽 0 原本为空；槽 1 是有效的 `16_linhun_01` 拖尾材质。它们均 activeSelf=true、Renderer enabled=true，不能关闭整个粒子系统。','','原材质来自 `assets_artresources_rpg_castle_16guiyixiaowu_refres.assetbundles`，Shader 为 `shader_a.assetbundles` 中的 `IH/IH_trail`（GLES3Plus/Vulkan）。两包均在现有 22 包闭包内，SHA256 已复核。不是缺包。','','校验只允许按实际绘制角色忽略 `None` 的未使用主粒子槽，仍须检查启用拖尾的 trailMaterial、Shader.isSupported；不得推广为忽略所有 null，也不替换原材质。','','| 原根相对路径 | RenderMode | Trail | 槽0 | 槽1 |','|---|---|---|---|---|']
    for x in rows:lines.append('| '+x['path'].split('/Effect_16_guiyixiaowu/',1)[-1]+' | None(5) | enabled / ratio=1 | 源 null | 16_linhun_01 |')
    lines+=['','源根 PathID：`'+str(root['source']['pathId'])+'`；源 CAB：`'+root['source']['cab']+'`。完整 7 路径、PathID、槽指针、材质及 Shader 链和已验 SHA 见同名 JSON。','','以上为原包静态证据；Android 端是否完整绘出幽灵拖尾，仍需播放器修正校验后实测。']
    (OUT/'1005_幽灵空材质槽核查.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('verified',len(rows),'original trail-only systems; material+shader bundles SHA verified',len(deps))
if __name__=='__main__':main()
