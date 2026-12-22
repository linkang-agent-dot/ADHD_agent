# PowerShell归档复制误用LiteralPath与通配符

- 日期：2026-08-12
- 任务：将柳柳运行时验收产物复制进ADHD Agent KB
- 现象：New-Item不支持-LiteralPath；Copy-Item -LiteralPath不会展开星号，导致目录创建和复制均失败
- 根因：混淆New-Item/Copy-Item的Path与LiteralPath语义
- 处理：New-Item使用-Path；源目录用Get-ChildItem -LiteralPath枚举后管道给Copy-Item
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-12：使用-LiteralPath指定*.bytes，PowerShell将星号视为文件名，复制失败。

- 再犯 2026-08-13：创建知识库归档目录时报参数不存在，后续复制未执行

- 再犯 2026-08-13：用 -LiteralPath temp_dev\Proto\* 复制生成物时提示路径不存在

- 再犯 2026-08-13：用 -LiteralPath *.bytes 复制 i18n 产物时报路径不存在，目标未更新

- 再犯 2026-08-20：用 Copy-Item -LiteralPath (Join-Path src '*') 覆盖 ProtoGen 时提示星号路径不存在，配置未复制

- 再犯 2026-08-24：局部LFS指针校验写成foreach( in)及Test-Path-LiteralPath，立即ParserError

- 再犯 2026-09-01：标题底板复制到主工程成功，但隔离worktree的MemorialCard资源目录不存在，第二次Copy-Item失败

- 再犯 2026-09-03：资源整理时对 MemorialCardUpgrade\Frost\* 和纪念卡 frame 使用 Copy-Item -LiteralPath，报 Cannot find path；其余目录已成功复制。

- 再犯 2026-11-26：隔离证据目录初次创建时 New-Item 不接受 -LiteralPath。
