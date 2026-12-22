df11→dev 拆分 第 4/8 份

本份：鲸鱼模型动画特效与船只prefab，80个文件；SHA `f3e41130b4bce475f9c3cb06663d50e7a32f5dd7`，目标dev。取自最新df11含!5099与dev的完整审定三方结果，替代!5101大单。

## 合并及生效顺序

!5114 → !5115 → !5116 → !5117 → !5118 → !5119 → !5120 → !5121。

| 份 | MR | 模块 | 文件 |
|---|---|---|---:|
|1|!5114|鲸鱼特效贴图|77|
|2|!5115|鲸鱼特效材质 1|45|
|3|!5116|鲸鱼特效材质 2|46|
|4|!5117|鲸鱼模型动画特效与船只prefab|80|
|5|!5118|鲸鱼主城资源|64|
|6|!5119|Text及16语文案|1|
|7|!5120|活动礼包奖励等10表|10|
|8|!5121|客户端服务端协议DK与3735专属界面资源|60|

所有份均以同一dev基线独立开单，文件互不重叠，避免堆叠MR累计超过80文件。第1份贴图→2/3材质→4模型/动画/船及Model DK→5主城；第6份文案→7配置→8代码/协议/DK/3735界面。

**必须同批业务发布**：资源与材质/模型互有引用；第7配置、第8代码与第6文案共同生效。可依次合并审阅，整批合齐前不要只部署某一份或据此开始实机验收。

## 验证与身份

本份为资源/DK份，导表源输入与冻结dev精确相等；显式复用本轮baseline全量ExportTable exit0，未虚称重复执行五次命令。
完整真实双父整合锚点 `458adecb3fa656225c1b35d721f623b4059122f0`，父dev `f17fbe42aab0c105013d9a817b5788040f4fb4df` 与df11 `f32baeb0b1d5461a36b515cbfd4b76796fe02d2d`；完整tree `6feb881ebb99a732d20fec975a513ea060d5c83a`。完整导表exit0，7427源离线编译0错，DK0阻断，L3/L4三家族0。

L1原始1仅四条既定629重复任务删重（633等价任务及奖励保留）；L2原始1仅五白名单双亲共10条并集第三值报告，无未解释丢失/覆盖。105表语义检查原五格顺序比较误判，按实际dev-first复核零异常；原始红项及解释未抹掉。

保护值：AchievePack121=108502；白名单215/210/210/210/210且含208511~208525；16key×16语深渊探宝新值保留，实际bytes1078项通过。629仅10档、633仅4档，奖励值不变。

八份383个路径的blob/mode精确等完整三方树，0漏项、0重项。小单是已审定整合结果的内容投影，不是cherry-pick，也不声称单份已把整支df11祖先历史并入dev；完整merge锚点本地保留供审计。

## 平台大文件diff留空的补充审阅

本实例响应没有overflow字段；HTTP200与路径齐不代表每文件正文都显示。

本份17个大资源diff为空，均为目标dev原来不存在的非空新增资源；原文件完整内容就是新增内容。附件提供固定SHA的网页原文/raw链接、大小、GUID：[large_asset_review.md](/uploads/00de810ccc9c42ca5c0b27d8e24ddf76/large_asset_review.md)

<details><summary>大资源原文审阅清单</summary>

# GitLab大资源空diff补充审阅

21个新增资源被平台留空diff；它们在目标dev原来不存在，原文件完整内容就是新增内容。表内链接固定到已推送各小MR的SHA，可直接查看/下载。
Git内容非空不等于实机视觉通过；本轮未进入Unity。若是LFS指针，size为其声明的载荷大小，不冒充本轮媒体载荷读回。

