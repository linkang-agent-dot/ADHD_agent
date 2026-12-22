# 共享UnityTCP execute超时但HTTP桥可用

- 日期：2026-11-20
- 现象：6401 execute_code请求等待45秒无回包，HTTP21891 isPlaying与isCompiling读取均正常
- 根因：当前Coplay execute通道未响应，不能把ping/HTTP可用当所有桥命令可用
- 处理：停止重试TCP execute，改查DebugUtils HTTP现有C#执行能力；无主仓写入发生
- 状态：已修正
