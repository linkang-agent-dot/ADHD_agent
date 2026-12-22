# 同一补丁重复UpdateFile被验证器拒绝

- 日期：2026-11-25
- 现象：M4修正同一Progress.cs时在一份apply_patch中出现两段UpdateFile同路径，工具拒绝且未改文件
- 根因：未合并同一文件hunks
- 处理：合并为一次UpdateFile下按原行顺序放两个hunk，重读当前源后成功应用；未绕过校验器
- 状态：已修正
