# X3 HeroSkin TSV路径猜错

- 日期：2026-08-26
- 现象：按 tsv/HeroSkin__HeroSkin.tsv 查询远端配置时报路径不存在
- 根因：未先从远端树确认 HeroSkin 表实际子目录和文件名
- 处理：先用 git ls-tree -r --name-only origin/dev_festival 定位 HeroSkin，再读取精确路径
- 状态：已修正
