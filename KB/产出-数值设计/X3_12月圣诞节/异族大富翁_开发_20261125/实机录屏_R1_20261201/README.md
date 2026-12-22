# 异族大富翁 Stage 2B 实机验收 R1

原生资产、两条实机 MP4、关键帧和服务端证据已归档。功能分支 `feature/monster-monopoly-df-20261125` 与 `!6206` head 回读一致，最新提交 `d71c971664e3eb49e9e748ae1bdcbc3b477085d6`。原生资产主提交 `c02d6a105df734712fa77709f0a4c1207a47b9ba`。未修改 MR 的 Draft 状态，未合主线。

所有大文件位于 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201`。

- `01_异族大富翁_16格全流程实机_R1.mp4` 05:20.700。前 04:58 为连续实录，片尾依次补拍自然重击和独立冰封用例。
- `02_三只3DBOSS实机动作展示_R1.mp4` 00:50.867。00:00 雪怪、00:18.2 胡桃夹子、00:35.0 坎卜斯。独立检查每只真实模型的完整动作，不计为服务端战斗。
- `keyframes_R1_overview.png` 和 `keyframes_R1_bosses.png` 分别为玩法和动作总览。两条 MP4 的 `_steps.json` 是逐步时间线，`stage2b-delivery-integrity.json` 记录校验和与逐流解码结果。
- `stage2b-live-ACK-33051.json` 是 2687 本地服的真实 ACK、事件和到账流水。主段 19 掷、3 击杀、176 累计伤害。HP 为 0 仍可掷骰，负血复活实扣 3 普通骰，累计伤害 100 档到账 52003 ×4。末段冰封使用本地定向配置，服务端真实封第 2 格，测试配置未推送。
- `stage2b-visual-review.md` 汇总关键时点及 Stage 3 视觉问题。优先处理奖励窗切走棋盘背景、倒地过早切怪、动作横滑和倒地越出底座。
- `restoration-receipt.json` 与 `restoration-receipt.sha256` 是本轮切换后的还原回执。58 个保护文件、索引及 Git 状态吻合，原 65/3080/3081 三服已回到 2680。共享 Unity 已归还 leader。复核范围不含新 QA 号的本地数据库记录或 Unity Library 缓存。

此前桥接预检停住的旧版 README 已存为 D 盘 `stage2b-preflight-readme-archived.md`，保留作历史。
