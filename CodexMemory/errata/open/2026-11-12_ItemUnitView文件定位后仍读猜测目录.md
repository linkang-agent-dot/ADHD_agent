# ItemUnitView文件定位后仍读猜测目录

- 日期：2026-11-12
- 现象：rg已列UI/ItemUnit/ItemUnitView.cs但后续命令仍查UI/Common位置报不存在
- 根因：依赖性的文件定位与消费同批写死旧路径
- 处理：拆成两次工具调用读取刚获得的UI/ItemUnit真实路径
- 状态：已修正
