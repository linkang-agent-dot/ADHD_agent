# 本地导表后误猜 Text.bytes 位于 ProtoGen 根目录

- 日期：2026-08-12
- 任务：将纪念卡 85 新道具配置导入本地 3080
- 现象：复制 `temp_dev/ProtoGen/Text.bytes` 时报路径不存在；同批 `Item.bytes` 已正确复制。
- 根因：把多语言产物误认为单个根目录 `Text.bytes`，实际是 `ProtoGen/i18n/<语言>.bytes`。
- 处理：本次新增道具识别只依赖 `Item.bytes`，服务端热重载后已成功；后续需要本地更新文本时复制 `temp_dev/ProtoGen/i18n/*`，不再猜根路径。
- 状态：open

- 再犯 2026-08-18：从temp_dev\ProtoGen\i18n按*.bytes复制到客户端时共复制17份，额外带入了客户端原本不存在的optional.bytes。

- 再犯 2026-11-09：误读已禁用旧gdconfig路径、导表ProtoGen层级遗漏、bytes和str后缀比较、漏五字目录拼写、i18n返回tuple误当显式引用串
