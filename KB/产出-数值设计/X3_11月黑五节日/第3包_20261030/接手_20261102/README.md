# 第3包接手：老虎机3791／礼包多倍券3740

目标：把未提交机制代码整合到当前df11，以WIP MR供评审；生产投放需业务定稿和新基线实机证据。

**11-03现役状态已转入[界面实现入口](../GUI补齐_20261103/README.md)**：用户恢复离线开发并要求先做界面，老虎机及多倍券界面已推送a94c02f00a1，双端编译/44+33测试/本地导表通过；实机仍受限，不另开Unity。以下保留11-02机制审查与运行历史，旧源SHA、四prefab及暂停描述不能作为11-03当前状态。

## 11-02交付与未决（历史）

- **最新约束（用户11-02 18:30）**：撤回独立Unity路线，不再启动任何Unity；实机验收挂起，!4876保持WIP。离线评审统一看[奖池映射与多倍券候选待审](离线待审_奖池与多倍券_20261102.md)，独立复核9/9。leader通知用户同意强杀并已执行，现46692及本窗4个辅助进程均退出，仅共享74472仍在。已删除获准清理的本WT UnityLockfile，工作树index.lock也不存在；源码/设置差异为0，17908个物化LFS逐SHA匹配HEAD，3个17:20旧有目录meta保留。最终审计`E:/X3SlotAcceptance_20261102/isolated_envfixed/closure_source_audit_FINAL.json`；不能把启动/编译作为运行通过。C盘空间紧张，本窗Library迁移E盘保留的清单已发用户，未获答前原地保留。
- WIP MR [!4876](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4876) → `dev_festival_11`；API `work_in_progress=true`，源SHA与ls-remote相同，详`mr_verified.json`。
- **本轮最终代码交付**：`eae88ca69bf0d5f02c974d49007dc95c8bf4e650`已推，含`ed763898ba1`回流和券收据根治。PUSH-VERIFY通过，远端/MR/本地SHA一致；MR未合入目标。独立技术验收16/16无阻断，记录`独立验收_收据修复_FINAL.json`。
- **最终源码验证**：服务端0错误；客户端`receipt-final/client_summary.json`为exit0、7262源/343引用、tree=`f0d66e48b49c993bc9213a3c8042e507da21e295`，等于最终提交tree；44/44测试（28老虎机＋16券收据）通过。券9文件SHA与源码/最终编译输入一致，日志及真实运行未决见`coupon_receipt_fix/README.md`。
- 快照`b83cdfa467f`保全92文件；回流`fd320dd8`的merge=`a50503c1989`、`6c0b6a99`的merge=`ed763898ba1`均已随最终修复推送。后者只引入AO106031默认排行榜路由，对应rebase6c全量导表exit0、双向零丢行。
- pf-robot三条问题已核对：前两条所称崩溃部分落库在已追同步路径不成立，补源码约束注释；第三条券字典无界已实施有界热journal＋永久归档/冷查/可靠退款，未删旧收据。详`审批BUG逐条核对.md`。未重触发pf-robot，原评论不等于最终代码的新审查。
- 用户已定老虎机**保留普通兑换币＋大奖核双货币，沿19003/4302/52003候选细化**；箱内容、兑换门槛、抽奖券销售价仍待审，不能据此启用生产。
- 用户已定多倍券优先**游戏内原有、前期好卖但后期ROI降低而弱化的礼包**；按GMV和玩家阶段衰减筛选，不只给黑五活动礼包。分析入口`../礼包多倍券_白名单筛选_20261102/`。
- 该分析独立验收14/15、0阻断：11600美酒$19.99为首选讨论，4903007药水$2.99待需求核查；两包合计仅0.46%GMV、晚期买家9/6，衰减不证明ROI因果。具体白名单与试投方案已发用户审定，未写生产。
- 双货币数值草稿数学独立重算通过，正式ROI/货架仍未放行：见`奖池细化_用户已选双货币.md`与`数值独立验收_草稿.json`。
- **四prefab已真实重生**：17:50获批一次性主仓DLL＋4prefab例外；冻结Builder四方法成功执行，四文件生成SHA均与原相同，绑定检查PASS。证据`E:/X3SlotAcceptance_20261102/authorized_1750/generated_prefab_manifest.json`与`prefab_validation.json`。
- **新基线实机仍阻塞**：候选DLL曾实际加载MVID `53271311-e6ed-47f9-ae4c-b2a4f1e1ac9e`、refunded=true；进入Play触发主仓源码自动编译，DLL被覆盖，按批准失败条件中止。未执行QA抽奖/券交易，未开始本轮连续MP4。10项原像已逐字节还原，旧Game/Map与30978/3080已恢复，详`受控集成_一次例外执行与还原.md`。一次例外已用完，不自动重试或覆盖75个C#差量。
- MR直到「业务定稿并落配置＋新基线连续MP4＋leader抽查」全部满足前保持WIP；不自动合入。

## 已有本轮技术证据（仅覆盖a50503c源树）

证据目录：`D:/CodexEvidence/bf-week3-20261102/`。不是旧D盘冻结包，非生产部署产物。

| 项目 | 证据 | 结论 |
|---|---|---|
| 服务端 | server_compile.log | Compile exit0，0错误 |
| 客户端 | client_summary.json / client_compile.log | C#9，7262源／343真实引用，exit0；快照tree与提交tree相同 |
| 网络协议 | protogen.log＋git diff | 官方ProtogenCli重生exit0，网络协议产物无差异；不泛指所有配置bytes |
| 全量配置 | export.log | 官方ExportTable.export_tables全表＋依赖检查，exit0 |
| 双向丢行 | loss_audit.log | 4表零丢行，Text拆复合key |
| 三方逐值 | threeway_audit.log | Item/Text，BAD0 |
| 提交审计 | server_merge_audit.log | local/remote双向无丢失 |
| 算法 | rules_tests.log | 28/28通过 |
| 四prefab | prefab_binding_validation.json | 现存绑定／Canvas／局部几何PASS，非重生成或视觉放行 |
| 最终Builder | SlotMachinePrefabBuilder.dll / builder_compile.log；E盘authorized_1750 | 重编exit0；四生成方法已在Unity执行，输出SHA与原一致；实机视觉仍未放行 |
| QA配置 | QA_ONLY/manifest.json、QA_ONLY/tsv、qa_export.log | 从本轮TSV重建216结果/9阶段/6每日/11榜档及券QA规则，未装live；导表状态看日志末行 |

## 冷启动接手顺序

1. 先读此入口、`MR描述.md`和最新审查结论；查工作树/当前分支/远端目标SHA。
2. 本轮源码单写者为主会话；券收据修复worker仅拥有明确文件；不碰海妖两WT和主仓。
3. 完成本轮审查修复后重跑受影响编译/测试；若配置源变再全量导出。旧通过不证明新代码。
4. 获共享窗明确回执后，使用新编译Builder生成四prefab并回拷，重验绑定和GUI-SOP。真实回归走旧验收目录的`bf_*_record.py`＋`x3_game_rec.py/x3_review_rec.py`，不能用截图拼片。
5. 正式数值/白名单由用户审定后才落生产；最后leader抽查，解除WIP仍需明确放行。

根目录8个未追踪生成CS是接手原现场，未纳入功能提交、未删。本轮仅按17:50例外暂换主仓运行DLL并重生4prefab，最终10项原像SHA全部还原；未改主仓C#、分支或提交。3080曾正常保存/停启后恢复旧Game/Map；65 Center未重启，未清库、未热更、未远端部署、无真钱购买。
