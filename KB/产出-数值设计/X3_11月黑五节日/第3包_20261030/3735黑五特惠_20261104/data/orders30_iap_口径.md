# 近 30 天礼包订单（常驻高频礼包基准用）
- 表：`v1090.ods_user_order`（TRINO_HF），`pay_status=1`，`partition_date BETWEEN '2026-10-05' AND '2026-11-03'`（30 天，订单表 T+1，11-04 当日未含）。
- 范围：全服；未剔内部号（订单表无内部号标记；内部/测试号多为 buy_gift 无订单，不进本表）。
- 指标：orders=订单数，buyers=distinct user_id，rev=sum(pay_price)（统一收入写法），p50=单价中位。
- 结果：2097 个 iap_id，95,754 单，$1,404,382。
- SQL：`SELECT iap_id, count(*) orders, count(DISTINCT user_id) buyers, round(sum(pay_price),2) rev, approx_percentile(pay_price,0.5) p50 FROM v1090.ods_user_order WHERE pay_status=1 AND partition_date BETWEEN '2026-10-05' AND '2026-11-03' GROUP BY iap_id`
- 工具：`KB\方法论\tools\trino_q.py --limit 10000 --json`（默认 100 行会截断）。
