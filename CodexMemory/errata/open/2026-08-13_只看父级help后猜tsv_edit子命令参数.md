# 只看父级help后猜tsv_edit子命令参数

- 日期：2026-08-13
- 现象：调用tsv_edit.py show时把文件和ID写成位置参数，脚本要求--file/--id
- 根因：未先运行show --help确认子命令参数
- 处理：后续先跑tsv_edit.py show --help，再按真实参数调用
- 状态：已修正

- 再犯 2026-08-14：调用 tsv_edit.py show 时把 file/id 当位置参数，实际要求 --file/--id，argparse 失败

- 再犯 2026-08-20：把 show 的文件和ID作为位置参数调用，工具要求 --file/--id

- 再犯 2026-08-26：调用show时把文件和ID当位置参数，工具报缺少--file。

- 再犯 2026-08-27：在目标worktree运行tsv_edit.py show仍提示ID 5304302未找到

- 再犯 2026-09-01：调用tsv_edit show时对exec_command返回值做了对象解构，工具输出被混入元信息
