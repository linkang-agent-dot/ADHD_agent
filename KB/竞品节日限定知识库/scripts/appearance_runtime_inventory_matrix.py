"""Bounded read-only cached-source runtime inventory; no downloads, Editor or devices."""
import json,sys,hashlib,zipfile
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
KB=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def ref(p,field=None):
    d={'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    if field:d['field_or_location']=field
    return d
def cat(game,kind):
    path=CACHE/game/'march_motion'/kind/'p1.json'
    if not path.exists():return {'status':'No cached first-page catalog observed in the named directory','original_binding':'not audited'}
    d=read(path)
    return {'reported_total':d.get('total'),'assembly_done':d.get('assembly_done'),'source':ref(path,'/total, /assembly_done'),'boundary':'Catalog availability only, not verified native root/clip/particle binding. Zero catalog results do not prove absence in original game.'}
def main():
    specs=[('wos','WOS'),('last_war','Last War'),('lastz','Last Z'),('dark_war_survival','Dark War'),('last_asylum','Last Asylum'),('puzzles_and_survival','P&S'),('Top-Force','Top Force'),('State_of_Survival','SS')]
    entries=[]
    for game,name in specs:
        p=CACHE/game/'models_all.json';models=read(p)
        entries.append({'game':name,'game_id':game,'engine_version':None,'engine_evidence_level':'unknown in inspected cached sources','color_space':None,'shader_platform_status':'not verified','native_model_animation_particle_chain':'No selected original complete playback chain established by this inventory; cached converted art catalog is not a native assembly proof.','required_runtime_or_gap':'Original root, exact dependency closure, clip route, original Shader/material platform and custom runtime scripts remain unverified.','converted_catalog':{'reported_model_total':models.get('total'),'source':ref(p,'/total'),'boundary':'Remote art catalog count, not a count of locally downloaded native prefabs'},'animation_catalog':cat(game,'animation'),'vfx_catalog':cat(game,'vfx'),'evidence':[],'validation_boundary':'Bounded named cache inspection only; no whole-disk scan, downloads, Editor/player builds or device calls.'})
    get=lambda x:next(r for r in entries if r['game_id']==x)
    la_path=KB/'LA_游戏展示资源链/Shader与Timeline平台核查.json';la=read(la_path)
    lar=KB/'LA_游戏展示资源链/LA_四款_游戏展示装配.json'
    get('last_asylum').update({'engine_version':'2022.3.62f1','engine_evidence_level':'previously verified original108 APK BuildSettings and native bundles; reused existing evidence, no re-extraction','color_space':'Gamma','shader_platform_status':'144 original Shader objects: GLES3Plus(9), Vulkan(18); no D3D11/Metal/OpenGLCore','native_model_animation_particle_chain':'4 original city skins, 8 selected normal UI/world roots, original Timeline animation/control tracks and original particles. Source pack22 bundles/35,015,452B. This inventory does not upgrade visual acceptance.','required_runtime_or_gap':'Real Unity.Timeline runtime assembly/namespace; standard AnimationTrack/AnimationPlayableAsset/ControlTrack/ControlPlayableAsset. Selected normal roots have no custom AOTMain components; world_gpu branch needs AOTMain/GPU texture runtime and is a separate unresolved route. Source scene globals must be retained. Native original client108/resource789 alignment and live visual completeness require separate evidence.','evidence':[ref(la_path,'/original_108_APK_color_space/source/0/settings BuildSettings.m_Version; /compiled_shader_platforms; /timeline'),ref(lar)]})
    dw_path=KB/'DarkWar_原资源播放链/原Player色彩空间与精确加载契约.json';dw=read(dw_path)
    dwr=KB/'DarkWar_原资源播放链/原资源播放清单.json';dws=KB/'DarkWar_原资源播放链/动作投放与原材质核查.json'
    get('dark_war_survival').update({'engine_version':dw['original_player']['BuildSettings_unity_version'],'engine_evidence_level':'previously verified original1.250.670 base APK BuildSettings and native bundles; reused existing proof','color_space':dw['original_player']['ColorSpace'],'shader_platform_status':'9 target original Shader types: GLES3Plus(9), Vulkan(18); no D3D native code verified in that graph','native_model_animation_particle_chain':'Dva02 and Jingche original world roots, native Animator/Avatar, exact SimpleAnimation.run→original walk PPtrs; legacy CarImg/警灯 and14/5 original particles retained. Target PPtr graph18 bundles/33,516,994B exists; conservative267-bundle dependency list is not downloaded.','required_runtime_or_gap':'SimpleAnimation original class implementation is not recovered; explicit original ClipPlayable is disclosed adapter. TouchObjectEventTrigger/AutoAdjustLod/AutoAdjustScale full behavior unresolved; native rendering components exist, no GPUSkinningAnimator/custom Renderer in selected roots. Camera/LOD/scale/Shader globals still unverified. Original2021 bundles are not assumed runtime-compatible with the existing2022 Editor.','evidence':[ref(dw_path,'/original_player/PlayerSettings_m_ActiveColorSpace; /original_player/BuildSettings_unity_version; /targets'),ref(dwr,'/engine; /files; /roots'),ref(dws,'/shaders')]})
    # Only WOS old APK already present locally: read native managers in memory.
    apk=Path(r'D:\gamelab_cache\wos\probe_20261116\base.apk');identity=read(apk.with_name('apk_inspection.json'))
    with zipfile.ZipFile(apk) as z:raw=z.read('assets/bin/Data/globalgamemanagers')
    env=UnityPy.load(raw);settings=[]
    for o in env.objects:
        if o.type.name in ['PlayerSettings','BuildSettings']:
            t=o.read_typetree();settings.append({'type':o.type.name,'path_id':str(o.path_id),'fields':{k:t[k] for k in ['bundleVersion','m_ActiveColorSpace','m_Version','m_GraphicsAPIs'] if k in t}})
    ps=next(x['fields'] for x in settings if x['type']=='PlayerSettings');bs=next(x['fields'] for x in settings if x['type']=='BuildSettings')
    assert ps['bundleVersion']=='1.33.9' and bs['m_Version']=='2022.3.62f1' and ps['m_ActiveColorSpace']==1
    wos=get('wos');wos.update({'engine_version':None,'engine_evidence_level':'Gallery1.34.19 source engine unknown; old1.33.9 APK has direct verified settings, kept as a separate version subitem','color_space':None,'native_model_animation_particle_chain':'Current gallery follows independent raw_1.34.19 branch (parent-confirmed scope). Existing report says encrypted source body and limited plain bundles; no complete native city/march root→animation→particle chain verified here. Old1.33.9 decrypted/code artifacts must not silently stand in for1.34.19.','required_runtime_or_gap':'1.34.19 source engine/color space/Shader platform and original component contracts unverified. Existing converted model catalog and public visuals do not supply a complete native playback chain. No new extraction route attempted.','version_subitems':[{'client_version':'1.34.19','role':'current gallery raw branch','engine':None,'color_space':None,'evidence_level':'unknown; named report covers resource-name changes, not native settings','evidence':ref(Path(r'D:\gamelab_cache\wos\1.34.19\meta\REPORT_1.34.19.md'),'section 这次拿不到的; report contains no original engine field')},{'client_version':ps['bundleVersion'],'role':'older APK, excluded as proof of current gallery settings','engine':bs['m_Version'],'color_space':'Linear','native_member_evidence':{'apk':str(apk),'apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'zip_member':'assets/bin/Data/globalgamemanagers','member_sha256':hashlib.sha256(raw).hexdigest(),'member_bytes':len(raw),'objects':settings,'manifest':identity['manifest'],'method':'Fresh strict read_typetree for only PlayerSettings/BuildSettings; native member bytes available in existing APK; no Editor'}}]})
    top_path=Path(r'D:\gamelab_cache\Top-Force\probe_20261116\TRIAGE.md');lines=top_path.read_text(encoding='utf8').splitlines();i=next(i for i,l in enumerate(lines) if 'Unity 2022.3.62f2' in l)
    get('Top-Force').update({'engine_version':'2022.3.62f2','engine_evidence_level':'reported original UnityFS header in existing TRIAGE, not freshly verified from a local original header','native_model_animation_particle_chain':'Converted art/animation/vfx catalogs present; report describes native bundle index and VAT textures, but target root/clip/particle binding has not been established locally by this inventory.','required_runtime_or_gap':'Existing source report: URP + IL2CPP + HybridCLR, encrypted hotupdate DLLs already decrypted in that project. Actual target classes, original Shader compiled platforms, VAT playback contract and selected FX dependencies unverified; reportf2 must not be treated compatible with localf1c1 by assumption.','evidence':[ref(top_path,'line '+str(i+1)),{'path':str(top_path),'line':i+1,'excerpt':lines[i]}]})
    editor_root=Path(r'C:\Program Files\Unity\Hub\Editor');installed=[x.name for x in editor_root.iterdir() if x.is_dir()]
    result={'purpose':'Choose build environments for future8-game native dynamic appearances without confusing converted models, original resource acquisition and game-accurate playback.','games':entries,'locally_installed_editor_folders':installed,'toolchain_recommendations':['Isolate projects by observed original Unity version and render pipeline; share auditable loader/capture source, not a single compiled player for all games.','LA uses2022.3.62f1/Gamma/Android native GLES3 or Vulkan and real Timeline; source scene globals and original renderer material roles remain essential.','DW uses2021.3.58f1/Linear/Android native GLES3 or Vulkan. Matching2021 Editor+Android support is not installed under the inspected Hub directory. Existing2022 build must not be called source-compatible without runtime proof.','TopForce2022.3.62f2 is report-level and URP; first verify a source header/target before choosing Editorf2, do not assumef1c1 is equivalent.','WOS1.34.19 remains unknown despite old1.33.9 verified2022.3.62f1/Linear; other4unknown games require a selected existing source bundle/header or native APK settings before building.','For every target, retain exact game/resource version, selected root PathID, original clip PPtr, native particle/trail/material roles and unresolved custom MonoBehaviour boundary. No substitute Shader/rotation animation to inflate completion.'],'validation_scope':'Only explicit named cached catalogs/reports, previously verified LA/DW manifests and oldWOS existing APK managers; no new large downloads, no full-disk scan, no Editor/device invocation.','unknown_is_not_absent':'Unknown engine or zero assembled animation catalog means not verified here, not proof that native animation or particles do not exist.'}
    target=KB/'八款_原包运行环境矩阵.json';target.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    md='''# 八款原包运行环境矩阵

用途：给后续动态外显选择构建环境。**当前只有LA、DW建立了指定原根/原动作/原粒子的精确装配链；索引里有模型或动画，不等于整套表现已经能忠实运行。**

| 游戏 / 源版本 | Unity原版本 | 原色彩空间 | 原Shader平台 | 当前环境依据与播放缺口 |
|---|---|---|---|---|
| WOS 图库raw_1.34.19 | 未核 | 未核 | 未核 | 独立资源分支；现成报告只核资源名变化/加密边界，不能套旧APK设置；未连完整原根链 |
| WOS 旧APK1.33.9（对照，不算第9款） | 2022.3.62f1，原BuildSettings | Linear，原PlayerSettings=1 | APK graphics API GLES3/Vulkan；业务Shader未核 | 本轮只读现成base.apk的globalgamemanagers；不能证明上行1.34.19 |
| Last War | 未核 | 未核 | 未核 | 有成品模型/动画/特效目录，未核目标原根依赖与动作/粒子绑定 |
| Last Z | 未核 | 未核 | 未核 | 有成品模型/动画/特效目录，未核目标原根依赖与动作/粒子绑定 |
| Dark War1.250.670 | 2021.3.58f1，原BuildSettings/原包一致 | Linear | 目标9种原Shader均GLES3Plus/Vulkan | 两行军原根+run→walk+14/5粒子；SimpleAnimation实现、LOD/缩放/镜头/globals未齐；18目标引用包已在，267整闭包仅清单 |
| Last Asylum1.0.108 | 2022.3.62f1，原BuildSettings/原包一致 | Gamma | 22包144原Shader均GLES3Plus/Vulkan | 四城8普通UI/world根+原Timeline+原粒子；必须真正Unity.Timeline程序集。GPU优化分支另有AOTMain/GPU契约，不能混普通根。当前热更/游戏内效果仍需独立取证 |
| P&S | 未核 | 未核 | 未核 | 有成品模型/动画/特效目录，未核目标原根依赖与动作/粒子绑定 |
| Top Force3.5.1 | 2022.3.62f2，报告级 | 未核 | 未核 | 现成TRIAGE明确原UnityFS头f2、URP/HybridCLR；本轮未有代表原头新核。VAT/热更类型/目标粒子组合未齐，不能认作本机f1兼容 |
| SS | 未核 | 未核 | 未核 | 有成品模型目录；现成动画目录未组装，无完整原根链证据；不能由目录0条推出原游戏没有动画 |

## 共用工具链怎么拆

按**原Unity版本＋渲染管线＋原ColorSpace**分隔项目；共用原Bundle加载、Clip/Timeline驱动、粒子/拖尾实际用槽检查与采集代码，不共用一个已编译Player硬播八款。LA走2022.3.62f1/Gamma，DW走2021.3.58f1/Linear；两者原Shader只支持Android GLES3/Vulkan，本机DX11 unsupported不等于缺资源，不用新Shader补色冒充。

本轮只读本机Hub目录有2022.3.61f1c1、2022.3.62f1c1及后者x86_64目录；没有2021.3.58f1或TopForce报告的2022.3.62f2。f1/f2/c1不能只因同属2022.3便认定资源与API兼容。安装/构建/设备运行均不在此次只读任务内。

其他未知先补“同一目标版本的一个原头或APK设置＋一个具体外显原根”，再定工具链；不要先建通用2022项目再把不兼容解释成缺模型。原资源收齐、适配播放器能动、游戏实际展示一致分别取证。

## 溯源与只读边界

完整每款字段、证据级别、原路径、对象/字段、SHA及模型/动画/特效目录返回值见[机器JSON](八款_原包运行环境矩阵.json)。

- LA/DW直接复用本案已核原件证据，未重复取包。
- WOS旧APK本轮只核PlayerSettings对象1：bundleVersion1.33.9、m_ActiveColorSpace1；BuildSettings对象11：m_Version2022.3.62f1、m_GraphicsAPIs[11,21]。当前raw_1.34.19明确保留未知。
- TopForce证据为现成TRIAGE第10行的“Unity2022.3.62f2（UnityFS头）”；未冒称本轮亲读原头。
- LastWar/LastZ/P&S/SS在指定缓存内未见已核引擎字段，本轮不扩大扫描或下载，只记录未知。成品目录数量仅是远端目录返回，不等于本地原Prefab数量。
- 零新下载、零Editor/真机调用，不改变任何图库、播放器或其他agent目录。
'''
    (KB/'八款_原包运行环境矩阵.md').write_text(md,encoding='utf8')
    verify=read(target);assert len(verify['games'])==8;assert get('wos')['engine_version'] is None
    print('VERIFIED 8 games; LA/DW reused; WOS oldAPK fresh native fields separate from1.34.19; TopForce report-level; other4 unknown')
if __name__=='__main__':main()
