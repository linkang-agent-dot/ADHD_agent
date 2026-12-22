# 折扣券两期页签外语长度实测（2026-11-18，linkang-b2）

**结论**：Unity 不会把单词从中间切开，放不下时一律缩小字号。「感恩折扣」在 cn / zh / kr / jp 都是一行、字号 31~32；其余语种排 1~3 行。偏小的几个见下表。

| 期 | 语种 | 实际字号 | 行数 | 显示 | 判断 |
|---|---|---|---|---|---|
| 103745 黑五 | jp | **14** | 1 | ブラックフライデー割引 | ❌ 太小 |
| 103745 黑五 | de | **17** | 1 | Black-Friday-Rabatt | ⚠ 偏小 |
| 103745 黑五 | th | **18** | 1 | ส่วนลดแบล็กฟรายเดย์ | ⚠ 偏小 |
| 103746 感恩 | de | **19** | 1 | Erntedank-Rabatt | ⚠ 偏小 |
| 103746 感恩 | it / pl | 22 | 2 | Sconto del / Ringraziamento；Rabat / Dziękczynienia | 可读 |
| 两期 | sp / ru / ua / kr / id / po 等 | 24~25 | 3 | 第一行压到图标下沿 | 看截图定 |
| 其余 | — | 26~32 | 1~2 | 按单词换行 | ✅ |

- 页签：`UIActvMainPanel/Panel/TitleList/View/TabItem/{On,Off}/Text`，TFWText 156×80，best fit 3~32，自动换行，超出截断，行距 0.9，字体内置 LegacyRuntime。cn / zh 走自研 BestFit，其余语种走 Unity 原生。On 和 Off 两种状态结果完全相同。
- 方法：共享 Unity 编辑模式 PreviewScene 离屏渲染真实 prefab（主仓 58a3eb22553，包含 !5824）。文本取自 origin/dev_festival 的 Text.tsv。逐条明细见 `measure_result.txt`，总览见 `_总览_两期16语_OnOff.png`，单张原尺寸截图在 `D:\KB_录屏过程稿\产出-数值设计\X3_月卡会员化_券载体_20261113\页签外语_20261118\`。
- 局限：jp / kr / th 在 Editor 里用的是 Windows 回退字体，真机会走手机系统字体，字宽有出入；图标用的是 prefab 默认图标。
- 复跑：`python run.py`（cwd=本目录；脚本需要 measure.cs.txt、langs.txt，桥=KB\方法论\tools\unity_bridge.py）。
- 先前静态估算判断「单词会被从中间切开」，**实测否定**，以本文为准。
