# 至尊 Demo 单文件残留引用与 Node stdin 参数误读

- 日期：2026-08-10
- 任务：构建并验证 X3 9 月至尊套装 Demo v3
- 现象：单文件构建器报告残留 1 个本地资源引用；随后 Node stdin 校验把 `-` 识别为 `process.argv[1]`，尝试读取 `C:\Users\linkang\-`。
- 根因：新增 Demo 中存在构建器未覆盖的本地引用写法；使用 `node - <path>` 时真实路径位于 `process.argv[2]`。
- 处理：定位残留引用并改成构建器可识别的格式；Node 校验改读 `process.argv[2]`，随后重跑构建与语法检查。
- 状态：open
