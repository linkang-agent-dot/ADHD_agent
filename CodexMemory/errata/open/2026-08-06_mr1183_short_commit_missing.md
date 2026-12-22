# MR1183 测试预检：短 commit 本地不存在

- 时间：2026-08-06
- 场景：按 `D:\QA测试说明-MR1183.md` 核验 `b15fcc6e` 是否位于当前 X3 dev 分支。
- 错误：`git branch --contains b15fcc6e` 返回 `fatal: malformed object name b15fcc6e`，导致组合预检命令 exit 1。
- 原因：当前本地对象库未包含该短 SHA（可能尚未 fetch，或测试说明记录的是别处/旧对象的短 SHA）；不能把“对象不存在”直接等同于“MR 未合入”。
- 绕道：改查 GitLab MR !1183 的合并状态与 merge commit，并按标志性代码内容核验当前/远端 dev；组合查询允许单项无匹配而不吞掉其他证据。
- 防复发：验证外部说明中的 SHA 前先 `git cat-file -e <sha>^{commit}`；不存在时 fetch 目标远端并用 MR API + 内容特征双证据，不直接运行 `branch --contains`。

- 再犯（由 2026-08-06_start_process_redirect_parent_missing.md 合并，2026-08-11）
