# 老虎機六主题实机成片

bde6，QA32491/3080，全程bridge抓GameView，左实机右说明。六片已完整解码和目视复核，!4876仍WIP，GUI有视觉问题不判整体通过。

| 主题 | 时长 | 成片 |
| --- | --- | --- |
| 主界面与真实抽奖 | 23.800s | [01_main_final.mp4](01_main_final.mp4) |
| 每日六档与真实领奖 | 40.667s | [02_daily.mp4](02_daily.mp4) |
| 概率与13档奖励说明 | 25.200s | [03_rules.mp4](03_rules.mp4) |
| 累计阶段领奖与奖励点击 | 26.867s | [04_stages_final.mp4](04_stages_final.mp4) |
| 普通兑换入口与未开放状态 | 20.767s | [05_shop.mp4](05_shop.mp4) |
| 排行榜真实入口 | 15.233s | [06_rank.mp4](06_rank.mp4) |

问题：主界面奖品横条拥挤/长名称压卡面/右侧部分裁切；结果页橙底铺满且留白过大；阶段页旧万圣背景、上部大空白及标题/按钮样式待统一。未改游戏源码。

还原：13旧SHA+8新移除、17偏好精确、GameBoot0写盘且=HEAD、1318status逐条相同、原分支/HEAD/MVID恢复；非Play非编译UID0，回调null，桥STOP退出0，owner回leader。服务端未换Hotfix或配置；QA相关资源归零。

[D盘完整机器回执](D:/X3SlotGuiAcceptance_20261103_R3/handoff_to_leader.json)；[完整录制/决策入口](D:/X3SlotGuiAcceptance_20261103_R3/README.md)。只读查证日志与过程帧保留D盘，不在本目录堆过程素材。
