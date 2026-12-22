# query_trino误用format参数

- 日期：2026-08-24
- 现象：调用query_trino.py时传入不存在的--format json，命令被argparse拒绝。
- 根因：未先按--help核验当前helper真实参数。
- 处理：改用--datasource与--sql，直接消费脚本标准输出JSON；后续调用前以--help为准。
- 状态：已修正

- 再犯 2026-11-01：只读查询3953时Trino报attribute2不能解析
