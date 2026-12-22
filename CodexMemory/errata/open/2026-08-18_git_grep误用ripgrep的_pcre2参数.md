# git grep误用ripgrep的--pcre2参数

- 日期：2026-08-18
- 现象：查询X3 TSV引用时给git grep传了--pcre2，命令以129退出。
- 根因：混淆rg与git grep参数；git grep的PCRE参数是-P。
- 处理：后续git grep使用-P或直接固定文本-F，零匹配单独归一化。
- 状态：已修正

- 再犯 2026-08-24：对冲突文件执行rg -E时被解析成encoding参数并报unknown encoding

- 再犯 2026-11-12：rg -n -E 复合表达式报unknown encoding
