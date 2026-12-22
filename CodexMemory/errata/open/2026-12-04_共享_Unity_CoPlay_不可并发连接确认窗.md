# 共享 Unity CoPlay 不可并发连接确认窗

- 日期：2026-12-04
- 现象：单连接轮询 QA 时追加探针，新增连接提前断开，原会话随后 WinError 10053；GameBoot 和偏好已及时恢复。
- 根因：当前 CoPlay transport 不能可靠容纳并发会话；间接枚举 UIRoot 子节点也不等于原生 WndMgr 界面 active 状态。
- 处理：后续只维持一个 CoPlay 会话，读取 WndMgr Active，只有只读轮询失败时串行重连，不再另开探针。
- 状态：已修正
