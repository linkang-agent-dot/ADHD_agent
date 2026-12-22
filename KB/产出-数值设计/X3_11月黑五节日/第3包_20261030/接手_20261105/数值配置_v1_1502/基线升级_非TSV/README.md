# 非TSV基线升级：44ab → 3632

接手者关心：最新dev_festival的代码/资源差量是否保留、老虎机在途代码是否受损，以及下一步能否编译。**13项非TSV差量已重放到指定WT；本轮六类校验全部通过，134项其它原有非TSV脏改动SHA不变。尚未执行编译或运行验收。**

- 工作树：`D:/X3Worktrees/bf-slot-df-b776-20261105`，分支`work/bf-slot-df-b776-20261105`。
- 三方：base=`44ab0baacaa8875b9c6f7a45b32e8e61f51dde13`；ours=本轮写入前WT；theirs=`3632a379b6e160a12cc19377ee3330d533cc080b`。
- 预检每项都没有本功能本地重叠：8项在场文件与base按LF规范化相等、2项base文件为skip-worktree且物理缺失、3项是上游新增。对已有文本文件使用`git merge-file -p`核三方结果，0冲突；最终13项按目标blob逐字节写入并核SHA。
- 未改变index、HEAD、branch、sparse规则；未写TSV、协议/配置源生成产物、共享主仓；未commit/push/reset。主会话独立处理全部TSV，不能从本报告推导TSV已经升级。

## 修改清单与来源

下表路径均相对WT，全部来自固定theirs，不新增自主代码修复。

|文件|上游变化/处理|
|---|---|
|`client/Assets/Editor/Config/DisplayKey/Display_MiscIcons.asset`|保留目标最新主城特效图标登记|
|`client/Assets/Res/Config/DisplayKey/Path_MiscIcons.asset`|保留配套目标图标路径|
|`client/Assets/Editor/EffectBrowser/EffectPreviewRenderer.cs`|物化目标离屏预览修订；原为S且未落地|
|`client/Assets/Editor/EffectBrowser/P2CityEffectIconBaker.cs`|物化目标主城特效图标烘焙修订；原为S且未落地|
|`client/Assets/Res/UI/CityEffect/Thanksgiving/v2.meta`|新增目标文件夹meta|
|`client/Assets/Res/UI/CityEffect/Thanksgiving/v2/HarvestBanquet.png`|新增目标LFS指针，未下载图片实体|
|`client/Assets/Res/UI/CityEffect/Thanksgiving/v2/HarvestBanquet.png.meta`|新增目标图片导入meta|
|`client/Assets/Scripts/Global/ClientConst.cs`|保留上游主城特效入口隐藏开关|
|`client/Assets/Scripts/RedPoint/Condition/Read/ReadData/ReadDataNewID.cs`|保留上游特效未读计数门禁|
|`client/Assets/Scripts/RedPoint/Config/RedPointConfig.cs`|保留特效红点ReadData绑定|
|`client/Assets/Scripts/RedPoint/Config/RedPointEventConfig.CityEffect.cs`|保留隐藏期间激活红点门禁|
|`client/Assets/Scripts/UI/Player/UIPlayerSkin.cs`|保留上游装扮页签显隐与布局条件|
|`client/Assets/Scripts/UI/TradeHarbor/UITradeHarborFragCompose.cs`|保留上游合成请求Idle/Pending/OutcomeUnknown状态枚举|

## 物化与LFS边界

预检发现EffectBrowser两文件的本地缺失来自稀疏检出；`git ls-files -v -- <path>`均为`S`。主会话明确同意“受管S缺失视为base、不修改index/sparse，仅物化所需13项”。因此没有将缺失当本地删除、没有改索引标记。两文件属于Editor程序集，不编入GameMainLogic；本轮客户端业务编译不能覆盖这两个编辑器工具的编译与运行。后续提交负责人需注意原S标记的状态可见性，按自己获准的提交流程处理，不能只凭普通diff断言文件已入提交。

PNG当前只含目标LFS指针：对象SHA256=`0a6c18778b295fc8e720a486429ab71ef6a6869d037a33ebcc059f78807dd447`，实体大小66144字节。指针文件130字节不是可显示图片；本任务明确只需指针，实机集成/资源打包owner须在其获批环境获取实体并校验对象SHA。本任务未覆盖或下载任何现有LFS资源。

## 证据与复用

- [plan.json](plan.json)：三方SHA、实际写入前预像SHA、固定目标、原index SHA、稀疏缺失标记、0冲突清单；134项保护清单另含在场预像，无TSV保护承诺。
- [verification.json](verification.json)：13项结果原始SHA等目标；134项其它非TSV在途改动SHA不变；index/HEAD/branch不变，六类检查PASS。文件内记录核验时间。
- `files/00`～`files/12`：逐项base/ours/theirs/result；原物理缺失路径没有伪造ours文件，另存`effective_ours=base`。原不存在路径在plan中明确`oursSHA256=null`，不将备份当删除授权。
- [upgrade_non_tsv.py](upgrade_non_tsv.py)：固定13项边界，禁止TSV、协议产物和索引写入，写前检查并发变化；未知冲突拒绝写入。`plan`先生成预像与候选，人工审查后才`apply`。**本轮已执行，不要对已升级WT重新跑plan覆盖原预像**；换新目标应新建证据目录并重新指定范围，不盲跑旧脚本。

主会话下一步：继续TSV基线与数值v1配置；在最终冻结文件上重跑本地导表和两端离线编译/配置审查。上述SHA验证只证明本轮差量重放正确，不证明Unity、资源导入、活动、付费或实机已通过。
