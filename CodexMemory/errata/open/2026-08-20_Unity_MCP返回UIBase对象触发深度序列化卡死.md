# Unity MCP返回UIBase对象触发深度序列化卡死

- 日期：2026-08-20
- 现象：WndMgr.GetByTypeName(UIHeroInfo)已找到窗口，但MCP请求不返回且Unity Responding=False
- 根因：UIBase不是UnityEngine.Object引用封装，返回值被JSON递归序列化整个UI对象图，主线程持续占用
- 处理：禁止让MCP返回UIBase；用void GMHandler完成窗口操作，或只返回基础类型
- 状态：已修正

- 再犯 2026-08-21：GetByTypeName(UIHeroInfo) 直接返回整对象时请求超时，后续 ping 和字段请求也被单线程队列堵住

- 再犯 2026-08-31：从 UI.WndMgr.GetByTypeName 链到 UIPlayerSkin.OnSkinItemClicked 时，HTTP 响应体为空，client.py JSONDecodeError。
