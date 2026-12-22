# PowerShell 进程/端口不存在检查被外层判为失败

- 时间：2026-08-06
- 场景：停止 MR 临时 GameServer 后确认进程与 26080 监听均已消失。
- 现象：命令无输出但 shell 返回 exit 1，看起来像停止失败；复查实际是目标进程和监听都已不存在。
- 原因：把“查询无结果”直接作为命令末尾状态，外层将其解释为失败。
- 修正：状态检查末尾显式输出布尔结果或 `exit 0`，区分“目标已不存在”与真正的命令异常。
- 教训：对预期为空的进程/端口查询，不要把空查询命令留作脚本最后一条。

- 再犯（由 2026-08-10_l1_ux_reference_probe_exit1.md 合并，2026-08-11）

- 再犯 2026-08-13：已成功输出 gen_batch.py 片段，但末尾 verify_prefab.py 的 GridLayoutGroup rg 零匹配使整条 shell 判失败

- 再犯 2026-08-17：组合读取DisplayKey和prefab路径时，rg零匹配使整条shell exit1

- 再犯 2026-08-18：第一个skills根无client.py匹配导致工具调用exit1，后续两个有效根未执行

- 再犯 2026-08-19：同一 PowerShell 检查中 MapService started 尚未命中，rg exit1 使整条服务验证显示 exit1

- 再犯 2026-11-17：viewer-logcat路径引号外紧跟星号导致rg报文件名不存在和语法错误

- 再犯 2026-11-20：用未核验的UUID后缀读取其他渲染窗口报告，文件不存在，PowerShell返回exit1。
