# 仅在 Edit Mode 把 Unity FastLoginPlayerID 置空未跨 Play 生效

- 日期：2026-12-04
- 现象：置空并 Save 后 Play 中旧 32693 再现，登录守卫拦住，没有发 GM
- 根因：预进入的 SetString 空值未在新 Play 阶段保留，客户端用偏好覆盖真实 SDK
- 处理：先退出并精确还原；后续以删除单键和跨阶段读回确认，不放松三方身份门槛
- 状态：open

- 再犯 2026-12-04：Edit 清空后 Play 读回旧偏好，Play 内删除后改弹首次登录确认，Bridge 此时可能重载断线
