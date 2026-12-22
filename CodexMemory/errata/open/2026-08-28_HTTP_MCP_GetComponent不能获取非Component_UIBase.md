# HTTP MCP GetComponent不能获取非Component UIBase

- 日期：2026-08-28
- 现象：对UIActvVoyage根GameObject调用GetComponent(System.Type=UI.UIActvVoyage)返回requires derives from MonoBehaviour or Component
- 根因：X3 UIBase不是Unity Component，界面实例由WndMgr管理，不能按MonoBehaviour从GameObject获取
- 处理：改从WndMgr实例容器或窄口径Editor探针取得UIBase并调用业务处理器
- 状态：已修正

- 再犯 2026-08-28：对WndMgr返回的UIBase读取gameObject导致编译失败

- 再犯 2026-10-29：WndMgr.Get 成功但直接读 State/GameObject 编译失败，成员不可访问
