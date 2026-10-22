# Trino USING后继续引用左表别名

- 日期：2026-08-24
- 现象：per_server CTE 使用 USING(activity,server_id) 后继续 SELECT c.activity，Trino 报列无法解析。
- 根因：USING 会合并同名键，当前 Trino 解析器不保留该键的表限定引用。
- 处理：多表汇总改用显式 ON 连接，保留 c.activity/c.server_id 作为主键输出。
- 状态：已修正
