# 纪念卡 HTML 清理时复合 rg 引号与 errata 路径错误

- 日期：2026-08-10
- 任务：梳理并精简纪念卡升级 Demo HTML
- 现象：首个 PowerShell 盘点命令因嵌套双引号解析失败；随后误读 `errata\open\README.md`，实际说明文件在 `errata\README.md`；改用 Python 输出源码时又被 Windows GBK 控制台中的纸牌 emoji 打断。
- 根因：把复杂正则与 PowerShell 双引号混在一个复合命令中，沿用错误的 README 子目录假设，且未在含 emoji 的 Python 输出前把 stdout 设为 UTF-8。
- 处理：改用分离命令和单引号正则；README 固定读取 `C:\ADHD_agent\CodexMemory\errata\README.md`；Python 文本探针先执行 `sys.stdout.reconfigure(encoding='utf-8')`。
- 后续工具错误：一次性清理多条压缩 CSS 的大补丁因长行上下文不完全一致而校验失败；改为按短而唯一的 DOM/JS 片段逐步补丁，CSS 采用局部追加覆盖后再做机械格式化清理。
- 回归工具错误：在 `C:\Users\linkang` 直接 `require('playwright')` 失败，因为该工作目录没有 Playwright Node 模块；后续先定位既有安装或使用项目既有浏览器测试入口，不假定全局可用。
- 验收调度错误：以 full-history fork 显式指定 `task-checker` 类型被运行时拒绝；改用 `fork_turns="none"` 并在任务消息里提供完整验收上下文。
- 状态：open
