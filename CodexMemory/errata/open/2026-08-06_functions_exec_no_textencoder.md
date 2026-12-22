# functions.exec V8 isolate 不提供 TextEncoder

- 日期：2026-08-06
- 任务：用 Base64 安全传递 RuleTips40001 的 Unicode 多语言文本
- 现象：在 `functions.exec` JavaScript 中调用 `new TextEncoder()` 立即报 `ReferenceError: TextEncoder is not defined`，尚未调用 shell、未写文件。
- 根因：该 V8 isolate 虽支持常规 JS，但未暴露 Web API `TextEncoder`，不能按浏览器/Node 环境假设。
- 处理：改用纯 JavaScript UTF-8 编码函数（按 code point 生成 UTF-8 bytes 后 `btoa`），或让 PowerShell 从 JSON/字符数组构造；写入前仍先 dry-run。
- 状态：open
# 复发记录

- 2026-08-06：马戏节 dev 文案定向校验脚本再次误用了 `TextEncoder`，在执行 shell 前即失败；后续统一改用 `btoa(unescape(encodeURIComponent(text)))` 兼容编码。
- 同次绕道确认该 isolate 也没有 `btoa`；可靠做法改为 `encodeURIComponent`，再由 PowerShell `[Uri]::UnescapeDataString()` 还原 UTF-8 脚本。

- 再犯 2026-08-13：为动态构造apply_patch锚点调用atob解Base64时报ReferenceError

- 再犯 2026-08-26：Promise.allSettled 结果保存为 results，输出循环误写 checks，触发 ReferenceError 丢失工具输出。

- 再犯 2026-08-27：新的 functions.exec 调用引用上一调用中的 JavaScript client 常量，触发 ReferenceError，实际子命令均未执行

- 再犯 2026-08-31：浏览器外的福利目标试算报 used is not defined

- 再犯 2026-08-31：尝试在 functions.exec 中用 atob 解码 PowerShell 输出的 Base64 行文本，运行时 ReferenceError

- 再犯 2026-09-01：读取冲突文档时把工具结果赋给未声明变量 GetContent，JS isolate 报 ReferenceError

- 再犯 2026-11-06：阿米娜对比HTML用NEW/FACE等短串替换，匹配已嵌入base64导致图片损坏和文件膨胀至60MB

- 再犯 2026-11-19：下载调用的JavaScript缺少闭合括号而未执行

- 再犯 2026-11-20：给协作消息计算UTF8长度时TextEncoder未定义，尚未调用发信工具即中断

- 再犯 2026-12-07：解析报告的并行只读工具请求在 JS 解析阶段中断
