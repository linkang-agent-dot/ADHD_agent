---
name: reference_mumu_emulator_adb
description: 本机 MuMu 12 模拟器的 ADB 连接地址、内部安卓 IP 查法、安卓启动失败排查链路
metadata: 
  node_type: memory
  type: reference
  originSessionId: 805500a7-7234-4c38-89f7-274c26d7e57a
  modified: 2026-10-13T03:19:00.367Z
---

本机装的是 **MuMu 12**（进程 `MuMuVMMHeadless`），不是老版 MuMu 6。

**ADB 调试地址（连 Appium/自动化/装包/adb shell 用这个）**：`127.0.0.1:16384`
- 多开实例端口依次 +32：16384 / 16416 / 16448 …
- 老版兼容端口 `127.0.0.1:7555` 也在监听，一般也能连。
- adb：⚠️2026-10-13 起 MuMu 装在 **`D:\MuMuPlayer\`**，用 `D:\MuMuPlayer\nx_main\adb.exe`（旧路径 `C:\Program Files\Netease\MuMu\...` 已不存在）；端口仍是 16384/7555/5555
- 抄竞品礼包长列表：`KB\方法论\tools\mumu_scroll_capture.py --out 目录 --name 前缀 --top --sheet`（只 swipe 不 tap，按列表区域判滚到底，出拼接长图）；☠整屏 md5 判到底会失效（倒计时每秒变）
- ☠Evony 跑久了会冻屏（倒计时停、点按无响应），adb 仍连着、焦点仍在 UnityActivity ⇒ 不是 adb 问题，需人工重启游戏；点按脚本加了购买区(y>1420)拒点保护，见会话 scratchpad evo.py 思路
- 连接：`& "<adb路径>" connect 127.0.0.1:16384`
- ☠MuMu 只有一台、多个窗口共用（11-16 fd 在拍远航赛、e3 要截礼包）：先 `adb exec-out screencap` 看当前画面；如果别的窗口正在用，先发消息问对方，等对方说空了再点，用完回一句并说明停在哪个界面。这台里装的是 X3 测试包，界面繁体，有 GM 按钮。

**模拟器内部安卓系统 IP**：`10.0.2.15`（wlan0，NAT 网段 10.0.2.0/24）——固定值、只在模拟器内部有意义，宿主机/外部访问不到。App 里读「本机 WiFi IP」拿到的就是它。

查端口的稳妥法（不靠猜）：`Get-NetTCPConnection -State Listen | ? LocalPort -ge 7555` 看 `MuMuVMMHeadless` 占的端口。

## 查模拟器有没有挂代理（2026-07-09 实战）

三层都查才算数，只查系统代理会漏掉 VPN 模式：
1. **系统代理**：`settings get global http_proxy`（null=没设）+ `dumpsys wifi | grep -i proxy`
2. **VPN/TUN 模式代理**（Clash 等 app 走这层，系统代理查不到）：`ip addr show tun0` 有 UP = 隧道开着；`pm list packages | grep -iE 'proxy|vpn|clash|v2ray'` 找 app；`ps -A | grep clash` 确认在跑
3. **确认流量真走隧道**：`ip rule` 看 uidrange 2001-99999 是否 lookup tun0（是=所有普通 app 流量都过代理）。注意 `ip route get` 在 adb shell 里跑是 uid 2000（shell），会显示走 wlan0，是豁免 uid，不代表 app 直连。

本机实况（07-09）：装了 Clash Meta（`com.github.metacubex.clash.meta`），TUN 模式常开，模拟器内 app 流量默认全走它。

## 安卓启动不了的排查链路（2026-07-02 实战）

日志两层：服务层 `C:\Users\linkang\.MUMUVMM\MuMuVMMSVC.log`（只看到 Launched VM 不代表成功），**真死因看 VM 层** `C:\Program Files\Netease\MuMu\vms\MuMuPlayer-12.0-0\Logs\VBox.log` 的尾部。日志短时间内连滚多个 `.1/.2/.3` = 启动崩溃循环。

**已踩坑：`Unhandled error 1455` + `VERR_UNRESOLVED_ERROR` = Windows 提交内存耗尽**（1455=ERROR_COMMITMENT_LIMIT 页面文件太小），VM 要一次性申请配置的 RAMSize（本机配 6G，见 .nemu 文件 `<Memory RAMSize="6144"/>`）分配不出就瞬间掉电。核查：`Get-Counter '\Memory\Committed Bytes','\Memory\Commit Limit'`，余量 < RAMSize+1G 就是它。解法=关大户腾内存（Unity 编辑器每个 2-7G / `wsl --shutdown` 回收 vmmem / 多余 claude 会话各 ~1G），或治本把 MuMu 设置里内存 6G→4G。

注意：VBox.log 里 `netIfGetBoundAdapters could not find MuMuVMMNetLwf` 和 `No hardware-virtualization capability detected`（NEM/Hyper-V 模式正常现象）都是烟雾弹，不是死因。

## X3 线上包（com.a3.tavernlegend.googleplay）拉新 DLC（2026-10-16 实测）
- ☠ **`files/ManifestCache/sourceManifest_0_10_<号>` 不是 DLC 版本判据**：10-16 拉到 0.10.4627、万圣入口已出，文件名仍是 4587。判到没到＝截屏看新活动入口有没有出来（或让用户看）。
- 拉新 DLC：发布群通知后，**隔几分钟重启一次游戏**（`am force-stop` + `monkey -p <包名> -c android.intent.category.LAUNCHER 1`）才会生效；10-16 大约重启到第 7 轮（每轮 4 分钟）才出来。
- adb 录屏：`adb shell "screenrecord --time-limit 170 /sdcard/x.mp4"`，☠ Git Bash 下 `/sdcard/...` 单独当参数会被 MSYS 改成 Windows 路径（报 Must specify output file），必须整条命令放进一个引号里，或设 `MSYS_NO_PATHCONV=1`。
- 线上节日每周验收（段2 10-26 / 段3 10-31）有计划任务弹窗提醒，见 [[reference_background_scheduled_tasks]]。
