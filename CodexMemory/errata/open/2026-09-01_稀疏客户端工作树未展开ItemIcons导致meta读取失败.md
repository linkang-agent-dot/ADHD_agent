# 稀疏客户端工作树未展开ItemIcons导致meta读取失败

- 日期：2026-09-01
- 现象：在柳柳客户端稀疏worktree读取现役周年头衔icon meta时报Cannot find path
- 根因：目标ItemIcons目录未包含在sparse-checkout视图，提交/主仓存在不等于工作树已展开
- 处理：从完整客户端读取现役meta，并在集成前用sparse-checkout add显式展开目标目录
- 状态：已修正

- 再犯 2026-09-01：向周年主城两个稀疏worktree复制ItemIcons PNG时目标目录不存在，Copy-Item失败
