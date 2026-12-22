"""Build bounded handover and fresh file/state/reference validations."""
import json,hashlib,re
from pathlib import Path
from dw_native_target_graph import ROOT,KB,SHARED,canon
def main():
    manifest=json.loads((KB/'原资源播放清单.json').read_text(encoding='utf8'))
    selected=json.loads((ROOT/'selected_original_prefabs.json').read_text(encoding='utf8'))
    meta=json.loads((SHARED/'original_index/bundles_meta.json').read_text(encoding='utf8'))
    containers=json.loads((SHARED/'original_index/containers.json').read_text(encoding='utf8'))
    dirs=json.loads((SHARED/'raw_prefab_directory.json').read_text(encoding='utf8'))
    urls={x['name']:x['url'] for x in dirs['items'] if not x['dir']}
    q=[manifest['root_bundle']];seen=set()
    while q:
        b=q.pop()
        if b in seen:continue
        seen.add(b);q.extend(v for v in meta[b].get('deps_bundle',[]) if v in meta)
    downloaded={f['bundle']:f for f in manifest['files']}
    closure={'kind':'Conservative shared-root bundle dependency closure, not target-only size','files':[{'bundle':b,'bytes':meta[b]['size'],'source_url':urls[Path(b).name],'local_target_graph_path':downloaded.get(b,{}).get('path')} for b in sorted(seen)],'total_bytes':sum(meta[b]['size'] for b in seen),'count':len(seen),'downloaded_target_graph_count':len(downloaded)}
    (KB/'共享原包_保守完整依赖清单.json').write_text(json.dumps(closure,ensure_ascii=False,indent=2),encoding='utf8')
    allobj={(x['cab'],str(x['path_id'])):x for x in manifest['objects']}
    report={'roots':[],'source_listing_evidence':[],'shaders':[{k:o[k] for k in ['name','path_id','cab','bundle','platforms']} for o in manifest['objects'] if o['type']=='Shader'],'platform_meaning':{'9':'GLES3Plus','18':'Vulkan'},'camera':{'status':'Unverified world Camera projection, pose and current LOD','boundary':'The Model2D local 45deg rotation is a node transform, not proof of Camera angle. Do not borrow LA camera.'},'source_version_boundary':'Catalog states 1.250.670/datatable1627/lua1758; this task did not prove a running APK and downloaded originals match that hotfix version.'}
    for r in selected['roots']:
        mr=next(x for x in manifest['roots'] if x['key']==r['key'])
        root={'key':r['key'],'name':r['name'],'prefab':next({'path':p,**v} for p,v in containers.items() if v['pathId']==r['root_id'] and v['cab']==manifest['root_cab']),'node_count':len(r['nodes']),'component_counts':r['component_counts'],'simple_animation':mr['simple_animation'],'fx':[],'legacy_animation':[],'transforms':[{'path':n['path'],'go_id':n['go_id'],'activeSelf':n['activeSelf'],'localPosition':n['localPosition'],'localRotation':n['localRotation'],'localScale':n['localScale']} for n in r['nodes']]}
        for n in r['nodes']:
            ps=next((x for x in n['components'] if x['type']=='ParticleSystem'),None)
            ren=next((x for x in n['components'] if x['type']=='ParticleSystemRenderer'),None)
            if ps:
                d=ps['data'];rd=ren['data']
                root['fx'].append({'path':n['path'],'activeSelf':n['activeSelf'],'renderer_enabled':rd['m_Enabled'],'render_mode':rd['m_RenderMode'],'slots':rd['m_Materials'],'emission_enabled':d['EmissionModule']['enabled'],'trail_enabled':d['TrailModule']['enabled'],'playOnAwake':d['playOnAwake'],'looping':d['looping'],'simulationSpace_raw':d.get('moveWithTransform')})
            for c in n['components']:
                if c['type']=='Animation':root['legacy_animation'].append({'path':n['path'],'component':c['id'],'data':c['data']})
                if c['type']=='Animator':root['animator']={'path':n['path'],'component':c['id'],'data':c['data']}
        report['roots'].append(root)
    code=ROOT/'code/Scene/WorldTroopManager'
    wanted=[('Const.lst',None),('WorldTroopNormalCtrl.lst',':25,39>'),('WorldTroopNormalCtrl.lst',':57,111>'),('WorldTroopNormalCtrl.lst',':135,151>'),('TroopState/WorldTroopStateMove.lst',':105,153>'),('WorldTroopModel2D.lst',':42,75>'),('WorldTroopModel2D.lst',':86,90>')]
    for f,tag in wanted:
        path=code/f;s=path.read_text(encoding='utf8')
        matches=[x for x in re.split(r'(?=^function <)',s,flags=re.M) if tag and tag in x]
        report['source_listing_evidence'].append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'original_function_header':matches[0].splitlines()[0] if matches else None,'original_source_range':tag,'format':'Original Lua 5.4 disassembly listing, not recovered Lua source'})
    (KB/'动作投放与原材质核查.json').write_text(json.dumps(canon(report),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    verified=[]
    for f in manifest['files']:
        p=Path(f['path']);assert p.stat().st_size==f['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'];verified.append(f['bundle'])
    assert not manifest['errors']
    for r in manifest['roots']:
        run=next(s for s in r['simple_animation'][0]['states'] if s['alias']=='run')
        expected='Dva02_walk' if r['name']=='猎天战鹰' else 'jingche02_walk'
        assert any(o.get('name')==expected and str(o['path_id'])==str(run['clip']['m_PathID']) for o in manifest['objects'])
    verification={'files_sha256_freshly_verified':verified,'file_count':len(verified),'bytes':sum(f['bytes'] for f in manifest['files']),'objects_in_native_graph':len(manifest['objects']),'dangling_nonbuiltin_native_references':len(manifest['errors']),'alias_arrays_exact_consumption':{'components':2,'bytes_each':256,'count_each':7},'strict_custom_full_body_remaining':len(manifest['unresolved_custom_serialization']),'no_Unity_or_device_execution':True,'not_visual_acceptance':True}
    (KB/'静态验证.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf8')
    text='''# Dark War 两款原资源播放链

已定位完整原world根、原行走绑定与随行特效，拿到目标渲染引用图的18个原包（33,516,994字节）。这可用于接入原Android资源播放器；尚未做真机视觉验收，不能把原包收齐当作游戏展示已经还原。

| 外观 | 原Prefab / 根PathID | 原行走绑定 | 原根粒子 |
|---|---|---|---|
| 猎天战鹰40001 | WorldTroopSkin_Dva02 / 2813151279503323017 | SimpleAnimation.run → Dva02_walk / -7962572130319407108 | 14 |
| 正义执行者40002 | WorldTroopSkin_Jingche / 2539691841510850880 | SimpleAnimation.run → jingche02_walk / -8258636591781645625 | 5 |

原件Unity2021.3.58f1、平台Android(13)。原APK PlayerSettings已核为**Linear（m_ActiveColorSpace=1）**，BuildSettings同为2021.3.58f1、OpenGLES3/Vulkan；不得沿用LA Gamma。原APK范围提取证据及两款完整LoadAsset路径见[原Player色彩空间与精确加载契约](原Player色彩空间与精确加载契约.md)。

精确完整AssetPath、CAB、原包路径/URL/字节/SHA、子树GO IDs和所有材质/贴图/Shader引用在[原资源播放清单](原资源播放清单.json)。根的46/37个GO计数与原粒子数，均为指定根子树，不是共享整bundle。

## 播放装配

1. 原包先按manifest wrapper字段处理：只有确实为`UnityRawUnityFS`头才内存去前8字节，原件不改；正常UnityFS不处理。用原AssetPath加载完整world根，保留原层级、TRS、材质、粒子顶点流及active状态。
2. actor路径在`Model/A_vehicle_ybc_prefab/A_vehicle@Dva02_skin`或`A_vehicle@jingche02_skin`。原Animator controller为空；真实动作驱动为`SimpleAnimation`（空namespace、Assembly-CSharp.dll）。原脚本表内7个别名已按字节逐项解出，精确消费256字节：Default/attack/attack_move/dead/idle/run/attack_skill。不得把原clip名字改成run或只给无Controller Animator调用Play。
3. 原Lua Move.StartMove（原行137）调用PlayAnim(Const.WorldTroopAnim.Anim_Run)，Const的run值就是`run`。NormalCtrl先GetComponentsInChildren(SimpleAnimation,true)，PlayAnim对状态GetState后Play。另有PlayRunRandomFrame，以RandomFloat(0,1)作为SetStateTime参数再Play；未核该参数是秒还是归一化，也未证明普通Move一定走随机入口，不能擅自解释成归一化相位。
4. 原legacy Animation保留：共有`CarImg_Animation`，警车`Deng`还有`Eff_JingChe_Deng`。警灯不是只靠车轮行走clip就能出现。
5. 战鹰原骨骼挂载`joint2_M/Eff_Dva_fly_point`与`joint7_R/Eff_Dva_fly_wei`下的喷焰、发光和烟雾；警车原`Deng/Eff_JingChe_Deng`下红蓝灯和发光。两者也保留`Model2D/Trail/Eff_xingjunche_cheyin`，其`Par/smoke`源activeSelf=false，不能为了“加烟”强制全开。
6. 2D节点原localPos=(0,0.25,0)、Euler=(45,0,0)、Scale=(2.5,2.5,2.5)，有原Lua GetLocal* 对应；这不是Camera45°证据。SetTrailAngle对trailSmoke.localRotation赋Quaternion.Euler(0,angular,0)。真正世界Camera投影/姿态及当前LOD尚未核实，不复用LA参数。

## 原材质与依赖

9种原Shader均含平台9(GLES3Plus)/18(Vulkan)，未含Windows D3D平台：DarkRim/CharactorV4、DarkRim/Shadow、Effect_D/Almighty_D、Effect_D/Smoke_light_D、Effect_A/Almighty、APS/Blend_simple及3种Sprite/Mask Shader。应沿已存在Android原Shader路线；不新造替代材质。

战鹰两个喷焰父容器、警车警灯父容器的原ParticleRenderer均disabled、slot0为空、Emission和Trail关闭；它们的子粒子有原材质。保留父容器和子效果，不把原空父槽误判成下载缺失，也不把所有空槽一概放行。完整逐节点短表在[动作投放与原材质核查](动作投放与原材质核查.json)。

18包是从指定根native组件及2份原SimpleAnimation别名数组追出的目标引用图（1361对象，无悬空非内置PPtr）；它不是共享root整包的保守完整依赖闭包。完整共享bundle索引闭包267包/229,574,734字节，见[保守完整依赖清单](共享原包_保守完整依赖清单.json)，清单保留观察到的下载URL及哪些已下载。若原播放器要求加载整共享依赖，应使用267包清单而不是假定18包必然够。

## 未决项与验收边界

- SimpleAnimation原运行实现尚未取回；另外12个TouchObjectEventTrigger/AutoAdjustLod/AutoAdjustScale自定义体仍未完整反序列化，已保留严格解析错误。未靠放宽校验冒称脚本完整。
- 原世界Camera、当前LOD、运行期Model2D/3D/Trail可见性切换未验。原Catalog版本为1.250.670/datatable1627/lua1758，本任务未证明运行APK与该热更完全同版。
- 下一步由播放器负责人恢复相同脚本契约或明确记录的原clip适配，在Android原平台验证原root+run动画+独立legacy灯光+原子粒子；记录实际材质支持、LOD、相机和运动状态。通过真实画面后才升级为完整展示，不用现有诊断GLB/GIF代替。

## 目录与复跑

- `原资源播放清单.json`：主机器清单，原包及PPtr、两份原state数组。
- `动作投放与原材质核查.json`：精确Prefab路径、完整TRS、每个粒子状态和原Lua列表证据。
- `共享原包_保守完整依赖清单.json`：267包保守闭包下载计划，未收齐部分如实为空本地路径。
- `静态验证.json`：本轮18包字节/SHA、别名对象和严格JSON验证；不是视觉验收。
- `handoff.md`：本阶段接管摘要。
- D盘原始组件缓存`D:\\gamelab_cache\\dw_native_20261117\\selected_original_prefabs.json`，原Lua listing在同目录code，新增下载在bundles。
- 复跑脚本依次`dw_native_prefab_probe.py`、`dw_native_target_graph.py`、`dw_native_report.py`（只读源与D盘下载；不启动Editor、不占设备）。
'''
    (KB/'README.md').write_text(text,encoding='utf8')
    print('REPORT VERIFIED',verification['file_count'],'files',verification['bytes'],'bytes; closure',len(seen),'files',closure['total_bytes'],'bytes')
if __name__=='__main__':main()
