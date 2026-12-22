# Unity Timeline无限外推值需在严格JSON交付时规范化

- 日期：2026-11-18
- 现象：LA aura原6根解析成功，但原Timeline m_PostExtrapolationTime=inf，严格JSON落盘失败。
- 根因：交付规范化函数只处理大PathID，遗漏已知Unity非有限float语义。
- 处理：保留原原件SHA和值语义，交付JSON将Infinity/-Infinity/NaN规范为明确字符串；不改原bundle或Timeline。
- 状态：已修正

- 再犯 2026-11-20：V29两普通Timeline原根在ManagedDirector At(null)提前失败，实际请求没有原管理器配置
