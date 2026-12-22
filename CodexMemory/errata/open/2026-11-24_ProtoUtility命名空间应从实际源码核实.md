# ProtoUtility命名空间应从实际源码核实

- 日期：2026-11-24
- 现象：本地可靠消息夹具TFW.ProtoUtility编译CS0234，尚未投递付款
- 根因：按常见工具类命名猜FQN，实际位于GameCommon
- 处理：读现役Common/Utils/ProtoUtility.cs，使用GameCommon.ProtoUtility.BytesToMsg解冻真实purchaseExtra并验证roundtrip，再投递唯一QA订单
- 状态：已修正
