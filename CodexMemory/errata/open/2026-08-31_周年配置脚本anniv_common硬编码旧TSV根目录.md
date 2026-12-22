# 周年配置脚本anniv_common硬编码旧TSV根目录

- 日期：2026-08-31
- 现象：在新worktree的tsv目录运行batch37仍读C:/x3/gdconfig-anniv-blockB/tsv并FileNotFoundError
- 根因：anniv_common.P使用硬编码ROOT，忽略当前工作目录
- 处理：batch37改为脚本内显式读取当前工作目录或接收TSV_ROOT参数，禁止复用该硬编码read/write
- 状态：已修正

- 再犯 2026-11-06：数值查询将兑换表猜成Exchange__Exchange.tsv导致FileNotFoundError
