# Dark War 原资源播放链接管

目标：猎天战鹰40001、正义执行者40002，以原world Prefab+原行走clip+原粒子/拖尾完整播放；诊断GLB/GIF不是整套验收。

## 最新交付（替代下方早期暂停状态）

追加已核原Player：`原Player色彩空间与精确加载契约.md/.json`。从已观察XAPK通过HTTP206范围提取base APK原globalgamemanagers（CRC核验，626532B，SHA256=106ee49f3db0516e8a22aab018fa2b7789010b3eb440b83681c12f44fe011cce），严格解析零错：PlayerSettings.m_ActiveColorSpace=1=Linear，bundleVersion=1.250.670；BuildSettings Unity2021.3.58f1，GraphicsAPIs=[11,21]=OpenGLES3/Vulkan。不能沿用LA Gamma。未下载或哈希整份XAPK/base APK。两walk原m_Container精确FBX加载路径/三子资产PPtr及30fps/loopTime true均已核；Dva02为0.60000002384s，Jingche0.40000003576s。已同步主对话和播放器agent，原相机/LOD/globals边界不变。

唯一入口README.md，正式原资源播放清单.json、动作投放与原材质核查.json、静态验证.json已完成。18包目标渲染PPtr图33,516,994字节实际下载/复用原件并本轮重验SHA；1361对象零悬空非内置引用。2份SimpleAnimation状态表严格消费原256字节，7个别名，run确指原walk。保守267包229,574,734字节闭包只列下载计划，没有称已下载。

可交播放器做原AndroidBundle→原world根→原actor Animator/Avatar→原AnimationClipPlayable/run clip的样板，保留原子粒子与原legacy警灯动画；这是静态可执行装配判断，尚未跑Android证明。9种Shader原平台均GLES3Plus/Vulkan，不必新造Shader。原自定义Mono仅SimpleAnimation、TouchObjectEventTrigger、AutoAdjustLod、AutoAdjustScale，无自定义Renderer或GPUSkinningAnimator。后三者完整实现和运行时LOD/缩放未取回，不能擅自解释为无影响；相机未核，不借用LA镜头。

主对话最新要求不再穷举267无关包，只交已证路径与真实缺口。未改图库/播放器/D工程、未启动Unity或占设备。源空材质父粒子为原Renderer disabled、Emission/Trail disabled，不是缺依赖，不应补替代材质。

## 早期调查记录（非当前交付状态）

## 已核原件

- 缓存：`D:\gamelab_cache\dw_native_20261117\selected_original_prefabs.json`。源Unity2021.3.58f1 / Android平台13。
- 共享world bundle：`install_time_pack/gameres_main_dir_prefabs_march_4c445f1b8034796fcc683d7a2f6766c8.bundle`；CAB `cab-0d04e6ab4f2293422c8034cfcf17d302`。
- Dva02根2813151279503323017，46GO、14粒子；Jingche根2539691841510850880，37GO、5粒子。计数均为选定根子树，非整bundle。
- actor上原`SimpleAnimation`，MonoScript PathID2741318375804649237，class SimpleAnimation、空namespace、Assembly-CSharp.dll。原Animator controller为空，不能只给Animator Play("run")。
- 两个256字节SimpleAnimation自定义体含7个state alias，`run`原PPtr直接指向Dva02_walk（fileID53 / -7962572130319407108）或jingche02_walk（fileID46 / -8258636591781645625）。目前仅读base+原字节布局定位；其余自定义字段未宣称完整反序列化。
- WorldTroopNormalCtrl原Lua反汇编确认GetComponentsInChildren(SimpleAnimation,true)，PlayAnim先GetState(animName)再Play(animName)。Const.Anim_Run="run"。源listing：D缓存code/Scene/WorldTroopManager/。
- 警车`Deng`另有原legacy Animation：Eff_JingChe_Deng；两者有原CarImg Animation和Trail/Eff_xingjunche_cheyin，不可裁成单独模型。

## 未决与当前暂停点

完整依赖闭包/clip别名结构化解析、原材质Shader平台、实际世界镜头与LOD/拖尾开关尚未正式交付。现有shared root bundle闭包267包约230MB是保守整包依赖，不能说两款精简依赖已收齐。严格typetree对14个自定义MB报错（expected36/164/44/84/256 vs32）；保留明确错误，未放宽后冒称完整。

主对话于本阶段临时加急LA1005/1013空材质门禁调查；DW暂挂。LA证据见相邻`LA_游戏展示资源链/1005_幽灵空材质槽核查.*`、`1013_原生空材质容器核查.*`。

下一步：结构化提取原SimpleAnimation7别名与精确PPtr，target根依赖与材质平台闭包，给Android组原根+原动作+原粒子清单；不运行Unity，不占设备。
