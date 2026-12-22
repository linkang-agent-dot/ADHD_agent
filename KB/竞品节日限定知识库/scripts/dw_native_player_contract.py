"""Exact original LoadAsset names and native PlayerSettings evidence for DW player."""
import json,hashlib,sys
from pathlib import Path
sys.path.insert(0,r'D:\gamelab_cache\tools\python-libs')
import UnityPy
from dw_native_target_graph import ROOT,KB,canon
def main():
    pack=json.loads((KB/'原资源播放清单.json').read_text(encoding='utf8'))
    by_bundle={f['bundle']:f for f in pack['files']}
    settings=json.loads((ROOT/'apk_settings/colorspace_evidence.json').read_text(encoding='utf8'))
    enums=json.loads((ROOT/'apk_settings/enum_reflection.json').read_text(encoding='utf-8-sig'))
    ps=json.loads((ROOT/'apk_settings/PlayerSettings_1.json').read_text(encoding='utf8'))
    bs=json.loads((ROOT/'apk_settings/BuildSettings_11.json').read_text(encoding='utf8'))
    ggm=settings['settings'][0];assert hashlib.sha256(Path(ggm['path']).read_bytes()).hexdigest()==ggm['sha256']
    assert ps['m_ActiveColorSpace']==enums['ColorSpace']['Linear']==1
    assert ps['bundleVersion']=='1.250.670' and bs['m_Version']=='2021.3.58f1'
    targets=[{'key':'dark_war_survival-skin-40001','name':'猎天战鹰','root_name':'WorldTroopSkin_Dva02','root_path_id':2813151279503323017,'walk_name':'Dva02_walk','walk_path_id':-7962572130319407108},{'key':'dark_war_survival-skin-40002','name':'正义执行者','root_name':'WorldTroopSkin_Jingche','root_path_id':2539691841510850880,'walk_name':'jingche02_walk','walk_path_id':-8258636591781645625}]
    cache={}
    def load(bundle):
        if bundle not in cache:
            f=by_bundle[bundle];raw=Path(f['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==f['sha256']
            env=UnityPy.load(raw[8:] if raw.startswith(b'UnityRawUnityFS\0') else raw)
            obs={o.path_id:o for o in env.objects};ab=next(o.read_typetree() for o in obs.values() if o.type.name=='AssetBundle')
            cache[bundle]=(obs,ab)
        return cache[bundle]
    roots,rootab=load(pack['root_bundle'])
    for t in targets:
        t['world_bundle']=by_bundle[pack['root_bundle']]
        t['world_asset_path']=next(k for k,v in rootab['m_Container'] if v['asset']['m_PathID']==t['root_path_id'])
        clip=next(o for o in pack['objects'] if o.get('type')=='AnimationClip' and str(o['path_id'])==str(t['walk_path_id']))
        t['walk_bundle']=by_bundle[clip['bundle']];obs,ab=load(clip['bundle'])
        clipobj=obs[t['walk_path_id']];assert clipobj.type.name=='AnimationClip'
        data=clipobj.read_typetree();assert data['m_Name']==t['walk_name']
        rows=[(k,v) for k,v in ab['m_Container'] if v['asset']['m_PathID']==t['walk_path_id']]
        assert len(rows)==1;t['walk_asset_path']=rows[0][0]
        t['walk_same_path_subassets']=[{'asset_path':k,'path_id':v['asset']['m_PathID'],'type':obs[v['asset']['m_PathID']].type.name,'preloadIndex':v['preloadIndex'],'preloadSize':v['preloadSize']} for k,v in ab['m_Container'] if k==t['walk_asset_path']]
        t['walk_sample_rate']=data['m_SampleRate'];clipsettings=data['m_MuscleClip']
        t['walk_duration']=clipsettings['m_StopTime']-clipsettings['m_StartTime'];t['walk_loopTime']=clipsettings['m_LoopTime']
        t['loading_contract']={'world':'AssetBundle.LoadAsset<GameObject>(world_asset_path)','clip':'AssetBundle.LoadAssetWithSubAssets<AnimationClip>(walk_asset_path), require unique exact walk_name plus expected duration. LoadAllAssets<AnimationClip> with same unique-name check is also grounded in original PPtr.','reason':'Original m_Container has three same-FBX-path subassets (GameObject/Avatar/AnimationClip). Existing containers.json dictionary can retain only one and omit the clip.','bind_to':'Original actor Animator under Model/A_vehicle_ybc_prefab; preserve its original Avatar. Original SimpleAnimation run alias proves this walk binding, explicit ClipPlayable remains a documented playback adapter rather than recovered original class.'}
    identity={k:settings['xapk_manifest'][k] for k in ['package_name','version_name','version_code','split_apks']}
    result={'purpose':'Exact original load names and verified original PlayerSettings, no guessed color space or fallback Shader','original_player':{'identity_source':'XAPK manifest plus original base APK PlayerSettings and BuildSettings; Android binary manifest not decoded in this subtask','identity':identity,'PlayerSettings_m_ActiveColorSpace':ps['m_ActiveColorSpace'],'ColorSpace':'Linear','PlayerSettings_bundleVersion':ps['bundleVersion'],'BuildSettings_unity_version':bs['m_Version'],'BuildSettings_graphicsAPIs':bs['m_GraphicsAPIs'],'graphics_api_names':[name for v in bs['m_GraphicsAPIs'] for name,i in enums['GraphicsDeviceType'].items() if i==v],'enum_evidence':enums,'source':settings['source'],'xapk_total_bytes':settings['source_bytes'],'base_apk_member':settings['base_apk_member'],'global_managers':ggm,'range_receipts':settings['ranges'],'integrity_boundary':'globalgamemanagers member CRC checked during nested ZIP extraction and SHA256 checked after extraction. Outer XAPK and whole base.apk were not fully downloaded/hashed; all range cache byte counts/SHA saved. No claim of a full APK checksum.'},'targets':targets,'known_unresolved':['Original SimpleAnimation runtime implementation not recovered; clip adapter must be disclosed.','TouchObjectEventTrigger / AutoAdjustLod / AutoAdjustScale full implementations unresolved.','World camera projection/pose/current LOD and runtime scale/visibility unverified.','DarkRim/CharactorV4 external Shader globals not verified; do not apply LA globals by analogy.','Only 18 target PPtr graph bundles present; conservative 267-bundle closure remains a plan.'],'source_engine_consistency':{'world_bundle':pack['engine'],'apk_buildsettings':bs['m_Version'],'match':pack['engine']==bs['m_Version']}}
    (KB/'原Player色彩空间与精确加载契约.json').write_text(json.dumps(canon(result),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    lines=['# DW 原 Player 设置与精确加载契约','','原色彩空间为 **Linear（PlayerSettings.m_ActiveColorSpace=1）**；原Unity版本 **2021.3.58f1**。原APK BuildSettings的GraphicsAPIs为OpenGLES3(11)、Vulkan(21)，与原Shader平台一致。不要沿用LA的Gamma。','','来源为gamelab已观察的`Dark+War+Survival_1.250.670_APKPure.xapk`，按HTTP206范围访问ZIP中央目录和base APK内`assets/bin/Data/globalgamemanagers`。PlayerSettings的bundleVersion=1.250.670；该成员626532字节、SHA256=`'+ggm['sha256']+'`，zipfile验证提取成员CRC，UnityPy严格解析零错误。未下载或冒称已哈希整份2.177GB XAPK/44MB base.apk。','','## 两款精确原加载名','']
    for t in targets:
        lines+=['### '+t['name'],'','- World原包：`'+t['world_bundle']['bundle']+'`。','- `LoadAsset<GameObject>("'+t['world_asset_path']+'")`，root PathID `'+str(t['root_path_id'])+'`。','- Walk原包：`'+t['walk_bundle']['bundle']+'`。','- `LoadAssetWithSubAssets<AnimationClip>("'+t['walk_asset_path']+'")`；唯一精确clip名`'+t['walk_name']+'`，PathID `'+str(t['walk_path_id'])+'`，时长 '+str(t['walk_duration'])+' 秒，'+str(t['walk_sample_rate'])+' fps，loopTime='+str(t['walk_loopTime'])+'。','']
    lines+=['原m_Container每个FBX名有GameObject/Avatar/AnimationClip三条，必须按类型/原clip名取；既有containers.json用字典压平同名项，会漏掉部分clip。仅按文件名猜或认为没有container都不可靠。原SimpleAnimation.run状态表已证到该原clip；显式ClipPlayable是有据适配，不声称复原了原SimpleAnimation实现。','','完整本地包路径、SHA、三子资产ID、range证据及原设置字段见同名JSON。源镜头/LOD/缩放及DarkRim外部globals仍未核实；不构造替代Shader，不借用LA参数。']
    (KB/'原Player色彩空间与精确加载契约.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print('VERIFIED ColorSpace=Linear/1 Unity='+bs['m_Version']+' graphics='+str(bs['m_GraphicsAPIs']))
    for t in targets:print(t['name'],t['world_asset_path'],t['walk_asset_path'],t['walk_duration'])
if __name__=='__main__':main()
