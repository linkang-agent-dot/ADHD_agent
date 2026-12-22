# tsv_merge_pro不支持help探测且Usage返回1

- 日期：2026-08-24
- 现象：为核对官方冲突工具是否有apply模式执行python scripts\\tsv_merge_pro.py --help，脚本只打印位置参数Usage并exit 1
- 根因：tsv_merge_pro是Git merge driver，不是argparse CLI，仅支持五个位置参数或--clear-pending
- 处理：按Usage确认没有apply模式，后续不再传--help；用已读源码/文档接口
- 状态：已修正

- 再犯 2026-11-04：英文表头定位失败但后续clear-pending执行，原pending已提前保存

- 再犯 2026-11-04：临时Python csv.reader一行多一个右括号，未执行Git读取

- 再犯 2026-11-13：compare_views.py直接按argv四个位置解包，传--help抛ValueError。
