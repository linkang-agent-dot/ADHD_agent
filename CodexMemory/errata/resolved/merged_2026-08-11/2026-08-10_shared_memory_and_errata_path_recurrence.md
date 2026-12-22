# 共享 memory 与 errata README 路径误判复发

- 日期：2026-08-10
- 任务：检索海妖皮肤、海兽皮肤与纪念卡既有方案
- 现象：组合检索带入不存在的 `C:\Users\linkang\.Codex\projects\C--Users-linkang\memory`，导致 `rg` 返回错误；随后又误读 `errata\open\README.md`，实际说明文件位于 `errata\README.md`。
- 根因：直接照抄会话入口里的逻辑路径，并重复凭印象猜测 errata 目录结构，没有先用 `Test-Path` / `rg --files` 解析本机真实路径；这两类路径漂移此前已有 resolved 记录，说明旧教训没有在执行前生效。
- 处理：共享项目 memory 改读本机现存的 `.claude\projects\C--Users-linkang\memory`；用 `rg --files C:\ADHD_agent\CodexMemory\errata` 定位真实 README。后续组合搜索前先逐个 `Test-Path`，errata 说明固定从 `errata\README.md` 读取。
- 状态：open（复发，待提升为执行前检查）

- 再犯 2026-11-19：Get-Content读取美术资产\真机验证\20261119_DarkWar_动态外显续取证\README.md报路径不存在
