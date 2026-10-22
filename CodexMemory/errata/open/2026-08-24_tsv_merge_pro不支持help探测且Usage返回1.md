# tsv_merge_pro不支持help探测且Usage返回1

- 日期：2026-08-24
- 现象：为核对官方冲突工具是否有apply模式执行python scripts\\tsv_merge_pro.py --help，脚本只打印位置参数Usage并exit 1
- 根因：tsv_merge_pro是Git merge driver，不是argparse CLI，仅支持五个位置参数或--clear-pending
- 处理：按Usage确认没有apply模式，后续不再传--help；用已读源码/文档接口
- 状态：已修正
