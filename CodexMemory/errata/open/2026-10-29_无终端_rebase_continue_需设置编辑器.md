# 无终端 rebase --continue 需设置编辑器

- 日期：2026-10-29
- 现象：冲突解决后 git rebase --continue 报 Terminal is dumb, but EDITOR unset
- 根因：提交冲突解决结果时 Git 试图打开交互编辑器，当前非 TTY 宿主未设置 EDITOR
- 处理：先核实 true.exe 存在，再用 git -c core.editor 指向 true.exe 继续沿用原提交信息
- 状态：已修正
