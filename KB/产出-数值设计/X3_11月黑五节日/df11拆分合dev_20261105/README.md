# df11→dev：当前净残差与8份历史审阅入口

审阅者关心：能看到实际差异、按什么顺序合，以及整批内容和验证是否完整。

**当前只需审[!5128](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5128)**，SHA13c637d442ff93af1d16b07b8d479f8b83967ec1，非WIP→dev、can_be_merged、1文件0增/4删，/changes HTTP200且697字符完整diff。导表exit0、实际bytes25项通过，保留最新五格226名单，仅恢复629十档/633四档。它替代旧第7份!5120的唯一净残差；不是重新合旧10张表。

审阅期间外部**!5124于11-05 10:54:36已merged**，dev64d055c15a56b73646e1ffb24bc02489c0edbc7c已通过dev_festival吸收df11 f32（含!5099）。逐路径、1106个增改单元、55新增/7修改Text key和26组61行Reward业务值核对：原8单仅62911～14四个迁移前任务未被删除，其余意图全吸收。因此原!5114～!5121均已留言并closed，只保留网页小diff审阅，不要再次合入；见absorbed_topic_closure.json、concurrent_intent_residue.json及mr5124_concurrent_merged_receipt.json。

旧!5101亦closed且列明八个取代单号。所有源头均有ls-remote手动核对；新!5128自动push核验未定位仓库，已手动核实远端=13c637d442f、origin分支..HEAD空。未连接Unity、未写共享工作区、不触iGame/Jenkins。dev_festival同有14/4回归，如最终共享环境选该分支，也必须吸收四删后再升级。

## 历史八份审阅范围（均已关闭，实际内容经!5124进入dev）

|顺序|MR|范围|文件|头SHA|单独导表|
|---|---|---|---:|---|---|
|1|[!5114](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5114)|鲸鱼特效贴图|77|3422834df8d4|输入同基线，复用本轮exit0|
|2|[!5115](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5115)|鲸鱼特效材质1|45|3f1ad5d89f74|同上|
|3|[!5116](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5116)|鲸鱼特效材质2|46|70a0050626bf|同上|
|4|[!5117](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5117)|模型、动画、特效、船及Model DK|80|f3e41130b4bc|同上|
|5|[!5118](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5118)|鲸鱼主城资源|64|9cbc1c2e3a12|同上|
|6|[!5119](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5119)|Text与16语|1|9c39d8b291eb|独立变体exit0，最终树相等|
|7|[!5120](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5120)|活动、礼包、奖励等10表|10|4bdbb7759c5a|独立变体exit0，最终树相等|
|8|[!5121](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5121)|双端代码、协议、DK及!5099专属界面资源|60|dde3aee0dc78|独立变体exit0，最终投影导表输入相等|

原设计顺序1→8已被并行!5124整体合入取代，**不要继续执行旧顺序**；表格只供审阅实际差异。原份全部基于同一dev，meta同份、Model DK跟第4份，三条Model链完整。

**整批业务发布约束仍适用**：贴图→材质→模型/特效/主城存在资源引用，文案/配置/代码共同生效；目前完整内容已整体进入目标，新增的!5128四删也须在最终运行分支到位。导表不等于实机验收。

## 网页怎样看差异

8份GET /changes均HTTP200，路径集合与本地逐份精确相等。此GitLab的/diffs接口404，因此用本实例支持的/changes核验。响应**未提供overflow字段**，不能把它当false；HTTP200也不能证明每个文件正文都显示。

- !5119：Text diff有正文；新增55key、无移除、7key的16语值变化，含4个Text_BFShop_*。MR附全key清单，初版误数51的材料保留为*.draft1，不再作为当前结论。
- !5120：Reward的529856字节物理diff被平台留空。MR描述直接内嵌26个真正改变RewardID组的全部前后TSV行，并附[分组审阅MD](reward_group_review.md)及[完整patch](Reward_full.patch)的GitLab下载链接。其余组原始行与组内顺序相同，物理diff较大主要含全表组顺序调整。
- !5117/!5118：共21个新增大资源正文被留空，均不是空文件，且dev原来不存在。MR内嵌[原文审阅清单](large_asset_review.md)：固定已推SHA的blob/raw链接、大小、GUID；原文件全部内容就是新增差异。不把该检查说成实机视觉通过。

机器证据：[mr_diff_verification.json](mr_diff_verification.json)；每份partXX_diffs_http_raw.json保存原HTTP字节，partXX_diffs.json保存格式化对象，两者分别记SHA/bytes且解析对象相同。初版默认overflow=false的回执保留为mr_diff_verification_initial.json，仅作已纠错历史。

