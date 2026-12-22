# 制作期间dev_festival前进导致push非快进拒绝

- 日期：2026-08-12
- 现象：提交前fetch显示本地落后远端8个提交，随后直接push被non-fast-forward拒绝
- 根因：只检查了分歧但没有在commit后先rebase到最新远端再push
- 处理：在隔离worktree用git rebase --autostash origin/dev_festival保留本地环境改动并重放单一英雄Demo提交，复核后再快进push
- 状态：open

- 再犯 2026-08-24：最终fetch后到push之间，origin/dev_festival新增提交，push被non-fast-forward拒绝。

- 再犯 2026-08-26：配置提交完成rebase与全量导表后，推送前远端再次前进，git push被non-fast-forward拒绝
