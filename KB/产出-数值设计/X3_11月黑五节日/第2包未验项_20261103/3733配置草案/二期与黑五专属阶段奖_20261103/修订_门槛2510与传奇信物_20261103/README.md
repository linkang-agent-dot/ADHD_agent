# !4996本轮修订：2/5/10与传奇信物1

当前提交 `117038934ccdf9c4b259a92d19a9b272d5a2f5f2`，向同一[WIP MR !4996](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4996)追加；不合入，远端交付状态最终以本目录delivery_receipt.json为准。

## 本轮业务决定

两期AO101049/101051 → FlashSale8210/8212：累计**2份蓝箱1、5份紫箱1、10份万能传奇信物52003×1**。第三档门槛保持10。低档罗盘仍12，其他九档内容、售价、限购、库存、白名单及Text原样。

数量A：原橙箱最低1000钻 / 指定1000钻每信物=1。数量B：1000钻 / 500钻每美元=$2 / 约$2每信物=1。建议1，两种口径同汇率等价，不是两个独立估值来源。混合包49.99/25仅近似旁证；不冒充剥离钻石/VIP后的净单品价，不把1000当全项目统一面值。

[完整对照及两口径建议](../二期货架与黑五阶段奖_对照.md)含所有九档、保留风险和本轮门槛代码结论。前版三箱的2480钻普通价总和已作废，本版最低口径1240钻、普通蓝紫价加同一信物锚1480钻。

## 新鲜验证

- 独立WT D:/X3Worktrees/bf-flashsale-p2-20261103，基于本功能前版99014dc51eb；本轮恰两张TSV五行，无增删行。[apply_plan.json](apply_plan.json)、[逐列与源码反查](static_verify.json)。其余四业务表全字节不变。
- `C:/Python314/python.exe -X utf8 ExportTable.py`，cwd为本人WT/gdconfig/Tools/table_exporter；本轮2026-11-03T19:44:43.797472+08:00至2026-11-03T19:47:36.531331+08:00，exit0、0错误、343警告（342未用proto import+1稀疏WT会所素材检查跳过）。[export_result.json](export_result.json) / [ExportTable.log](ExportTable.log)。会所资源未检查，不在本次范围。
- [导出bytes反查](exported_bytes_verify.json)：两期实际2/5/10、第三Reward真发52003×1、第一期钥匙25/500不变、二期罗盘12/250不变；六表源SHA和本次提交逐一对照，记录在commit_verify.json。
- [独立验收](independent_review.json)：本轮重新核15/15，无WIP准入blocker；原始回执另存，不沿用旧17/17。
- 官方converter原函数已接受2/5/10，拒绝重复/零门槛。源实现要求正值、严格递增、等长且≤31档；钻石档成功到账也计份，换场保留stage累计；9档每档1，10需跨场。客户端显示与可领判定读配置。本轮没有运行或代码改动。

源码快照为git show基线导出后文本保存，可能归一换行；原始git对象SHA在static_verify.json，不声称快照字节与对象相同。

## 接管边界

未Unity/Bridge/GM/本地服/iGame/Jenkins/真实支付/领奖防重/换场重登验证；运行版本阻塞#16仍暂停。Google Sheet未同步。四个hook安装副作用保留，不暂存不提交。MR必须保持WIP，禁止本轮合并。

前版12罗盘较等比例少4%、两个高价罗盘SKU供给增量、6级购买/7级航海消费仍保留；2/5比3/6更早可得，不把价值相同当成领取率或付费影响不变。

FINAL：本目录对照链接、apply_plan、static_verify、valuation_sources、export_result/原始日志、exported_bytes_verify及独立回执为本轮当前证据。修订前对照_历史.md仅归档，父目录旧导表/旧17项验收对应99014dc版本。业务仍WIP。

## 远端交付核验

PUSH-VERIFY ✅ 远端功能分支=本地117038934c；又经ls-remote核完整SHA一致、未推送提交0。API回读!4996 opened/WIP=true、target=dev_festival_11、sha=117038934ccdf9c4b259a92d19a9b272d5a2f5f2、merged_at=null。本次只追加同一WIP MR，未推主线、未合入。详见[交付回执](delivery_receipt.json)与[MR原始回读](MR_readback.json)。
