# X3 LocalLanguage TSV 路径假定错误

- 日期：2026-08-11
- 场景：为纪念卡升级按钮补 i18n 键。
- 错误：按旧记忆读取 `tsv/LocalLanguage__配置.tsv`，实际文件位于 `tsv/i18n/LocalLanguage__配置.tsv`。
- 影响：一次只读命令报错，未修改配置。
- 教训：X3 TSV 路径先用 `rg --files tsv | rg '<表名>'` 定位，不能凭表名猜目录。

- 再犯（由 2026-08-11_x3_ui_auto_file_path_assumed_wrong.md 合并，2026-08-11）
