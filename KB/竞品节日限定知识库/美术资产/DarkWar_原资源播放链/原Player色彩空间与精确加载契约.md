# DW 原 Player 设置与精确加载契约

原色彩空间为 **Linear（PlayerSettings.m_ActiveColorSpace=1）**；原Unity版本 **2021.3.58f1**。原APK BuildSettings的GraphicsAPIs为OpenGLES3(11)、Vulkan(21)，与原Shader平台一致。不要沿用LA的Gamma。

来源为gamelab已观察的`Dark+War+Survival_1.250.670_APKPure.xapk`，按HTTP206范围访问ZIP中央目录和base APK内`assets/bin/Data/globalgamemanagers`。PlayerSettings的bundleVersion=1.250.670；该成员626532字节、SHA256=`106ee49f3db0516e8a22aab018fa2b7789010b3eb440b83681c12f44fe011cce`，zipfile验证提取成员CRC，UnityPy严格解析零错误。未下载或冒称已哈希整份2.177GB XAPK/44MB base.apk。

## 两款精确原加载名

### 猎天战鹰

- World原包：`install_time_pack/gameres_main_dir_prefabs_march_4c445f1b8034796fcc683d7a2f6766c8.bundle`。
- `LoadAsset<GameObject>("Assets/Main/Prefabs/March/WorldTroopSkin_Dva02.prefab")`，root PathID `2813151279503323017`。
- Walk原包：`install_time_pack/gameres_art_vehicle_a_vehicle_dve_02_845d5371757b1e33ba449d3f63f992cd.bundle`。
- `LoadAssetWithSubAssets<AnimationClip>("Assets/_Art/Models/Vehicle/A_vehicle_Dve_02/animation/A_vehicle@Dva02_walk.fbx")`；唯一精确clip名`Dva02_walk`，PathID `-7962572130319407108`，时长 0.6000000238418579 秒，30.0 fps，loopTime=True。

### 正义执行者

- World原包：`install_time_pack/gameres_main_dir_prefabs_march_4c445f1b8034796fcc683d7a2f6766c8.bundle`。
- `LoadAsset<GameObject>("Assets/Main/Prefabs/March/WorldTroopSkin_Jingche.prefab")`，root PathID `2539691841510850880`。
- Walk原包：`install_time_pack/gameres_art_vehicle_a_vehicle_jingche_02_193ba7d84b3f9828649e477fa9606166.bundle`。
- `LoadAssetWithSubAssets<AnimationClip>("Assets/_Art/Models/Vehicle/A_vehicle_JingChe_02/animation/A_vehicle@jingche02_walk.fbx")`；唯一精确clip名`jingche02_walk`，PathID `-8258636591781645625`，时长 0.40000003576278687 秒，30.0 fps，loopTime=True。

原m_Container每个FBX名有GameObject/Avatar/AnimationClip三条，必须按类型/原clip名取；既有containers.json用字典压平同名项，会漏掉部分clip。仅按文件名猜或认为没有container都不可靠。原SimpleAnimation.run状态表已证到该原clip；显式ClipPlayable是有据适配，不声称复原了原SimpleAnimation实现。

完整本地包路径、SHA、三子资产ID、range证据及原设置字段见同名JSON。源镜头/LOD/缩放及DarkRim外部globals仍未核实；不构造替代Shader，不借用LA参数。
