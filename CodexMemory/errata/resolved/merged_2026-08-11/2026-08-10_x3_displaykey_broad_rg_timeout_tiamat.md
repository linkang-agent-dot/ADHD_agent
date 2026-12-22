# X3 DisplayKey 全 Assets 内容搜索再次超时

- 日期：2026-08-10
- 任务：落地提亚马特紫黑海盗皮肤视频并追注册链
- 现象：对整个 `client\Assets` 搜索多个 siren DK 字符串超过 30 秒超时；随后一次多文件 `rg` 因首个文件无匹配返回 exit 1，被工具包装为失败。
- 根因：未先定位 DisplayKey 的权威资产文件，搜索范围过宽；同时把 ripgrep 的“无匹配”退出码当成异常。
- 处理：先用 `rg --files` 定位 `Display_Video.asset` / `Path_Video.asset`，再逐文件搜索 `siren`，成功追到编辑源、运行时路径表和配置引用。以后 DK 链固定按这三个文件定向查。
- 状态：open

- 再犯 2026-08-17：为查两个 GUID 对 client/Assets 做全文 rg，耗时 25.8 秒

- 再犯 2026-09-01：为核验 6 个新 meta GUID 唯一性，对 client/Assets 运行了 6 次 rg 内容扫描，命令超过 30 秒仍未完成。
