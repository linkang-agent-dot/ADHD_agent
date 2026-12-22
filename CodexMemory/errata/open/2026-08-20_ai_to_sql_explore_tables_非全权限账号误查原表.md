# ai-to-sql explore_tables 非全权限账号误查原表

- 日期：2026-08-20
- 现象：对 dl.server_login_info 与 ods.user_login 执行 explore_tables.py 时，脚本 DESCRIBE iceberg 原表并返回 Access Denied。
- 根因：当前 Datain 账号 full_access=false，仅有 v1090 视图权限；explore_tables.py 未把输入转换为 v1090 视图。
- 处理：改用 query_trino.py 对 v1090.dl_server_login_info 与 v1090.ods_user_login 执行 DESCRIBE/抽样，后续 SQL 只引用 v1090 视图。
- 状态：已修正

- 再犯 2026-08-21：explore_tables.py传ods.user_asset等原表，在full_access=false时被Trino拒绝DESCRIBE原表

- 再犯 2026-08-24：search_tables误传不存在的datasource参数；explore_tables对非全权限用户查询原始ods/dim表被拒绝

- 再犯 2026-08-24：传v1090视图后工具自动拼成hive.v1090并报schema不存在

- 再犯 2026-08-28：explore_tables.py --datasource TRINO_HF 对 v1090.ods_user_activity 等自动生成 DESCRIBE hive.v1090.*，报 Schema v1090 does not exist
