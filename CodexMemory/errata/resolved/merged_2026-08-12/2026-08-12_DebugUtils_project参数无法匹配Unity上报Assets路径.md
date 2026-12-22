# DebugUtils project参数无法匹配Unity上报Assets路径

- 日期：2026-08-12
- 任务：重置赛米拉和柳柳纪念卡等级
- 现象：client.py editors发现C:/x3-project/client/Assets端口21891，但--project C:\\x3-project\\client ping返回EditorNotFound；未执行状态修改
- 根因：Editor发现信息project_path指向Assets目录，client.py的project子串匹配未将工程根目录与Assets路径归一化
- 处理：当前仅一个Editor，改用发现结果中的明确端口--port 21891定向；以后优先复制editors返回路径子串或端口
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-19：client.py --project C:\\x3-project\\client ping 返回 EditorNotFound，但 discovered 已列出同一 Editor，project_path 为 C:/x3-project/client/Assets

- 再犯 2026-08-24：Unity 主窗口恢复正常后，client.py --project C:\\x3-project\\client ping 返回 EditorNotFound discovered=[]

- 再犯 2026-08-31：editor_reload.py stop 指定 C:\x3-project\client，工具发现的工程路径是 C:/x3-project/client/Assets，因字符串格式和层级不同返回 EditorNotFound。

- 再犯 2026-09-01：editors 返回 C:/x3-project/client/Assets，但 --project C:\x3-project\client 报 EditorNotFound。

- 再犯 2026-11-02：capabilities.py check --feature editor_mcp在_human_summary调用前KeyError title，client.py editors/ping实际正常。

- 再犯 2026-12-01：共享 Editor 原生域重载已完成，Coplay 欢迎帧和传输 Pong 可读，但只读代码及 EditorState 连续超时，DebugUtils 21891–21896 无监听。
