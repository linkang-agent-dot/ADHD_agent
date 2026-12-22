# Unity进入Play早期窗口标题未busy但调试端口尚未恢复

- 日期：2026-08-27
- 现象：设置isPlaying后窗口短暂显示GameBoot，8秒后client.py仍WinError10061
- 根因：Play Mode切换早期标题不能单独作为端点就绪信号，EditorDebugMCP尚在域重载
- 处理：进入Play后必须以进程标题稳定且ping连续成功为联合条件，不在固定秒数后直接eval
- 状态：已修正

- 再犯 2026-11-20：依次查询UILogin.cs及GameBoot/GameState目录不存在
