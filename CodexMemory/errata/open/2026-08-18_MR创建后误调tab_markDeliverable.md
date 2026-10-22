# MR创建后误调tab markDeliverable

- 日期：2026-08-18
- 现象：GitLab MR 创建完成后调用 mrTab.markDeliverable() 报方法不存在。
- 根因：把浏览器运行时暴露的交接能力当成当前 tab 绑定的可调用方法，未按实际绑定能力核实。
- 处理：以新 MR 页面 DOM 中 !1375、Open、AI审查进行中为完成证据；不再追加浏览器动作。
- 状态：已修正