## 完整内容与三方身份

- 隔离WT：D:/X3Worktrees/df11-split-full-20261105。
- 冻结dev：f17fbe42aab0c105013d9a817b5788040f4fb4df。
- 冻结df11：f32baeb0b1d5461a36b515cbfd4b76796fe02d2d，含!5099。
- 完整真实双父merge：458adecb3fa656225c1b35d721f623b4059122f0；tree6feb881ebb99a732d20fec975a513ea060d5c83a，父恰为上述dev/df11。
- 8份383路径互不重叠，每个blob/mode等审定完整结果，累计树精确相等，0漏项、0重项；见parts_v2/projection_receipt.json。parts目录及split_plan_draft1.json为未推送的旧DRAFT，正式仅parts_v2。
- 拆分不是cherry-pick或选一侧：先真三方解决字段/组/成员，再投影为可审阅topic提交。topic提交本身不声称完整df11祖先关系已进入dev。后续判断是否已交付要看八单合入与内容，不能仅测试完整锚点的祖先关系。

## 验证与原始红项

完整树全量ExportTable exit0（三签名齐、无Exception），105表语义覆盖、目标静态门禁0，7427源GameMain离线0错。四依赖源码子树与已核旧351相同，实际DLL引用及新冻结源码已独立核对。协议输入/输出与旧完整生成一致性证据相等；本轮普通commit也实际执行staged协议门禁且exit0。没有使用--no-verify。

四个独立导表输入变体baseline/Text/Config/Code均exit0；1～5与基线、6/7与同树、8与已执行变体的导表输入相等，见standalone_export_receipt.json和final_standalone_mapping.json。不虚称跑了八次命令。导表日志明确提示未启用DK强校验；DK用独立完整预打包门禁exit0及正常push门禁通过证明，两者分开。

原始L1 exit1仅4条既定授权重复任务62911～14被删除，63311～14及Reward60350～53保留；结果629十档、633四档。原始L2 exit1仅五白名单双亲共10条“第三值”报告，实际是精确三方并集。语义runner初版方向反了，仅5格顺序比较误判；按dev-first复核AO零异常，其余104表原无异常，未改业务值。原始日志不抹掉，裁决见audit_decisions.json与semantic_resolution.json。L3串列、L4 Pack/Reward/Item均exit0，未解释丢失/覆盖为0。

三处保护：121 TriggerParameter108502；白名单215/210/210/210/210，均含208511～208525；16key×16语深渊探宝新值及实际bytes1078项通过。

## AI审查与交接

机器人曾对原7份报“无问题”（仅diff且有跳过文件）；!5117缺meta告警已按42meta及三Model/四动画GUID证实为误报，[留言883365](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5117#note_883365)已回复。原单随后因内容被!5124吸收关闭，不再要求重触发该误报。新!5128已获AI“无问题”（note883493，仅审diff），独立增量验收6/6通过；最新API回读见mr5128_final_readback.json，远端精确SHA及clean证明见residual_push_receipt.json。尚未合入。

独立验收已闭合原投影、导表映射、网页补证，最终补证4/4通过；旧5101取代文字读回见mr5101_final_replacement_readback.json。原八单创建时头/AI记录final_mr_status_and_ai_notes.json是历史快照，**当前关闭状态以absorbed_topic_closure.json为准**；实际并行合入以mr5124_concurrent_merged_receipt.json为准。当前!5128身份/可合性和完整diff分别为mr5128_residual_receipt.json、mr5128_diff_receipt.json，25项反查为residual_bytes_verification.json。

本窗口未点主线合并；实际!5124由另一窗口完成，本文已核merge commit与内容。未编译最新64的服务端/全客户端，旧7427源编译仅绑定6feb；新!5128纯配置未改任何C#。未部署三服/连接Unity/作GUI录屏验收。环境最新审批版见[共享环境方案](../主仓合df方案_20261104/审批方案_20261105.md)，建议dev_festival且须leader批准、四删同步、容量/源链/编号/独占前置全过；最终验收仍按排期连续实机录屏。

旧536行x3-config-review台账已再次verify exit0，142通过/250不通过/144不适用，见inherited_review_verify_20261105.json及同名log。该台账绑定旧整合对象，完整不代表业务全通过；原未核/历史继承项继续交leader与QA，不冒称当前dev全量复查。!5128本次增量证据另见residual_independent_guard.json和25项bytes反查。

复用方法与工具边界见[大MR拆分与并行合入后的净残差审阅](../../../方法论/tools/X3大MR拆分与净残差审阅_20261105.md)。
