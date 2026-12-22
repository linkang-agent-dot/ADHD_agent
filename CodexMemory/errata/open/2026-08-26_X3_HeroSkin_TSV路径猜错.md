# X3 HeroSkin TSV路径猜错

- 日期：2026-08-26
- 现象：按 tsv/HeroSkin__HeroSkin.tsv 查询远端配置时报路径不存在
- 根因：未先从远端树确认 HeroSkin 表实际子目录和文件名
- 处理：先用 git ls-tree -r --name-only origin/dev_festival 定位 HeroSkin，再读取精确路径
- 状态：已修正

- 再犯 2026-11-03：离线核返场互动门槛时按HeroSkin类型名猜HeroSkin__HeroSkin.tsv失败，真实文件为另一工作簿前缀。

- 再犯 2026-11-04：读取R6工作区HeroSkin__HeroSkin.tsv报FileNotFoundError

- 再犯 2026-11-06：对固定提交直接读取gdconfig/tsv/HeroSkin__HeroSkin.tsv失败

- 再犯 2026-11-19：新真源提取脚本查HeroSkin__HeroSkin返回空列表
