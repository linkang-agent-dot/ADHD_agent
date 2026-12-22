# D盘逻辑媒体目录仍经junction写到C盘

- 日期：2026-11-20
- 现象：修正独立D目录时，仅允许未上传binary重绑，遗漏同批未上传JSON，绑定时触发Published media URLs are immutable并阻止构建。
- 根因：首次修复只覆盖二进制路径，未列齐同批JSON元数据路由。
- 处理：按诊断JSON确认61条冲突全部未上传，补齐pending meta的精确前缀迁移；已上传记录仍禁止更改，最终逐条对照冻结账本和已发布manifest。
- 状态：已修正
