# 最新钓鱼 Unity 复看：用户可直接看

[完成] 已留在本地3080新测试号 **32693** 的钓鱼主界面，Play中；不还原，等用户看完由leader通知。需要切回此号时用GM `fastlogin 32693`（已经是此号就直接看）。从Home点HUD“钓鱼大师”（GroupActivity_178），底部可切换配套活动。

来源：共享主仓保持 `local/df-20261114@e52bac92fe86ac37c326f7fd5ce700b212841372`；只临时叠加 Draft !5566 `7e769316604e4f2691a977b982a09f8090ee7271` 的38个指定源文件（17个.cs等），三方合并树 `f5f728b5927409bbc5a37831ae90eababfc7970a` 无冲突。未提交、未推送、未改!5566分支、未动dev/master。原27项未提交文件逐项SHA均保留。

## 已打开的活动

| AO | 内容 | 实例ID |
|---|---|---|
| 10072106 | 钓鱼主活动（存钱罐/成就礼包/鱼竿/榜由主活动关联） | 7707924214099214337 |
| 10072107 | 钓鱼战令 | 7707924214889578498 |
| 10072108 | 鱼币兑换 | 7707924214889578499 |
| 10072109 | 每日补给 | 7707924214889578500 |
| 10072111 | 钓鱼拼图 | 7707924214099214341 |

5项均 `RealGroupID=178`、每种恰好1项且start/end毫秒完全相同，运行时回执 `E:\X3FishingUserView_20261114_1450\runtime-activities.json`。成就礼包、存钱罐和鱼竿关联主活动，不另造虚构AO。新号初始GM鱼饵2000/鱼币100000，真实一竿后鱼饵 **1999**、鱼币 **100013**（基础2+目标达成11）；更正中间回报写成100002，真实值以交易回执为准。32448没有加物资、购买或领奖。

## 自检与证据

HUD原生Group178事件进入最新主界面；手动钓一竿得到蓝刺尾鱼1.309kg、绿色普通品质，真实结算+图鉴入库、结果关闭后回待机；图鉴、存钱罐、通用世界榜均原生打开并返回，最后停主界面。新号仅1种已发现鱼，空榜门槛10,000，所以其余鱼显示???、榜显示无人上榜是实际状态。

- 最终主界面：`E:\X3FishingUserView_20261114_1450\user-ready.png`；图鉴/存钱罐/榜：同目录 `atlas.png` / `piggy.png` / `rank.png`。
- `E:\X3FishingUserView_20261114_1450\钓鱼最新环境_实机自检_v3.mp4`：32.03秒连续收线与子页自检，0.0续收线、6.9结算、12.4图鉴、17.8存钱罐、23.0世界榜、28.7停主界面；已自看和全片解码exit0。
- 首次HUD/主界面在v2视频3.8/9.3秒。最初布局探针误读Unity假空Sprite、后续复用旧字段mFishItem导致自检回调失败；两次失败视频和日志均保留。已移除自有错误回调，按当前mHookItem走原生成功区点击，v3续完同一个真实pendingPreview，非伪造奖励/进度。**不声称有一条从HUD到结束的全成功通片**；这是本次环境可看性自检。
- 原生编译0错、MVID d036ec44-c448-4f79-8292-fd08e3818e3d；无在Play时源码重编。结算后pending=0、fishing/flow/held/returning均false，见 `catch-transaction.json`。

## 配置与服务

本地导表在E盘隔离的官方ExportTable wrapper完成，exit0、三签名齐，见 `export-command.json`/`export.log`。df基线旧bytes里的钓鱼GroupId为0且缺10072111，故仅喂Reward不足：补齐钓鱼相关39表，加Reward共40表，client + Game/Map/Center三个bin的四份缓存逐表字节和MD5清单均一致，见 `config-feed-check.json`。

Game和Center日志各明确 `ReloadAllLoadedCfgByFilenames` 点名ActvOnline/ActvGroup/ActvPuzzle等、`39 tables reloaded`，此前Reward各1表，见 `reload-log-proof.json`。三服进程PID保持52160/41496/30752，没有重启、没有调时间；本机Game/Map比UTC快约13h13m，使用同时覆盖Center和Game当前时钟的统一起止窗口。

先前用旧组号创建的本轮4实例已精确撤回；最新主活动自动开配套，后续本轮手动重复3实例也已精确删除，重登后确认只剩上述5项。相关journal及retire目录保留，不删既有他人活动。

## 已知未完 / 本轮未覆盖

- 世界榜鲸鱼重复格仍待用户业务裁定，未做81196→15174替换；使用!5566现有奖励。3小时为主+1小时零头换算保留。
- 本轮是最新界面与活动可看性自检，不重新验收现金购买、各档购买/倒计时、排行结算发奖、全部品质与皮肤分支。新号未购买鱼竿高档权益。
- 测试引导已跳过，最早HUD截图含NPC对话，已保留原图；HUD进入后的最新主界面及最终交付图清晰。用户看完之前不再驱动Unity。

## 还原（当前未执行）

完整基线：`E:\X3FishingUserView_20261114_1450\baseline-ready`，含status原始字节、4780文件SHA/原像、原owner、原登录偏好。当前持有清单：`held-environment.json`，202个需要还原的源/缓存文件；大文件全部在E。

仅在leader明确说用户看完后执行：

```
python -X utf8 E:/X3FishingUserView_20261114_1450/restore_environment.py --after-user-finished
```

`--plan` 已离线执行验证，不连接Unity/服务器。真实还原会先按身份核对并下掉本轮主活动，Stop Play后还原38源文件+缓存202项；原生重编、配置reload、原登录偏好恢复并确认32448/Home，核status与全部基线文件，再交回原owner。脚本遇到他人改动/分支变化会停，不强覆盖。不需要切分支或重启三服。该还原流程尚未真实执行，不宣称已还原。

## 接管要点

只部署主活动前，先查ActvGroupSchedule和自动子活动；主活动开出后以运行时确认每个配套唯一且毫秒同窗，不把server-scope手工实例和自动个人子活动混开。最新TSV不代表旧ProtoGen已生效，先核AO和Group再开实例。探针按当前mHookItem绑定，Unity对象判空用其重载判空；同号fastlogin本身不会重登。
