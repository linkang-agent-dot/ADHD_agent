# 招募完成只过滤finish_recruit漏掉正常训练和晋升

- 日期：2026-10-31
- 现象：招募完成玩家只有几十人，与上万活跃及招募任务规模不符
- 根因：finish_recruit_soldier只覆盖部分即时招募，正常完成分别记Soldier_Training和Soldier_Upgrade
- 处理：按AddSoldier真实调用补齐三个原因，保留初查文件为弃用证据，重查实际训练晋升完成量
- 状态：已修正
