# Unity recompile重载期返回空HTTP响应

- 日期：2026-08-12
- 任务：编译验证通用纪念卡重置GM
- 现象：client.py recompile触发domain reload后，http_post读取空body导致JSONDecodeError；不能据此判断编译成败
- 根因：Unity重编译会重载EditorDebugMCP所在domain，请求连接可能在JSON响应写回前被中断
- 处理：等待21891恢复后查Editor.log编译错误，并检查GameMainLogic.dll包含新增类型/方法字符串；不把client异常当业务编译失败
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-14：EnterPlaymode后立即读取isPlaying，client.py因空body触发JSONDecodeError。

- 再犯 2026-08-27：Unity标题为Reloading Domain时client.py ping收到空响应并抛JSONDecodeError
