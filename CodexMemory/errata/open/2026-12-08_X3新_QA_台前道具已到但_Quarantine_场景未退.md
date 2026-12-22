# X3新 QA 台前道具已到但 Quarantine 场景未退

- 日期：2026-12-08
- 现象：R2 本地共享 Unity 全新账号第一次登录，250 个星骰/雪骰均已到账但 UIMain 为 null，等待超时
- 根因：GM 发骰时仍在换场景，初次调用只在当时 scene 已等于 QuarantineGame 时执行跳过，晚进入隔离玩法会漏执行
- 处理：同一已校验 UID 不再发道具，在实际场景为 QuarantineGame 时经桥执行原有 quarantineskipall 后 resume
- 状态：已修正

- 再犯 2026-12-08：活动配置和资源已下发，但 HUD 激活且对话未创建时，验收准备误超时
