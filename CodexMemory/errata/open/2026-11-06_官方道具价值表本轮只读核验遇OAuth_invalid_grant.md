# 官方道具价值表本轮只读核验遇OAuth invalid_grant

- 日期：2026-11-06
- 现象：gws values get官方道具表返回401，Token expired or revoked，未取得实时值
- 根因：Google Workspace OAuth授权过期，不是X3配置缺失或SID查错
- 处理：保留401核验回执；候选估值明确沿用本案v1所用20261030官方快照和当前dev_festival钻价，不称实时价，不把未知项补零；配置仍等用户选定才改
- 状态：已修正

- 再犯 2026-11-24：读取团队翻译Google Sheet元数据返回401 invalid_grant，令牌已过期或撤销，未能云端同步。
