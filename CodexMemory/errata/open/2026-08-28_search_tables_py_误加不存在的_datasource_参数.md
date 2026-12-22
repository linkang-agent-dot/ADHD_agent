# search_tables.py 误加不存在的 datasource 参数

- 日期：2026-08-28
- 现象：已读 ai-to-sql SKILL 仍调用 search_tables.py --datasource TRINO_HF，argparse 报 unrecognized arguments
- 根因：把 query_trino/explore_tables 的 datasource 参数机械套到 search_tables；该脚本接口仅有 --keyword
- 处理：立即改按 SKILL 参数块仅传 --keyword；后续任何 CLI 调用逐项对照各自参数，不跨脚本类推
- 状态：已修正
