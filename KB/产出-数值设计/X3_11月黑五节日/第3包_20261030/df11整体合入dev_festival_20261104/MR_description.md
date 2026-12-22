将黑五已合功能从 dev_festival_11 整支带入 dev_festival，保留目标侧在分叉后的代码、资源与配置。保持 WIP，不合入，不 squash。

## 拓扑与范围
- 源：df11 `1d1fd3e9ed1d0f8844dc93095a203d39fab01926`。
- 原目标：`b13f5c27837f`；整合期间目标新增 `6d640db5ac0` / `3d3d805d8a8`，均已三方合入。
- 真双父合并：`a24c9ef6b8f`（b13f5c2 + df11）；收口双父：`d67b44adf0dd4c44b662118e70b22521164bf1b7`（a24 + 3d3d）。最终 tree `571dc6254cbec54c82e1752e8cd90b5a5f160b9f`。
- 带入已合 MR：!4878 海妖二期、!4985 一期抢购、!4996 二期抢购/2-5-10阶段、!4994 每日P3纯英雄、!5023 每日P2白名单、!5037 累充629拆组、!5042 白名单与每日门槛16语。
- 未带入未合功能头：!5024、!4997、!4876（逐一Git祖先核验不在df11源）。不操作这些MR。

## 冲突文件与裁决
- `gdconfig/tsv/ActvOnline__ActvOnline.tsv`：100652~100656 的 RechargePointPackWhitelist 双方只追加，按用户要求逐格并集。100652=148项，其余四行=143项；无父侧丢项。100652→629仅10档；100653→633仅4档。
- `gdconfig/tsv/Reward__Reward.tsv`：两侧新增内部行号82190101~06撞号。早建海妖1085021~23（065bbca219a，10-30）保留原号；后建省省卡67122/67123（444313d9864，11-03）完整8行迁82190201~08。五支空号、两父外部引用0；除ID外原始tab后字节完全一致，RewardID/道具/数量/DisplayOrder不改；全表ID唯一、各组连续。
- 六份DK注册表：Display_Item/MechaModel/Memory/Video、Path_Activity/Item按key三方融合，两侧新增与单侧改动都保留；无同key未决或死链。
- `client/Assets/Editor/Config/tableResInfo.txt`：40020502/40020203两新增key同时保留，继承目标既有16个钓鱼旧key删除。
- `ProtoGen`与`VersionControl.cs`仅为生成物冲突：保留目标占位，正式重新导表仅落本WT temp_dev。生成物不随本MR夹带；完整33路径见本地证据generated_placeholder_decisions.json。
- UIActvCumRecharge.cs、RankShow.cs与PostProcessData.py按真实三方自动合并，未整文件选边；目标后续省省卡prefab/文案修改均保留。

## 验证
- driver已注册且真实调用；无批量选边。官方ExportTable在最终tree全量exit0，三成功签名齐、无Traceback/Exception，日志SHA256=c44639689ae51b798cefdef0ef35715f52cac06f0aa3e28be6f8b4c2257167f0。
- 新bytes分组54/54通过；五白名单项数148/143/143/143/143；103912的16语言逐条TSV==bytes。
- 双向丢行：初版89表、最终22表均零丢行；最终值级22表零覆盖；Reward全业务列串列0；最终L4实际扫描本笔merge，Pack/Reward新撞号0。
- 初版L2原10条第三值提示=5个白名单格的双向并集；初版L4原6旧号撞号及untouched-row两条07/08提示，由上述整组迁号保真证据解决。原日志保留，未伪造为零告警。
- 双方i18n key无缺失；101938key×16语言符合三方语义、超表头尾列全空、末行空覆盖0。初版Text结构软告警95行由此解释；最终官方静态检查无配置冲突。
- 资源审计原14项告警及补充16候选已按target历史删除意图核实；另独立检查全部95个--no-renames消失路径，source blob均等于base，target/结果都缺失，无源侧改动遭吞。
- 离线GameMainLogic全量7398源，exit0/errors0，生成器正常。349个编译依赖只读冻结D盘；编译与最终C#子树同为8683303b6dd93014c473209cc747b64b7584097b。
- DK BLOCKING0、GUID通过；独立task-checker：16/17适用客观项通过、blockers0。唯一未过项为继承TSV空尾列的格式warn；DK两类WARN与target一致，稀疏HeroSkin会所美术检查跳过，均不伪称运行验收。

## 发布与边界
- 服务端：本MR无服务端C#增量；配置发布/热加载未执行。
- 客户端：两份既有UI C#、资源与prefab增量；DLC/整包发布适配未单独核定，留待发布验收。
- MESSAGE_VERSION/协议MD5不升号，保留目标VersionControl；无新的旧包门禁。生成配置须按正常发布流程后续重导，本轮不排Jenkins。
- 不连接共享Unity、不写主仓工作区、不改.unity、不碰iGame/Jenkins。此单不包含GUI实机、录屏或既有数值重新ROI评审；P3差$5.90沿用用户已接受不补差结论。
- 第2步!5042补审台账：`KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/累充三项返工_20261104/配置补审/verify_ledger_run.json`（415行，verify exit0）；原47未核/5历史证据留在!5042描述，不因本次合并改成已验。
- 本次完整日志/裁决/独立报告：`KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/df11整体合入dev_festival_20261104/`。

## 建单后的并发目标更新
建单时target已到4b7efc7ddab，新增104703 AdvanceCost修复与远航赛服务端修复/测试，共6个路径；这6文件在本候选相对3d3d基线均未改。只读merge-tree预演无冲突，6路径结果blob与最新target逐字节一致，客户端源码子树仍与已编译版本一致。预演tree=3668fe9bf9191986dde7a6ac150c0e9a6176762d；没有改写已发布MR分支，也不冒称在预演树重跑了导表/服务端编译。证据：latest_target_preservation_preview.json。上述并发修复保留在target，自有owner负责其发布验证。
