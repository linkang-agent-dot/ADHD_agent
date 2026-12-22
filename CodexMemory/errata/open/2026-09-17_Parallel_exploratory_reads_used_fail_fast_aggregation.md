# Parallel exploratory reads used fail-fast aggregation

- 日期：2026-09-17
- 现象：One blocked read suppressed several unrelated successful outputs in the same batch.
- 根因：I used Promise.all for independent exploratory commands despite a known zero/failure isolation rule.
- 处理：Use Promise.allSettled for independent reads so one nonzero result cannot hide the rest.
- 状态：已修正
