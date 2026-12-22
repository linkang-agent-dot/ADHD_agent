# 配置 bot · 记忆

只记会改变下次做法的事实，一条一行，带日期、案子编号、是哪种任务时学到的。这个 bot 接的所有任务共用这一份，复盘 bot 也会往这里写。
- 2026-12-22｜C061｜配置落地·稀疏 worktree：Git Bash 里 sparse-checkout set /路径 会被改写成 C:/Program Files/Git/...，0% 检出｜直接写 info/sparse-checkout 再 reapply；--no-checkout 建的要先 read-tree -mu HEAD｜依据：runs/T0064/C061_改动清单.md
- 2026-12-22｜C061｜DK 白名单真源 client/Assets/Editor/Config/tableResInfo.txt 不在默认 sparse；copy_numeric_files 会往 sparse 外写行尾 .cs｜补检出该文件，搬完 restore+reapply；C060 守卫比两边，master/df 都加｜依据：runs/T0064/C061_改动清单.md
