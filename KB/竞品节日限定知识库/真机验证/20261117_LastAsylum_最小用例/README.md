# AWM：Last Asylum 最小用例

目标是确认竞品原包能在一台空闲安卓上安装、启动、截图取回，并及时释放设备。

**结果：链路跑通，游戏内容尚未进入。** 2026-11-17 21:11–21:12（北京时间），mac13 的 Samsung SM-T860 / Android 12 安装 `com.phs.global 1.0.108(108)` 成功，启动 Activity 返回 `Status: ok`。30秒截图停在 Google Play 游戏可选登录面板，显示“无玩家资料”；没有填写账号、没有建立玩家身份、没有观察到节日活动。该结果不能用于证明游戏游客模式或节日上线。

- 原包：gamelab `/api/game-files/last_asylum/package/v1.0.108/apk/` 的四个原始签名 split APK，总计 **542,309,063 字节（517.19 MiB）**。来源及文件指纹见 [APK证据](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/apk-set-evidence.json)。没有重签或合并 APK。
- 设备：`R52N91BQZ0X`，借前 ready；避开 busy 的钓鱼设备及其他占用设备。没有 takeover，每次只占一台。
- 成功任务：`20261117-131153-0633cd`，passed / exitCode=0，远端执行63.337秒，取回18文件。`awm verify` 的 matches=true，见 [任务证据](job-success.json)、[快照核对](snapshot-verify.json)。本轮从20:51准备到21:12取回约21分钟，包含鉴权、包源核实、下载和两次前置纠错。
- 回收：日志确认自动卸载 `com.phs.global`；复查 ready 且无 job，见 [设备释放](device_after.json)。没有保留游戏、没有写账号信息、没有读取 logcat。

## 可直接查看的原图

- [启动10秒原图](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/job2_outputs/out/start_10s.png)：内容区黑屏，状态栏和导航可见。
- [启动30秒原图](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/job2_outputs/out/start_30s.png)：Google Play 游戏面板、取消按钮、无玩家资料。图片1600×2560，已解码并目视检查。
- [原生控件绑定](observed-ui-bindings.json)：取消按钮是 `com.google.android.gms.optional_games:id/signin_cancel_button`。后续只允许按新鲜 UI 树匹配该按钮，不按截图试坐标。

手机状态栏显示8月24日周四，不能把设备时间当研究时间；以 AWM 协调器任务时间为准。Google 登录面板在平板上显示异常留白/文字换行，记录为实际观察，不称为游戏UI正常。

## 可复用路径与问题

1. 根目录 `last_asylum/apk/base.apk` 实为1.0.104且要求 ABI split，不能当完整单APK直接装；改用已列目录的1.0.108四split。源 README 和 manifest 均已留存D盘。
2. `awm run --wait/--queue-timeout` 不用于等手机空闲，CLI在提交前拒绝；去掉后按空闲设备原子租约执行。
3. 首个实际任务 `20261117-130915-048265` 在校验阶段因 Windows CRLF 文件名带 `\r` 失败，尚未装包。校验清单改为二进制写LF后通过；`scripts/awm_prepare_apks.py` 已固定LF。
4. 仅同步D盘独立输入目录，`--no-git`；`adb install-multiple` 安装四split，记录准确 launcher，`am start -W` 启动、截图、取回。默认清理，不使用保留应用参数。

## 21:23 追加：取消可选登录后的网络阻塞

任务 `20261117-132105-99e2a0` 再次使用空闲的同一台设备安装同版原包。脚本从新鲜UI树精确匹配取消resource-id（唯一、clickable、enabled），只点击一次。取消后已显示 Last Asylum 的游戏启动图，但在60秒原图上弹出：

> 当前没有网络，请稍后再重新登录游戏[Cannot resolve destination host]

[阻塞原图](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/guest_outputs/out/after_cancel_60s.png)、[实际点按绑定](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/guest_outputs/out/cancel_binding.json)、[任务](guest-job.json)、[输入核对](guest-verify.json)、[设备释放](guest-device-after.json)、[清理日志](guest-cleanup.txt)。本次远端执行117.831秒，取回19文件；passed/exit0、输入matches=true，自动卸载且设备ready无job。证据检查通过仅说明取证链完整，游戏联网受阻仍保留。

没有填写/选择账号，尚不能确认游客模式。错误提示本身不足以判断整台手机断网、游戏停服或具体哪个域名失败；不把未诊断原因写成结论。原生UI只暴露`com.phs.global:id/unitySurfaceView`，不暴露游戏内“确定”按钮，未用截图猜坐标继续点。

后续：将本游戏节日实机补证列为网络解析受阻，继续其他可做研究；不改共享手机网络，不申请/存储账号。节日实际展示与包内配置仍分开记。
