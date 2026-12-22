# 磁盘空间预警 12-22 23:49

- C: 可用 **14.8G**（线 15G） ⚠
- D: 可用 **2.3G**（线 20G） ⚠
- E: 可用 **28.8G**（线 20G）

按规则可直接删：C: 0.0G，D: 0.0G，E: 0.0G（`disk_cleanup.py auto --execute`）

## 前 8 大候选

1. 【需确认】0.3G `C:\x3p-wt-4078-a2-runtime-1124` — 未提交改动 7 个（已排除 .githooks）如  M client/Assets/Scripts/CSShared/Game/DataModel/GiftD
2. 【需确认】0.1G `E:\wt_backup_20261201` — 名字像备份/回滚现场，不自动删；最新文件 12-02 10:29（闲置 20.5 天）
3. 【可直接删】0.0G `C:\Users\linkang\AppData\Local\Temp\claude\s\167466890061\scratchpad` — 活会话 16746689 拆帧目录里 30 张 >3 天的帧
4. 【需确认】0.0G `D:\X3_wt_backup_checkin10_20261217` — 名字像备份/回滚现场，不自动删；最新文件 12-17 14:53（闲置 5.3 天）
5. 【需确认】0.0G `E:\wt_backup_20261214` — 名字像备份/回滚现场，不自动删；最新文件 12-14 22:14（闲置 8.0 天）
6. 【需确认】0.0G `E:\wt_backup_20261208` — 名字像备份/回滚现场，不自动删；最新文件 12-08 16:14（闲置 14.2 天）
7. 【需确认】0.0G `C:\x3p-wt-mecha-preview-l10n-6a7` — 未提交改动 5 个（已排除 .githooks）如 A  client/Assets/Res/UI/Prefab/Mecha/MechaPreviewAttri
8. 【需确认】0.0G `E:\wt_backup_20261202` — 名字像备份/回滚现场，不自动删；最新文件 12-02 18:15（闲置 20.2 天）

## C 盘上的录屏/拆帧 2.6G（应放 D:\KB_录屏过程稿）

- 0.44G `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35`
- 0.43G `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\f22cb09c2f`
- 0.38G `C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0024\rec_raw\C2_典藏返场_转动一轮`
- 0.37G `C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0024\rec_raw\A_圣夜猎雪`
- 0.23G `C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0024\rec_raw\B_船长的酒窖`

完整清单：`C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口\scan_latest.md`
