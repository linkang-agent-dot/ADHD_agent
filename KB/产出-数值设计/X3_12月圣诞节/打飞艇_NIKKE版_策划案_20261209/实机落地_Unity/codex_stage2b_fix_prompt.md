你是 X3「圣诞打飞艇 NIKKE 版」的实机落地工程师（Codex，无人值守后台，用户已睡）。这是 Stage 2 之后的**一个小修复单**，做完即收。
先读：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\实机落地_Unity\Stage2_报告.md`（你上一轮的报告）和 `codex_stage2_prompt.md`（全部约束、禁止项、还原要求继续有效）。

## 问题
Stage 2 验收第②项未通过：姿态切换有短叠影。原因是 `client/Assets/Scripts/UI/Actv/XmasCannon/UIXmasCannon.cs` 约第 238 行 `m_CrossFadeDuration = .1f`，照的是过期的技术方案。
**规格（网页 demo，用户 v15 已定）是片段之间硬切**：`demo_v5/index.html` 第 632 行「片段之间硬切，不再交叉淡化（钓鱼 crossFade:0）。原来 0.1 秒淡化会把攻击后坐的姿势和转身首帧叠成残影」、第 1246 行「v15 照钓鱼：片段之间硬切（crossFade:0），首尾帧按关键帧对齐」。

## 要做
1. worktree `E:\X3Worktrees\xmas-cannon-nikke-df-20261212`：姿态切换改为硬切（crossFade 0，照钓鱼 `UIActivityFishGame.PlayFishingVideoClip` 的做法），注意遮挡层不要因此闪一帧空白（双缓冲下一路就绪再切显示）。顺手把排行页标题「荣耀榜」改为活动自己的伤害榜标题（文案照 demo）。离线编译（客户端 Roslyn + Editor）0 错误，提交推送，MR !7210 保持 Draft。
2. 共享 Unity：登记文件 `C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json` 先单独读，空闲才在另一条命令里写 owner=`XmasCannon-Stage2b`；不空闲就只交第 1 步。照上一轮的方式重新做基线快照（备份写 `E:\CodexTemp\xmas_cannon_stage2b\baseline\`）、叠加、起 6870 GameServer（只起 GameServer，不起 MapServer）、Play Mode，**重录第②项**：起身/开火/蹲回 + 连续按松十次，逐帧检查切换前后 3 帧无叠影（导出这几帧拼图作证据）。录屏写 `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage2_20261214\视频\`，文件名加 `_硬切` 后缀，不覆盖旧片。
3. 资源红线同上一轮：空闲内存 <3GB 不加负载；任一盘 <1.5G 停手还原。
4. 无论成败必须还原：`C:\x3-project` 逐字节回到基线（git status 129 条、SHA 0 差异、叠加 0 残留）、关测试服和你起的 Editor（入场前没开就关掉）、签 `E:\CodexTemp\xmas_cannon_stage2b\restoration-receipt.json`、单独读一次登记文件后释放回 leader/空闲并追加 history。其他窗口的 16 个 GameServer 不许动。
5. 时间上限 2 小时。

## 报告
中文：改动与提交 SHA、离线编译结果、重录 MP4 与切换帧拼图路径、第②项结论（通过/未通过）、还原回执逐项结论、登记最终状态。不写自评分。
