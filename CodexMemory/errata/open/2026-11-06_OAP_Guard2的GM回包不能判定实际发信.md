# OAP Guard2的GM回包不能判定实际发信

- 日期：2026-11-06
- 现象：Guard2零累计发档模拟回包称邮件已发，探针据此暂停；实际日志是below threshold(blocked)且无发信。
- 根因：GMOapTopupDeliverSimulate仅以deliveredStages登记判发信，但消费端先登记阶段后检查Guard，Guard2拦下也会登记。
- 处理：改以服务端blocked/mail sent日志与资产/阶段水位判定，GM回包仅确认命令执行；定位源码并报leader，不改业务代码。
- 状态：已修正
