# Last War 真机启动检查

目标：在 Last Asylum 网络解析受阻后，确认另一款 P0 竞品能否进入游戏并提供可用实机证据。

结果：安装、启动、原图取回通过，已到繁体中文“開始遊戲”页面。界面直接显示`1.0.368[1905]`，资源版本`2351.1509_835F_40092.23624`；没有输入账号，没有点击游戏内开始按钮，尚未进入新手、主城或节日。Google可选取消按钮未出现，脚本实际没有执行点按。

任务`20261117-133117-c70f72`，远端129.720秒、19文件取回、passed/exit0、输入verify matches=true；自动卸载`com.fun.lastwar.gp`，设备`R52N91BQZ0X`已ready无job。见[原图](D:/gamelab_cache/_awm/20261117/last_war_smoke/outputs/out/after_cancel_60s.png)、[任务](job.json)、[输入核对](verify.json)、[释放](device-after.json)、[清理日志](cleanup.txt)。GUI证据检查仅覆盖启动取证，不称节日已验。

## 原包与版本

- 实际gamelab目录快照：[APK目录](D:/gamelab_cache/_awm/20261117/last_war_apk_2127.json)。仅列 `Last+War_Survival+Game_1.0.368_APKPure.xapk`。
- [源XAPK](D:/gamelab_cache/_awm/20261117/last_war_smoke/source.xapk)：838,559,684字节；下载HTTP200，92.623秒。[下载回执](D:/gamelab_cache/_awm/20261117/last_war_smoke/source.xapk.receipt.json)。该文件名标注APKPure，来源身份保留，不冒充厂商官方下载。
- 包内manifest与AndroidManifest均为 `com.fun.lastwar.gp / 1.0.368 / versionCode1905`。三split：`com.fun.lastwar.gp.apk`、`config.arm64_v8a.apk`、`install_time_pack.apk`，合计838,555,947字节；[提取校验](D:/gamelab_cache/_awm/20261117/last_war_smoke/apk-set-evidence.json)。提取校验ZIP CRC并生成本地SHA256，不声称独立验证签名来源。没有重签/合并。
- 输入目录：[input](D:/gamelab_cache/_awm/20261117/last_war_smoke/input)。沿用已跑通的Last Asylum脚本，仅替换实际包名与三split安装参数；目标包已存在则退出。Google可选登录只在新鲜树中精确匹配取消按钮后点击一次，不输入/选择账号。

后续：原生UI树只暴露整块`com.fun.lastwar.gp:id/unitySurfaceView`，开始按钮没有原生绑定；后续若继续操作，应先定位同版代码/布局的按钮绑定与屏幕映射，不用截图试坐标。本轮尚不能确认游客模式或游戏服务器能登录。若强制账号且没有游客则跳过。

22点继续查到[开始按钮原布局与待证项](开始按钮_布局与待证.md)：原`UILoading_Base`预制体完整可读，真正大按钮是`btn_newGame`、对应`UILoadingComponent.btnNewGame`；运行时回调与屏幕映射仍待核，没有据静态默认值直接点按。
