# 行军皮肤底部特效 · 当前诊断入口

用户关心：钓鱼奖励中高级行军皮肤的底部光效/粒子是否完整。依用户要求继续完成代码和原资源检查，不等Unity才推进。**本轮只读：没有产品修改、分支/MR、共享Unity调用。**

## 当前结论
**11-17 晚新增真机证据**：[Infinix 重试](真机_AWM/Infinix_重试_20261117/README.md)。完整套装预览中已实际出现海豚／鲸群、蓝色底部辉光、水面、气泡及水花，可排除整组完全未挂；航迹页仍是普通航迹。尚未覆盖独立 UISkinPreview 与大地图行军，不能判具体缺层或仅 Editor 有问题。原尺寸图、199 秒连续录像、GM 回包及手机释放回执均已归档；没有产品补丁。本节之后的代码调查仍有效，其中“没有本轮运行采样”的文字描述早上那轮，不覆盖本次已取得的像素证据。

**尚不能认定“漏挂”。早期三个关闭水面节点的假设已降级，不能按它直接修：完整模型另有三组启用的同材质底部粒子，而且与P2原版参数一致。没有找到预览加载后又把嵌入鲸群根清掉的代码路径。**

已经确定的独立内容缺口是“专属航迹未制作、沿用普通航迹”，但这与套装底部鲸群/水纹是两条链，不能拿它替代用户所指问题。画面中具体哪一层不足仍未确认，不报已修。

## 身份、真源与原帧
- Item15174「至尊赤鲸潜航号（永久）」UseParameter32|-1 → ShipSkin32 → ShipSkinSuit1002 → FinalSkin36 → UnitTroop401030 → DK_Ship_JuneSuit2025_All → client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab。
- EffectNodes=Fx_zhucheng_haitun_waigua；源prefab为client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab，GUID475764d6de9a3264c93b93f8185e224b。
- 固定!5679 merge1309d30dec9核对3个预览源码和3个资源，与当前现场相同，见df5679-current-counterpart.json。不是他人未提交新改引起的差异。
- 录像取桌面/昨晚录屏_20261117/04_钓鱼_礼包横滑与套装.mp4，对应KB/X3_钓鱼3749_礼包横滑与套装预览_20261116/runtime-real-v1.mp4。本目录12/14/16/18秒原帧可见船体、鲸群和水花。不是01警报片；原片采集约141帧/26.3秒，不能当逐帧完整渲染证明。

## 代码/资源查明了什么
| 检查项 | 结果与证据 |
|---|---|
| 预览是否只挂船体 | 不是。UISkinPreview.RefreshEffectTypeShipSkin取套装最终模型，ApplyCompleteShipSuitPreviewAsync等待模型到位后开启Wing/Cannon/EffectNodes根。旧运行记录也证实三根active，录像可见鲸群。 |
| 三个关闭节点是否是漏挂根因 | 不能这样定。嵌入鲸群的anse/water_a、water_a (1)、shuipo确为ParticleSystem/Renderer，All将其关闭；但P2 High/Low原始All亦如此。更关键的是All另有GameObject/water_a (2)、water_a (3)、shuipo (1)，资源active=1，使用相同Water_029_ykn_Vein_259_2a/Trail_207_Mask_810_1a材质。 |
| 启用的底部粒子会不会根本不播 | 这三组的looping=1、playOnAwake=1，粒子序列化参数与P2 All逐字段相同；不是搬运时漏了循环或自动播放。源码active不代替实际activeInHierarchy/particleCount，尚无本轮运行采样。 |
| 是否加载后又清理掉 | 未找到此路径。ResetModelDisplay在刷新前/关窗执行；CancelAllEffect只清ModelLoadEffectTools登记的独立挂载句柄，不清模型内嵌鲸群；材质恢复只处理MeshRenderer，不改ParticleSystemRenderer。 |
| 动画是否重开被关的三个节点 | 随特效14个Animator所引的两个控制器动画没有这三个恢复曲线。它们保持关闭属原版完整形态设置，不是等晚几秒才开。 |
| 层和相机是否明显配错 | Camera只渲Default（mask=1）；模型加载UIHelper.SetLayerRecursively递归包含隐藏子节点，All直接附加的粒子资源层也已转0。没有静态“底部仍是19层”的证据。 |
| 是否展示水面写深度挡掉 | 此猜测已排除：needWater=1使用SeaWater2，材质残留_ZWrite=1，但实际X3/World/Sea shader两档Pass硬写ZWrite Off，不能用未被shader消费的旧材质字段判遮挡。 |
| 是否相机TexturePipe筛掉特效队列 | 没有此代码。ModelRenderTexturePipe仅Texture数据转发；CameraTargetTextureBinder创建1024RT，不设置渲染队列过滤。海面queue2970，相关粒子shaderqueue3500，正常先海面后粒子。 |
| 是否完全漏了专属航迹 | 是独立未完成内容。31/32/36.FxID3001→Skin3001→DK_Fx_Common_Ship_Move；初始搬运6eb9d063db4明确“未做专属航迹”。不能为了套装底部粒子随意改FxID。 |

