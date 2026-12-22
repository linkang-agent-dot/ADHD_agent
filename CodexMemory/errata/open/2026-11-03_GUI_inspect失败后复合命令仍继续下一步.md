# GUI inspect失败后复合命令仍继续下一步

- 日期：2026-11-03
- 现象：接管R4 ledger新建后旧inspection被判stale，但同一PowerShell复合命令仍提交Builder请求。
- 根因：将依赖性的验收门禁与桥修改放在无exit断言的顺序shell行，门禁非0未中止。
- 处理：门禁与修改分成独立工具调用；先重跑本轮只读inspection并单独通过，再继续任何写入。Builder请求结果独立检查，不重放未知结果。
- 状态：已修正

- 再犯 2026-11-12：全局inspect虽通过但新partial和资源脚本未在精确targets内，补丁整笔被拒

- 再犯 2026-11-13：鱼篓选鱼inspection在03:40产生，03:48补独立manifest时填当前时刻，inspect误报stale evidence。

- 再犯 2026-11-22：worker自建ledger inspect通过但写CS报父线程无ledger；按父ID对既有manifest begin又拒绝

- 再犯 2026-11-26：复制旧inspection保留mtime导致本轮inspect判stale；复制popup helper时R与r变量不一致，运行前已查出

- 再犯 2026-12-04：同条 PowerShell 命令内解析现役 prefab 并只写 D 盘 JSON，PreToolUse 误判为改界面而拒绝。

- 再犯 2026-12-08：GUI inspect 尚未生成时，导出脚本内出现目标 C# 文件名导致 shell 只读检查被拦截
