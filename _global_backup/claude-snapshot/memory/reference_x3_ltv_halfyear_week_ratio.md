---
name: reference_x3_ltv_halfyear_week_ratio
description: 「半年周比」用户口径=LTV180÷LTV7（按注册cohort）；Datain X3(1090) 现成指标ID与查法、读数陷阱
metadata:
  node_type: memory
  type: reference
  originSessionId: fece6937-c7c9-4537-8cf3-bad1066ab6a6
  modified: 2026-10-14T06:40:17.800Z
---

用户说「半年周比」= **LTV180 ÷ LTV7**（2026-10-14 用户确认，KB 里原本没有定义）。

Datain 查法（game=1090，默认 open_udid，dimensions=report_month）：
- LTV `60d4299bb75b54435c622600` 加 `_7d` / `_180d`
- 比7日LTV倍数 `64758eda7772e34003ac60fd_180d` = 直接给倍数
- 累计付费额半年比 `65fba51c4c77736a2c0b60d0_7d` = 倍数的倒数（7日÷半年）
- **预测半年周比** `61764d8f1e949b1d542e6818_0n`（只有 _0n 有值，_7d 返回 0；需 `--fullDayLimit 0`）+ 预测6个月收入 `60efc9ddb021ca71a727c284_0n`。用**分成后**付费额算（分母≈原价 7 日付费额×0.74），满 180 天的月份等于实际倍数，没满的月份是模型预测值。2026-10-14 读数：2026-04 到 09 注册月依次 4.8/5.5/6.6/7.3/7.3/8.7，加权 6.7x
- 汇总多月必须用付费额加权（Σpay180÷Σpay7），别对月倍数做简单平均

**Why:** 2026-10-14 首次查，2025-10~2026-03 加权 4.2x，近3月 4.6x；2026-03 单月 5.66x。
**How to apply:**
- 只有满 180 天的注册月才有值（今天往前推约 6 个月才是最新可用月）
- 倍数高常常是因为 LTV7 低（导量大、首周付得少），不代表用户质量好，必须同时报 LTV180 绝对值

关联 [[reference_ai_to_sql]] [[reference_x3_datain_asset_query]]
