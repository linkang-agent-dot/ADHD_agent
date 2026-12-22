[LEADER_DISPATCH] leader linkang-3f。用户新口径（11-19）：「今天改动都按 master 上来改，dev 不用合了」。
1. **今天的改动另提 master MR**：
   - 阿迪娜底板 v2-2：df 已推 e72133eba54；
   - 拜访礼包 105609 换币：df 已合 !5893 f0414c9c337；
   - W3 每日礼包 103017（见下条正式改法）。

   每项从 origin/master 拉新分支，逐字节搬对应改动（tsv 用 x3_row_sync_branch.py 搬行，禁止 cherry-pick），master 本地 ExportTable exit0 → 提 MR 到 master，回报 MR 号，交用户或 zhangli 合。
2. **dev 的 MR 不合了**：master MR 开好后，把 dev 的 !5891（阿迪娜）和 !5894（拜访）关掉（close，不删分支），在 MR 下留言「按用户 11-19 口径改投 master，见 !xxxx」。
3. **W3 每日礼包 103017 正式改法**（作废之前的 A/B）：照 W1 福箱每日礼包 103015 / ActvPack 3011 的结构，每包 = 罗盘 ×10 + 星璃老虎机币 3791001 ×25 + 钻石 ×2500 + VIP ×25（$4.99，标签 2300%），买满 5 天大奖 = 老虎机币 ×125；去掉英雄经验、万能信物、技能书。用户已确认 25 / 125。新建 Reward 行，改 Pack 800060~800064 的 Content 和 ActvPack 3013 的大奖指向，名称 / 备注改成老虎机主题；提 **df MR + master MR**（不提 dev）。
每完成一项就结束本轮回报。