|MR|原文件（可查看）|Git对象字节|LFS载荷字节|meta GUID|
|---|---|---:|---:|---|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.anim](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.anim) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.anim)|302905|非指针|95e7704340a4eee45adcc0018f615170|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone010.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone010.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone010.prefab)|583110|非指针|314a957c4d087b14ca52e85a1bebaa8b|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone011.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone011.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone011.prefab)|583065|非指针|d35e46a549a347e42b3cc69e92c08694|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone012.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone012.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone012.prefab)|352578|非指针|3c21ad55c5c919d439af67a9f6b25141|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone013.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone013.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone013.prefab)|352670|非指针|f0fed8562e136874b9ab57401e97ea68|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone045.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone045.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone045.prefab)|236725|非指针|4db9e2ba9f69aa5488f3b3d32b7897e8|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_chushui.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_chushui.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_chushui.prefab)|832472|非指针|e99d6ed4ce06cd5468fca40495fa9197|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone016.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone016.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone016.prefab)|235357|非指针|f18dc986f1387dd4bb2b175a897b5417|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone021.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone021.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone021.prefab)|233950|非指针|2fe7b180e157849418fb4531291b57e6|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_moguiyu_Bone026.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_moguiyu_Bone026.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_moguiyu_Bone026.prefab)|234012|非指针|daed512e365d97c42b156f53fd6ef8f9|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_rushui.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_rushui.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_rushui.prefab)|955626|非指针|20f15e5fce5eacb48ad0a6320b9a4442|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab)|1294590|非指针|57de2e754f407b246900115d499a2420|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_baozha.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_baozha.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_baozha.prefab)|2258502|非指针|c7d73ebbeec6fc04098622862293b5ea|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_kaigai.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_kaigai.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_kaigai.prefab)|593234|非指针|de63026bd7426474a9e0053883683208|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_xialuo.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_xialuo.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_xialuo.prefab)|359106|非指针|61dd300877ae88e44be59d75f6ba5705|
|!5117|[client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab)|21599175|非指针|475764d6de9a3264c93b93f8185e224b|
|!5117|[client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/f3e41130b4bce475f9c3cb06663d50e7a32f5dd7/client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab)|1450388|非指针|ec578994eb7340cdaf5366b1de20af83|
|!5118|[client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/JuneSkin2025_LV2.anim](https://git.tap4fun.com/x3/x3-project/-/blob/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/JuneSkin2025_LV2.anim) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/JuneSkin2025_LV2.anim)|2715322|非指针|e2a8362d3addac540967f7063a825039|
|!5118|[client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/JuneSkin2025_LV2_All.anim](https://git.tap4fun.com/x3/x3-project/-/blob/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/JuneSkin2025_LV2_All.anim) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/JuneSkin2025_LV2_All.anim)|11707091|非指针|9eff18e9a6c8e434093c487a3c54cadd|
|!5118|[client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/Take 001.anim](https://git.tap4fun.com/x3/x3-project/-/blob/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/Take%20001.anim) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/Fbx/Take%20001.anim)|820428|非指针|c84004fd8502f824ab8fba466968618b|
|!5118|[client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/JuneSkin2025LvALL.prefab](https://git.tap4fun.com/x3/x3-project/-/blob/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/JuneSkin2025LvALL.prefab) · [raw](https://git.tap4fun.com/x3/x3-project/-/raw/9cbc1c2e3a12c4a3f061e73f4a084d626a204360/client/Assets/Res/Unit/WorldMap/Homeland/Homeland_JuneSkin2025/JuneSkin2025LvALL.prefab)|1445542|非指针|d36af1d7e2ec17b40be6fc62aae08fec|

</details>

资源非空核对：Fx_zhucheng_Haitun_tiaoyue02.anim 302905字节，JuneSuit2025All.prefab 1450388字节；均完整YAML非LFS指针，动画GUID与controller:67一致。此前空文件告警为误报，无资源修补。

## 发布边界

服务端：整批含ServerCommon/协议及Hotfix，需按同版部署核验，未起服/未部署。
客户端：DLC或整包资格未核；本次只有离线编译，未连接Unity/未作GUI实机验收。
MESSAGE版本：2653，发布双端兼容策略由负责人核定。

证据唯一入口：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\df11拆分合dev_20261105\README.md`。

## 本份路径

- `client/Assets/Editor/Config/DisplayKey/Display_Model.asset`
- `client/Assets/Res/Config/DisplayKey/Path_Model.asset`
- `client/Assets/Res/Effect/JuneSkin2025.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_chuxian.anim`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_chuxian.anim.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_chuxian.controller`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_chuxian.controller.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.anim`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.anim.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.controller`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Anim/Fx_zhucheng_Haitun_tiaoyue02.controller.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/FXm_ring_01_Ss.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/FXm_ring_01_Ss.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/FxM_Cylinde_Dygr_002.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/FxM_Cylinde_Dygr_002.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Circle_01_rjn.fbx`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Circle_01_rjn.fbx.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Hailang_001_rjn.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Hailang_001_rjn.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_01_rjn.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_01_rjn.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_02_rjn.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_02_rjn.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_03_rjn.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_03_rjn.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_Jianbian01.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_Plane_Jianbian01.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_hailiang_rjn.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_hailiang_rjn.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_haixing_01.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_haixing_01.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_hantun_01.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_hantun_01.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_shangguang_001.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_shangguang_001.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_yuanpan_rjn.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/Fxm_yuanpan_rjn.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/XF_02.FBX`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fbx/XF_02.FBX.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone010.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone010.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone011.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone011.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone012.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone012.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone013.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone013.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone045.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_Bone045.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_chushui.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_chushui.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone016.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone016.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone021.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_haitun_Bone021.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_moguiyu_Bone026.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_moguiyu_Bone026.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_rushui.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_rushui.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_Bone035.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_baozha.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_baozha.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_kaigai.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_shuimu_kaigai.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_xialuo.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_6yue_v2_xialuo.prefab.meta`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab`
- `client/Assets/Res/Effect/JuneSkin2025/Common/Fx_zhucheng_haitun_waigua.prefab.meta`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025.meta`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab.meta`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025All.prefab.meta`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025L1.prefab`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025L1.prefab.meta`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025L2.prefab`
- `client/Assets/Res/Unit/WorldMap/Ship/JuneSuit2025/Prefab/JuneSuit2025L2.prefab.meta`
