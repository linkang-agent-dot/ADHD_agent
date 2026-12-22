# EditorMCP 反射 GetMeta 重载误选

- 时间：2026-08-12
- 场景：本地服通过 EditorDebugMCP 正式 GM 链路给玩家加纪念卡
- 现象：`G.Player.GetMeta("BasicMeta")` 被错误解析，后续 UID/SendGmCmd 落在 ClientPlayer 上并报 MissingMember/MissingMethod。
- 影响：请求在客户端反射层失败，服务端未收到，未产生道具变更。
- 原因：GetMeta 存在泛型/字符串重载，表达式调用未显式声明参数类型。
- 绕道：使用 `/invoke` 的 steps JSON，为 GetMeta/GetComponent 明确传 `argTypes=[System.String]`，再调用 BasicMeta.SendGmCmd。
- 防复发：有重载的反射方法禁用简写 eval，必须先 describe 并提供 argTypes。
