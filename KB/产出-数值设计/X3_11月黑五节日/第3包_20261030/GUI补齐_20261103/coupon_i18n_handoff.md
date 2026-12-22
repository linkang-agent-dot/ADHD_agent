# 多倍券界面文本：本地新增交接（2026-11-03）

受众最关心：中文界面不出现裸英文fallback，16语言完整，交易语义不误导玩家。

仅在WT `feature/bf-week3-mech-20261030` 两表末尾各新增23条；未改其他行、源码、业务规则或生产。`LocalLanguage__配置.tsv` 是中文源，`Text__Text.tsv` 目标状态均AI。

语言顺序：CN/EN/SP/FR/ID/DE/KR/ZH/RU/UA/JP/IT/PL/PO/TR/TH，共368单元格非空。23×16占位符检查全部通过，两表目标key各唯一，Local中文与Text中文一致。完整译文= `coupon_i18n_translations.json`。

交易语义：Held=`持有：{0}`（不是“可用”）；NoCoupon=`不用券购买`（继续购买）；确认中关闭不会发起付款，也不取消待处理预约；尚未发起付款不写成支付成功，更不把SDK结果写成发货。没有新增业务白名单或启用券规则。

原字节前缀机械校验：

|表|保留前缀字节|前缀SHA256|最终SHA256|
|---|---:|---|---|
|LocalLanguage__配置.tsv|363206|e791ef71270e9649ff0d96563b5fb018ac4bd271aebf78f3dc61de63a217cd0d|0734cd51c12f8e47eb34c106695da4c5d001389792e0833fbc5d9c5cc80af179|
|Text__Text.tsv|60387367|8767863f5d0fe024b5e02bb0f08ee495e39398462048244d4a96692f3b008bc6|706cf3725da230daf4694f0fbd3e80a26b219e382ffd4b0d90dc4ffde06d9bef|

复核命令（只读，可再次执行）：

```powershell
python 'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\第3包_20261030\GUI补齐_20261103\coupon_i18n_verify.py'
python 'C:\Users\linkang\.claude\skills\x3-translation-automatic\scripts\i18n_leak_audit.py' --tsv 'C:\x3p-wt-bf-week3-mech-20261030\gdconfig\tsv\i18n\Text__Text.tsv' --prefix Text_GiftCoupon_
```

追加命令为同目录`coupon_i18n_append.py --apply`，已执行；禁止重复追加（脚本发现现存目标key会拒绝）。该脚本只二进制append，不用csv.writer重写表。源UIGiftCouponSelect.cs里的23条Text_GiftCoupon key已与输入清单完全对齐，原复合key字节未改变。

审计：`coupon_i18n_audit.json`含368项逐语言占位符结果及两表前缀/全表SHA；`coupon_i18n_before_manifest.json`保留原大小/原SHA；`coupon_i18n_leak_audit.txt`保留定向泄漏命令及观测exit0，EN/CJK/EMPTY/ZH_RAW全部0。

**状态：仅本地新增，未commit、未导表、未Jenkins/Unity验证；共享翻译库待同步，未授权外写，未按旧2025Q4自动写远端。** 主对话下一步：统一执行官方导表并验证16语导出、编译、界面长文案/按钮适配后再提交。游戏内实际加载与视觉效果尚未验收，AI译文仍可由语言负责人润色。

独立复核修正：新增Text行严格19列（按表头），LocalLanguage11列；仅裁本轮23行的尾空列，原前缀仍逐字保留。校验器现强制新增行宽等于表头，防复发。
