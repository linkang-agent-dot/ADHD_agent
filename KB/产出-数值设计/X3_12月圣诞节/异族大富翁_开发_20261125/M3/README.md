# M3 客户端进度与 Editor 交接

接手者关心：客户端能否接真实服务端、哪些已有离线证据，以及还差什么才能验收。**当前为已提交代码、未验GUI；M3尚未完成。**

## 当前代码和验证

同一df功能分支 `feature/monster-monopoly-df-20261125`，客户端提交[e13b94d4e5a1](https://git.tap4fun.com/x3/x3-project/-/commit/e13b94d4e5a1e47159dea1bb790f82923e6ba6c5)，目录meta补交[678c25489403](https://git.tap4fun.com/x3/x3-project/-/commit/678c254894037879a9c3ef86063017a927c740a7)。正常hooks执行。自动PUSH-VERIFY未定位仓库，已显式ls-remote核远端等于678c25489403，origin分支到本地无额外提交。[Draft MR !6206](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6206)已提前建立到dev_festival，[GET回读](mr-readback.json)确认draft=true且无自动合并。未合主线或发布；M3仍待GUI/运行验收。

| 证据 | 本轮结果 | 能证明的范围 |
|---|---|---|
| 全客户端csc | 7,794源，exit0，0错 | 与编译树971519b2相比，交付提交全部客户端.cs差异为空；不证明窗口能打开 |
| 独立Editor Builder csc | 1源，exit0，0错 | 原生模板生成器可编译；未在Editor执行 |
| 完整服务端构建 | exit0，0错，193警告 | 新活动Condition与真实客户端/服务端共享代码可编译 |
| 实际客户端session+M2真实DTO测试 | Rebuild/run均exit0，13例113断言 | 顺序、超时、重复响应、失败恢复、深拷贝及跨实例保护；不代替Meta/Unity运行 |
| 预览夹具 | build/run exit0 | 实际服务规则生成状态；不是正式配置或运行截图 |
| 原生prefab、PNG与并排图 | 未生成 | 等共享Editor交接，不能报视觉验收 |

小型日志/回执共约154KiB归档[evidence](evidence/)，汇总见[verification.json](verification.json)。完整DLL和输入快照留在 `D:\CodexEvidence\MonsterMonopoly_20261125\M3\`。本轮不改配置，ExportTable不适用；已有M2导表生成文件保留，不混入M3提交。

## 实际接线与配置交接

- `ActivityMeta.MonsterMonopoly`接真实SendGameMsg、Ack/Ntf和断线事件；根ActivityMeta挂初始化/销毁。公开ReqState、ReqRoll(activityID,0或1～6)、ReqRecover和Retry；Roll/Recover共享请求水位及版本，超时重发原参数。业务拒绝后仅重试GetState，不重发已拒绝扣费请求。
- 新ActivityMonsterMonopolyCondition注册type510，窗口作为节日UIActvMainPanel子页。UI标识15100510已核现有源码无撞号。**移动端UITypeAutoRegisterGen仍须在候选程序集可被官方扫描时生成并审diff**；Editor反射路径不能代替移动端注册验收。
- 主界面按服务器16项SquareID/等级/封格绑定。表现只消费服务器有序事件，最终全量快照落地；隐藏/切页取消表现，恢复只GetState。回焦旧异步finally不能解锁新表现。
- 普通/指定骰/复活成本来自Cfg，库存由StorageMeta读；页面不自行扣发。HP=0仍活，只有HP<0显示复活。四阶段是已发数量0～4，不是四位bitmask；没有额外Claim请求。
- 魔骰展示服务器relatedIds顺序；原生UIItemReceive展示服务器终端Endow奖励。阶段/击杀/复活可弹奖励窗，普通投骰不每次强弹。现阶段奖励窗尚未运行/出图。
- 数值/配置owner为 **Codex B（01a20765-17a8）**。八表列名和引用仍以[M2协议v0.3](../M2_配置字段协议.md)为准，本轮没有加列。客户端读Cfg三种成本、Enabled、Monster与Piece模型DK、Square图标DK、Magic ID/Type；没有正式DK时保留原生占位。正式生产数值/奖励/Item/Content由B落表并在其WT导表。
- [31个文案占位Key](text-placeholders.json)尚未入翻译表。Magic与Skill各存在长/短fallback，正式i18n前应分开命名或确定统一短文案，不能直接双写同Key。题材A仍待用户确认；不得把fallback当多语言交付。

## 16格稿与冻结夹具的差异

以真实规则生成的预览JSON为准：测试BOSS21780020火抗/武抗50%，85最大HP、起始60。指定3点落Lv3火格，骰伤3，加火伤18减抗9，本次总伤12，HP60→48；下一次同样伤害后48→36。美术稿一次60→36且骰伤6只是示意，不能据此改程序或生产数值。配置线另定正式产出。

HP0仍存活；四段奖记录是累计已发数量。以上口径已进入真实UI判断。预览使用冻结测试夹具，不作为生产伤害/库存/奖励承诺。

## 共享Editor最小交接申请（未执行）

**当前入场状态：未连接Unity，协调冲突待leader澄清。** 收到15:02放行消息后，只读预检发现`CodexDispatch/drafts/20261125_异族_撤回Unity.md`（15:44:53）晚于放行文件（15:02:39），要求转盘先录屏；共享登记current_owner也为转盘01a20765-eaf0。本窗因此未调用桥、未生成临时资源，0主仓写入，无还原动作或截图可交。[冲突回执](editor-handoff-conflict.json)已报leader；等待确认新的有效入场时段，不按过期放行抢占，也不把该冲突解释为M3验收完成。

**11-25 14:56排队批复已收到：排在转盘R5之后，必须等leader单独发“放行”。** 范围获认可不等于开始授权；未收到放行前不连接/操作共享Unity。收到该排队消息时，推送/七问v0.4与Draft !6206已在上一条派单处理中交付；MR保持草稿和无自动合并，现将实际状态回报leader，不重建MR或合入。

本轮只读预检：C空闲4.437GiB、D空闲24.257GiB（空闲值会变，执行前重查），D盘独立Builder DLL **25,600字节（25KiB）**，只读入内存、不复制到主仓。共享临时目录当前不存在。预计仅导入**1个新prefab + prefab.meta + 新目录meta，共3个文件**，复用项目已有模板/图片/字体/模型依赖，**不新增导入贴图、模型或脚本**；C新增项目资产预算<1MiB，D盘图片/布局预算30MiB。Unity自身缓存/日志增量不作为固定值承诺，按实际余量监控。

leader硬阈值按**1.5GiB（1,610,612,736字节）**执行：生成/导入前、保存后及每个离屏状态前检查，低于阈值即停止并回报，不自行清盘。已写入待执行批处理，另校验当前Editor项目必须为C:/x3-project/client；这些只是离线脚本修改，未调用Unity。

已有可编译Builder和[待执行离屏批处理](preview_batch.cs.txt)。项目skill [ui-prefab-headless](D:/X3Worktrees/monster-monopoly-df-20261125/.agents/skills/ui-prefab-headless/SKILL.md:26)明确：**“禁止 CLI 直改 prefab YAML……一律走 Editor 脚本生成。”** 因此不以手写YAML或HTML重画替代原生prefab和截图。当前Unity由转盘使用，需leader安排空闲编辑模式并授权本次桥调用及下列临时资源。

允许动作申请：Bridge execute_code加载D盘独立Builder程序集（不是GameMainLogic），在共享Editor生成临时prefab、NewPreviewScene+WorldSpace Canvas离屏渲染，输出D盘。不开第二Unity，不Play，不写主仓.cs，不换项目DLL，不Refresh，不保存当前场景。若Editor忙/播放中直接停，不自动切状态。

| 处理 | 精确路径/范围 |
|---|---|
| 保留 | D盘功能WT源码、最终prefab/meta、全部M3证据和PNG；KB小型文档/回执 |
| 申请临时新增 | `C:\x3-project\client\Assets\_MonsterMonopolyPreview\M3_01a20dac_20261125.prefab`及其`.meta`；若不存在，仅新建该目录和对应目录`.meta` |
| 申请验证后删除 | 仅上述本轮新建prefab/meta；目录及目录meta仅在本轮创建、确认空且获批准时删除。已有文件一律拒绝覆盖，未获清理批准先保留 |
| 原生产物复制 | 将生成prefab/meta复制到D盘WT的`client/Assets/Res/UI/Prefab/MonsterMonopoly/UIActvMonsterMonopoly.prefab`，定向核引用、保存路径及绑定合同 |

估算：C盘临时资源<1MiB；D盘PNG/布局报告预算30MiB，先核余量。本轮检查共享临时目录不存在，真正执行前再查。批处理目前含主界面、指定骰、战斗、阶段、死亡、复活、重连、魔骰8态；**结算窗原生渲染仍需补齐，批处理尚未执行**。魔骰按夹具实际有序事件选中，不自行随机；无正式DK的图标隐藏，仅保原生按钮/文字占位。静态生成图只证明外观；实际Meta协议、失焦奖励窗、关闭重开、重连仍要在候选客户端运行验证，不能以静态图结案。

## 下一步

1. leader交回Editor后生成prefab，补原生结算/魔骰态，批量出图并逐页肉眼自验，与16格稿并排；发现问题在本WT修正后重新编译。
2. 官方扫描补移动端注册，核新增条目及无无关类型；候选版本检查绑定、真实奖励窗与页面焦点恢复。
3. 与B正式配置接线；保留Enabled=0的schema占位，不能误开测试行。M4/M5继续活动任务/榜/兑换/付费及真实资产、运行验收；Draft !6206已提前建立，M6验收后申请转Ready并交发布矩阵。17～25人天、12-09封包基线暂不改；Editor等待耗时单独列依赖。
