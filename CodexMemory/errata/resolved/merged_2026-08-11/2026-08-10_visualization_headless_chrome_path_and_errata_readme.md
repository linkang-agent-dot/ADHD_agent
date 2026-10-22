# 可视化截图校验误判 Chrome 与 Errata README 路径

- 日期：2026-08-10
- 任务：放大 9 月外显甘特图预览图并做本地渲染校验。
- 现象：按常见安装路径调用 Chrome headless 未生成截图；随后误读 `errata\open\README.md`，该文件实际位于 `errata\README.md`。
- 根因：未先检查浏览器可执行文件的真实路径；把 Errata README 错误假定在 `open` 子目录。
- 处理：改为先探测 Chrome/Edge 实际安装路径；Errata 格式统一读取 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 补充现象：同日第二次用固定 Edge profile 做 XL 预览截图时未生成文件，说明 headless 校验还需使用每次唯一的临时 profile，并保留 stderr 以定位启动失败，不能复用可能被锁定的 profile 目录。
- 状态：open
