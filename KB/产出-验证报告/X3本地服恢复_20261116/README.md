# X3 本地服与 Unity 登录恢复（2026-11-16）

用户关心：恢复周末的本地服务器，让当前 Unity 能登录并继续使用。

已恢复：Center 65 / Game 3080 / Map nid 3081；Unity 登录 3080 / QA32693，Home 场景正常运行（登录后有原生开业回馈弹窗）。

## 本次原因与处理

- 检查时三个服务均无进程、无管理端口监听；Unity 进程、帧循环和 HTTP 桥正常。
- Editor.log 显示客户端连接 3010，回包 `OnConnectServerAck: 8`；画面提示“服务器断开连接，请稍后重试”。周末 QA 是 3080 / 32693。
- 按周末脚本 `E:/X3DfSwitch_20261114/start_services.py` 的原参数和 cwd，串行启动 Center → Game → Map。脚本副本与输出放在 `E:/X3LocalRestart_20261116/`，未覆盖周末回执。
- 通过 UnityMCP 原生 C# 桥调用 `GMDebug.GMDebug.Instance.DispatchGM("gmswitchserver 3080 32693")`，恢复原测试账号。仅设置 FastLoginPlayerID 不能锁定服务器，原生切服才能显式指定服号。

## 新鲜验证

| 服务 | PID | 管理端口 | 本次成功时间（北京时间） |
|---|---:|---:|---|
| Center 65 | 3724 | 23065 | 10:12:03 |
| Game 3080 | 14084 | 26080 | 10:12:31 |
| Map 3081 | 30880 | 26081 | 10:12:57 |

三服均有本轮新增 `Server Start Success`，banner 非空，无启动类型加载/协议解析异常。cwd 各为 `C:/x3-project/server/<服务>/bin/Debug/net8.0`。

`x3_gm.py --sid 3080 --wait 4 "!gm @32693 GMGetServerTime"` 回 `errCode=0`，时间为 `2026-11-16/15:27:30`；Game 日志 10:14:17 有对应 TELNET MESSAGE。服务器持久时间偏移保持原状。

Unity 实读：`playing=true, compiling=false, uid=32693, sid=3080, scene=Assets/Res/Scene/Home.unity`，frame=12924；截图人工复看通过。

## 接管边界

主仓仍为 `local/df-20261114@e52bac92fe8`，保留周末钓鱼/阿米娜复看叠加态。本次未重编、未喂配置、未清库、未重新部署到期活动。

原环境保留/还原入口仍是 `E:/X3FishingUserView_20261114_1450/held-environment.json`；不得把本次起服当作周末环境已经还原。服务器为何退出未定位，本次已验证恢复启动和真实客户端登录。

本目录附本次 `services-receipt.json`、`unity-inspection.json` 和 `unity-current.png`；诊断/重登脚本在 E 盘任务目录。后续同症状先查实际服号与进程，再决定是否起服；不要凭 GameBoot 默认 3010 判断当前登录服。

## 同日后续：礼包购买恢复

上面的“未喂配置”仅指最初起服步骤。用户随后反馈购买报错，已按新授权恢复客户端5张缺失现役配置资源，并原生实购测试通行证成功（QA32693、130116、无真实扣款）。169礼包前置检查无异常、570现役配置文件零缺失。线上主流DLC已配齐，暂未见同因线上故障证据。原因、修复选择、恢复清单、范围与实证入口：[购买修复.md](购买修复.md)；详细线上核查：[线上影响核查.md](线上影响核查.md)。

同日用户授权重新开钓鱼：已恢复3080/QA32693，五活动各一份、同周期约7天，原生HUD进入钓鱼界面；测试鱼饵2000/鱼币10万。最新实例与**仅部署主活动、自动开四子活动**的正确配方见[钓鱼重开.md](钓鱼重开.md)，下次不要再跑五活动独立部署的中间脚本。
