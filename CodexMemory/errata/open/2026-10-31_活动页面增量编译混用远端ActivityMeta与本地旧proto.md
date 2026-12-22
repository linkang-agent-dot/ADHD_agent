# 活动页面增量编译混用远端ActivityMeta与本地旧proto

- 日期：2026-10-31
- 现象：编译本次87页签旁路时，出现UnionRecharge和FlashSale的9个无关成员缺失。
- 根因：隔离分支ActivityMeta来自远端基线，当前Editor的rsp与proto/partial仍是本机版本；混用整个文件产生无关接口不匹配。
- 处理：只把本次精确旁路叠加在当前Editor ActivityMeta的隔离副本编译，并记录两侧源SHA、overlay文件与guard原文；不声称远端分支全量构建，不改无关协议。
- 状态：已修正
