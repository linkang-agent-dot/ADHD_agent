# 黑五三项返工（WIP，未合入）

本案将629串组、漏付费订单计分与每日充值文案门槛合为一份配置变更，不改奖励、价格、积分档位或任务门槛。后续新WIP MR取代单项!5037；未授权合入或部署。

- 本人WT：`D:/X3Worktrees/bf-recharge-three-fixes-20261104`；分支`feature/bf-recharge-three-fixes-df11-20261104`。
- 基线df11：`3bd27a15b84586fdd7741768965abe9399be9457`；提交`21e8287f4ef1aeccc771f1bb3a28e838359e9440`。差异只有3张TSV、11行。
- [正式补审](配置补审/meta.json)：6活动415原文项，四片独立审查收口中；不将机检或台账完整性当业务/实机放行。

## 三项改动

| 问题 | 修法 | 不变项 |
|---|---|---|
| 钥匙/罗盘P1都用629、加载14任务 | 100652保留62901~10；100653改633，原62911~14迁63311~14，Task.ContentID/902.Parameter1同步633 | 门槛/Reward；100654~656仍630/631/632 |
| 五白名单漏12付款SKU | 确认2081001~5、208501~7均启用且有Price：106113→Chain920、108502→Chain859，按真实订单ID纯追加 | 原99项顺序与内容全部保留 |
| 新发现权益源包2081006同样漏计 | 同106113.ActivityBoundPacks=2081006，IsOn1、Price111=$19.99；按用户所有节日付费包计累充规则一并追加 | 不增加新包、不改包价或权益；只修名单 |
| 103912说任意包但实际≥$4.99 | 源ActvDesc及TXT_ActvOnline_ActvDesc_103912独立key的16语同步为每日任意$4.99及以上价位礼包 | Task119.Type901/Count1/Parameter1=105，PackPrice105.Dollar499、Reward67121均不变 |

所以五名单99→112：原12项加2081006共13项，零删除/零重复。2081005为持权益120才选用的全购价；不是永远同时展示两个全购包。Pack注释“待开发”不作执行依据，客户端/服务端已调用GiftUtils.ResolveBuyAllPackID实现条件分支。

来源：8ab8bd71020在10-16先给钥匙629；331337582f3在10-19克隆罗盘P1复用629首次串组。万圣624与625~628原本独立，黑五其他三期630~632正常；8914(!4985)/f771(!4996)对两AO仅动白名单，不是引入源。详见[前次源提交调查](../累充629拆组返工_20261104/origin_history.json)。新Task组633与其他类型ActvScore633属于独立命名空间。

## 证据

- [13个付款SKU售卖路径](追加13SKU_销售路径确认.json)、[条件全购执行代码](combo_sale_code_evidence.json)。这是启用的黑五销售配置证据；实际部署日期/服实例未查，不把IsOn1当已部署。12项没有不在表/禁用/非付费项，2081005注明权益条件。
- [实际bytes反查](final_bytes_recheck.json)：84项通过；5组互斥、112包与原99+13精确相等、13订单各映射5个独立902键，16语言bytes逐一等于目标文案，Task119门槛不变。ActvDesc为CfgProtoTextEx按ID生成key的属性，不是ActvOnline protobuf标量字段。
- [完整导表](export_receipt.json)：本人WT官方`python -X utf8 ExportTable.py` exit0，三签名齐，344 warning（342未用proto导入、2稀疏WT美术检查跳过），无Exception/Traceback。输入SHA与最终Git提交一致；前一轮111项的日志标before_extra2081006，仅作过程证据。
- [字段零夹带](preservation_proof.json)、[数值表未改](numeric_tables_unchanged.json)。Reward、Task119、TaskType、Pack、Price、宿主Schedule均逐字节未变。
- [独立i18n守门](independent_i18n_guard.json)：10/10，源码SHA匹配最终提交；官方leak审计1行，EN/CJK/EMPTY/ZH_RAW均0。未运行旧xlsx全表扫描/写过时季度GSheet，避免扩大WIP修改范围。
- [EndTime只读核查](P1至P3罗盘最终EndTime_只读.md)：子活动继承宿主EndTime；P1~P3不回收1057，P4宿主102818为最终消费/回收边界。计划最后业务日12-03，实际秒级Unix EndTime及回收/补发先后未核；本单不改。
- [原47行未核与5条历史继承](历史未核47与历史继承5_非阻塞.md)：完整原文将附MR描述，源为旧3bd的439行台账；5条与47行重叠，不是52个独立BUG。按本次指令明确不阻塞本WIP，也不伪造已经验证。

真实入口、支付、领奖到账、部署时窗和既有实例迁移未验；未连接Unity/主仓工作区/iGame/Jenkins。不将共享价值人数情景写成实际发放或生产ROI。核查过程及机器收据均留本目录，原单项MR证据不改写成主线已生效。
