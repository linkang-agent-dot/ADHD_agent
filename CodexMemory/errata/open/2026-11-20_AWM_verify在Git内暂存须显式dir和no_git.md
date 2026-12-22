# AWM verify在Git内暂存须显式dir和no-git

- 日期：2026-11-20
- 现象：C盘三个输入正常渲染并取回，但verify按默认Git仓库扫描父仓，遇.cursor/skills软链接报not regular file
- 根因：沿用D盘仓库外cwd验证写法；verify默认来源是cwd所在Git仓根而不是提交时no-git的目录
- 处理：查verify实际help后统一显式--dir具体不可变批次目录 --no-git --json重验；输入及已取回原帧未改，不跳过来源验证
- 状态：已修正
