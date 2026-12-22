"""Preserve the four original 1013 null-slot facts without changing renderers."""
import json
from pathlib import Path
from la_display_null_trail_audit import SRC,CACHE,OUT,canon
def main():
    source=json.loads((SRC/'original_display_components.json').read_text(encoding='utf-8'))
    h=json.loads((CACHE/'selected_prefab_hierarchies.json').read_text(encoding='utf-8'))
    v=next(v for r in h if r['assetPath']=='build_pifu_huanxiangzhicheng' for v in r['variants'] if v['context']=='world')
    b=next(b for r in source if r['assetPath']=='build_pifu_huanxiangzhicheng' for b in r['bundles'] if b['bundle']==v['source']['bundle'])
    obs={o['id']:o['data'] for o in b['components']};rows=[]
    for n in v['nodes']:
        ren=next((obs[c['id']] for c in n['components'] if c['type']=='ParticleSystemRenderer'),None)
        if not ren or ren['m_Materials']!=[{'m_FileID':0,'m_PathID':0}]:continue
        ps=next(obs[c['id']] for c in n['components'] if c['type']=='ParticleSystem')
        rows.append({'path':n['path'],'go_path_id':n['go_id'],'activeSelf':n['activeSelf'],'renderer_enabled':ren['m_Enabled'],'renderMode':ren['m_RenderMode'],'renderMode_name':'Billboard','slots':ren['m_Materials'],'trails_enabled':ps['TrailModule']['enabled'],'emission_enabled':ps['EmissionModule']['enabled'],'emission':ps['EmissionModule'],'subEmitters':ps['SubModule'],'playOnAwake':ps['playOnAwake'],'looping':ps['looping'],'lengthInSec':ps['lengthInSec']})
    assert len(rows)==4 and all(r['renderMode']==0 and not r['trails_enabled'] for r in rows)
    result={'source_root':v['source'],'rows':rows,'conclusion':'Not the same as 1005 trail-only renderer slots. Three renderers are originally disabled. The xulipao parent renderer is enabled but its original EmissionModule is disabled. Preserve original settings and child effects; dynamic manual Emit or runtime enable remains unverified.'}
    (OUT/'1013_原生空材质容器核查.json').write_text(json.dumps(canon(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    text=['# 1013 原生空材质容器核查','','与1005仅拖尾不同：四者均为Billboard(0)、TrailModule=false、slot0源null。没有外部材质PPtr，故不是闭包缺包。','','| 原根相对路径 | Renderer enabled | Emission enabled | Trail |','|---|---|---|---|']
    for r in rows:text.append('| '+r['path'].split('Bone004/',1)[-1]+' | '+str(r['renderer_enabled'])+' | '+str(r['emission_enabled'])+' | false |')
    text+=['','两个Head及huoyan/Y保留源Renderer禁用；不要改动其子特效。xulipao父容器Emission源禁用，但运行时是否有手动Emit或动态开启未核实，不仅凭此声称整段没有绘制。播放器应记录真实运行值和实际粒子数，再决定是否存在材质缺口。','','完整源路径、ID、Emission/SubEmitter原值见同名JSON；未运行Unity或设备。']
    (OUT/'1013_原生空材质容器核查.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print('verified',len(rows),'original null primary slots; three renderers disabled; one emission disabled')
if __name__=='__main__':main()
