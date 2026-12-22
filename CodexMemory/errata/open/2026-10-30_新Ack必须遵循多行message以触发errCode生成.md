# 新Ack必须遵循多行message以触发errCode生成

- 日期：2026-10-30
- 现象：SlotMachineDailyInfoAck生成后缺IResponse.errCode，客户端编译CS0535
- 根因：官方TokenExtensions正则按message Ack开头行注入1004字段，单行message使注入落在message外
- 处理：源proto改仓内多行message格式，官方ProtogenCli重生，两端编译exit0；不手改生成C#
- 状态：已修正
