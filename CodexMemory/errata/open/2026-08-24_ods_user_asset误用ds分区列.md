# ods_user_asset误用ds分区列

- 日期：2026-08-24
- 现象：Trino提示Column ds cannot be resolved
- 根因：沿用了其他表的ds分区习惯，未按已查schema使用ods_user_asset真实分区列
- 处理：先DESCRIBE复核，改用partition_date或真实列后查询
- 状态：已修正

- 再犯 2026-08-24：JOIN USING后SELECT d.activity报Column cannot be resolved

- 再犯 2026-08-31：生命周期查询在最终结果拼接时报 Column cannot be resolved。

- 再犯 2026-11-02：AI-44008只读补查把ods_user_login列写成appversion和udid，Trino报Column appversion cannot be resolved

- 再犯 2026-11-26：钓鱼实领归因查询 Column o.server_id cannot be resolved

- 再犯 2026-12-07：取 UI Tape 采集覆盖时聚合 server_id，Trino 回报 Column cannot be resolved。
