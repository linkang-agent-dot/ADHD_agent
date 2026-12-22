# P2 多倍券未开启：MuMu现场排查

用户需要知道为什么刚才的开活动指令失败，以及应输入什么。

## 已确认的直接原因

MuMu连接 `127.0.0.1:16384`，前台包 `com.tap4fun.ape.gplay`，版本0.93.1。读取该应用当前日志，发现：

- `mumu_game_log_20261106.txt:27044`：输入 `fddactv 21123076`。
- 同文件`:27063`：服务端返回 `GM Failed: command not found, try help for help`。

所以该次指令在命令识别阶段失败，不能当作活动创建成功。它不是已证明的活动显示BUG。

## 正确指令与代码依据

游戏内GM输入：

```text
faddactv 21123076
```

`ctl_cmd_latest.go:469` 注册的是 `faddactv`（不是fddactv）。`CmdForceAddActvToday`位于`:7172`，接受2112活动ID或2111日历ID；只填ID时默认从当天零点开始、持续144h。游戏客户端的 `GMViaServer.SendGMReq` 会自动插入当前玩家ID，游戏内不要另填玩家ID。

最新P2 GS代码：21123076=通用双倍券；21123077～21123081分别为$4.99/$9.99/$19.99/$49.99/$99.99变体，活动底座均映射到21123076。21123082～21123086是配套礼包活动，不能代替券活动。新手个人券21122548是独立底座，不与月末券混用。

## 前端显示链路

`LIAPShopMgr_latest.cs:614` 从常量 `DoubleCouponEvent` 找活动底座；不存在则Unavailable。详情未加载先请求详情，任务未全部领完则WaitingForClaiming；全部领完且仍有非新手券才Available。`UIIAPMain_latest.cs:527` 仅在这两种有效状态显示现金商城的双倍券入口。

`UIDoubleCouponPopup_latest.cs:58` 同样查此底座，缺失或没有ActivityQuestListModule均不打开弹窗。这里只核了代码条件，没有声称现场已成功领券或完成购买。

## 验证与未决

- 已验证：MuMu真实截图与游戏日志；P2当前bugfix源码中的命令注册、参数和前端状态链。
- 未执行：替用户重新开活动、领取、购买；没有修改任何P2/X3代码、配置或正式活动。
- 用户已被询问刚开的活动ID与服号；日志已定位其尝试ID为21123076。日志出现serverId5310，但尚未另行回读当前玩家页确认，不据此跨平台写入。
- 最新源码通过既有只读 `p2_gs_read.py` 获取并存于本目录；本机E盘P2源码较旧，未用它替代最新实现结论。

本案复用要点：GM开活动失败先核“客户端实际发送的命令 + GMAck错误”；Unknown command先修拼写，不先改活动表或猜开启门槛。
