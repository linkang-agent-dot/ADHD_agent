# 验收 bot · 记忆

只记会改变下次做法的事实，一条一行，带日期、案子编号、是哪种任务时学到的。这个 bot 接的所有任务共用这一份，复盘 bot 也会往这里写。

- [2026-12-21 / C037 / 他人功能补测] AWM 远程真机 `awm device tap` 坐标以视频流分辨率为准（例如 HUAWEI OXF-AN00 截图为 1080×2400，但 `tap` 与录屏流为 576×1280），换算 `x_tap = x_img * video_w / img_w` 后再点可一次命中。
- [2026-12-21 / C037 / 他人功能补测] X3 真机测「老包 + 新 DLC」时，首次启动会在后台静默拉取 `Streaming group 'Hotfix'`（约 530MB），下载完毕前仍在运行老包内置旧版（会出现新活动图标空块和旧代码逻辑）；必须等 logcat 出现 `Hotfix` 下载完成后强杀重启一次，确认 `Streaming group 'Hotfix' is ready` 再录屏走查。
- [2026-12-21 / C037 / 他人功能补测] 在 Unity Editor 调试桥测活动中心刷新不打断（如 `OnRefreshActivityUI`）时，`TEventType.OnRefreshActivityUI` 是 `GameEvent.TEventType` 静态只读对象而非 enum，`eval` 无法直接解析字面量，可直接调用业务触发入口 `Logic.G.Player.GetMeta("gift").RefreshBlackGoldActivityTab()` 精准派发该事件。
- 2026-12-21 C037 他人功能补测：AWM 远程真机 awm device tap 坐标以视频流分辨率（如 HUAWEI OXF-AN00 物理 1080x2400 -> 视频 576x1280）为准而非截图物理像素，点按前须按 video/physical 比例换算。
- 2026-12-21 C037 他人功能补测：X3 真机测老包 + 新 DLC 时，首启在后台静默下载 Streaming group 'Hotfix'（约 530MB），下载完毕前仍跑老包内置旧版（可能看到新活动入口空块与旧逻辑），须等 Hotfix 就绪后强杀重启一次再做完整走查与录屏。

- [2026-12-21 / C040 / 真机DLC验证] 判断 Beta 测试服是否开着活动不能只看 iGame 活动单状态（status=14 可能是后补失败单，旧实例仍在跑），必须结合 `getservertime`（如 Beta 330 逻辑时间已推至 2027-02-25）与 MongoDB `ServerActivity` 起止时间戳实查；且连进 Beta 310 后可直接通过游戏内「设置→切换角色」切至 330 服，无需改动远端 entrance。
- [2026-12-21 / C040 / 真机DLC验证] AWM 挑空闲真机时必须先查 `dumpsys connectivity`（确认 WIFI CONNECTED & VALIDATED），部分 `asleep` 设备（如 OnePlus 5a6cd7d3、HUAWEI XNC0224425002837）未连 Wi-Fi；`awm device record stop` 后若镜像退回 snapshot 模式报 `control-unavailable (HTTP 409)`，重新执行 `awm device record start` 即可立刻恢复 scrcpy 远程触控。

- [2026-12-22 / C040 / 真机DLC验证] AWM 借三星手机（如 SM-A5260）长时间跑游戏时，无操作 3 分钟会触发 Game Booster 系统触摸保护锁（`com.samsung.android.game.gametools`）且普通 `awm device swipe` 难以划开；启动前执行 `adb shell am force-stop com.samsung.android.game.gametools` 并设置 `screen_off_timeout 1800000` 可彻底避免，且应在一个一体化长租约任务内完成装包、等 Hotfix、重启与走查，避免中途退出被其他任务抢占设备；另荣耀手机（如 HONOR PTP-AN00）会弹安全模式拦截 `adb install`，优先选三星/非安全模式机型。
- [2026-12-22 / C040 / 真机DLC验证] Beta 330 服逻辑时间已推至 2027-02-25，验证圣夜永冬鉴藏册「卡包商店（节日藏品兑换）」时商品列表为空是因为 `Shop__ShopItemCfg` 绑了限时 `TC 723002`（2026-12-08~2027-01-04），排查空商店须先对照 `TimeCycle` 与测试服当前逻辑时间，避免误报线上缺陷。
