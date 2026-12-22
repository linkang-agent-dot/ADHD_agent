[LEADER_DISPATCH] leader linkang-3f。用户：「master 的 MR 你合并成一个就行」。调整上一条：
- 今天的三项（阿迪娜底板 v2-2、拜访礼包 105609 换币、W3 每日礼包 103017）**合成一个 master 合集 MR**：从 origin/master 拉一条分支 `fix/bf-bundle-master-20261119`，三项逐字节搬进去（tsv 用 x3_row_sync_branch.py，图用 git checkout <df commit> -- <路径>，禁止 cherry-pick），master 本地 ExportTable exit0，提**一个** MR 到 master，标题写「X3NEW-黑五 11-19 合集→master（阿迪娜至尊底板 / 拜访礼包换老虎机币 / W3 每日礼包改老虎机）」，描述里逐项写改了什么、对应的 df commit / MR。
- W3 每日礼包的 df MR 照常单独提（df 我来合）。
- dev 的 !5891 / !5894 在合集 MR 开好后关掉，并留言。
- 做完回报合集 MR 号，结束本轮。