可复核数据：deep-static.json（子节点/控制器）、lod-comparison.json（P2 High/Low与X3）、ship-particles.json（All另有11个直接粒子组件）、particle-materials.json、emitter-comparison.json（启用水波与P2参数一致）、preview-layout.json、搬运提交说明.txt。

## 现役对照：谁加载哪部分
- 科技套装1001：EffectNodes=Fx_zhucheng_kejijie，ScienceSuit2025All内EffectReference（脚本GUID9359dfab8348a8e469a9d75790ed2fa2）异步加载Effect/kejijie/Common/Fx_zhucheng_kejijie.prefab，受watchRenderer.isVisible控制。本款鲸群为直接嵌套，不能把该懒加载条件当成本款原因。本轮未实机验证科技款，不冒称它已通过运行对照。
- 道具预览UISkinPreview：套装根由ApplyCompleteShipSuitPreviewAsync开启；独立航迹由FxID→CSkin→ModelDisplayData.CreateEffect→InternalModelManager.CreateEffectByData→ModelLoadEffectTools→EffectManager挂EFFECT_MOVE_MOUNT，不受地图Moving限制。
- UIShipPersonalization：套装页RefreshSelectWithSkinSuit等待模型后ApplySkinSuitPreviewPartsAsync，完整预览/已穿/选中特效位时开根。普通船体/套装页会CancelAllEffect，独立航迹页RefreshSelectWithMoveEffect才CreateEffect，这是现役页面有意分工。
- 大地图：TroopComp.ApplyShipSkinSuitParts按穿戴位开模型预置套装节点；MovementComp.UpdateMoveEffect仅Moving时开独立航迹。两者不能混为一谈。

## 下一步与边界
剩下需要实际采样的是“已启用的底部粒子，最终处于什么父节点/播放态、是否生成粒子、材质可用与是否投影在预览框内”。这不是再盲试三个关闭开关。

已准备**一次只读探针**skin-bottom-probe.cs.txt/run_probe.py（未执行）。在真实15174预览已打开的情况下，一次取所有粒子的完整父链、activeSelf/activeInHierarchy、loop/playOnAwake、playing/particleCount、Renderer/材质/shader支持、相机层、bounds、viewport和inFrustum。脚本不自动开窗、不改节点、不发购买/GM；须新的owner租约文件和current_owner=codex-01a1e214才接bridge。Unity排到后可直接取值，不再现场零散试坐标/猜节点。脚本只通过Python语法检查，C#探针尚未运行，不报运行通过。

目前没有足够证据选择产品补丁，故不为“继续”随意启用原版重复水面。若确认资源层缺失，优先资源修复（客户端DLC）；若为通用预览生命周期/裁切，由leader指定代码owner，客户端DLC；若需求实为新专属航迹，才需资源/DK+FxID配置（DLC+配置）。均不改服务端/协议，不按15174特判，不重开已合!5699。

## 接管
- 诊断工作目录E:/X3MarchBottomFxDiag_20261117；唯一当前结论为本README。
- 诊断历史_早期三节点假设.md仅保留调查历史，首要嫌疑判断已降级，不可照旧建议直接开三个节点。
- 当前未决：具体缺失画面的归因未证实；产品未改，未提修复MR。代码/资源检查已推进到可直接读取真实播放/渲染态，未因Unity排期停止独立工作。
