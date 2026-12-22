# 新 GameBoot UUID 仍被 FastLoginPlayerID 替换为旧角色

- 日期：2026-12-04
- 现象：R4-Live 新 UUID 后进入 3080，但客户端实际是 32693，过窄的空集卡校验未排除旧号并执行了初始化 GM
- 根因：ClientBoot.CreateLoginReq 在非 Gold 读共享 PlayerPrefs 的 FastLoginPlayerID，覆盖 SDK 已解析的新角色。新号不能只凭空 Meta
- 处理：执行任何测试 GM 前只读验该偏好与当前账号归属，并从服务端比对本轮实际建号和登录 PlayerID；未获许可不变更共享偏好
- 状态：已修正
