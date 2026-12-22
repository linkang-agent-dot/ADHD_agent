# WOS 真机启动检查

目标：验证 P0 WOS 可安装原包的启动边界，补充与静态拆解分开的实机证据。

结果：三split安装与启动成功，但版本检查时报“下载更新文件失败，请重试”，未进入登录、主城或节日。画面右上角实际显示`1.33.9.1`，AndroidManifest为`1.33.9(304)`，两种标识均保留，不自行视为热更成功。

任务`20261117-134019-f9385e`，远端132.416秒，19文件取回，passed/exit0、输入verify matches=true，自动卸载`com.gof.global`，设备`R52N91BQZ0X`已ready无job。[原图](D:/gamelab_cache/_awm/20261117/wos_smoke/outputs/out/after_cancel_60s.png)、[任务](job.json)、[核对](verify.json)、[释放](device-after.json)、[清理日志](cleanup.txt)。没有输入账号、点击重试或联系GM。该错误不直接证明整机断网或游戏停服，网络原因待只读检查。

## 原包

gamelab实际[APK目录](D:/gamelab_cache/_awm/20261117/wos_apk_2133.json)列`base.apk`、`split_config.arm64_v8a.apk`、`split_game_asset.apk`。三者AndroidManifest均为`com.gof.global / versionCode304`，主包`versionName=1.33.9`；合计**893,018,381字节**。ABI split声明`base__abi`，主包要求该类型，资源split为`game_asset`。没有重签/合并。

- 主包复用11月16日同一gamelab URL的本地原件，19,396,416字节，[原回执](D:/gamelab_cache/wos/probe_20261116/base.apk.receipt.json)；本次重新读取manifest。
- ABI split32,917,291字节，下载2.676秒；资源split840,704,674字节，下载90.876秒。均为HTTP200原路径。
- [三split校验与指纹](D:/gamelab_cache/_awm/20261117/wos_smoke/apk-set-evidence.json)、[base manifest](D:/gamelab_cache/_awm/20261117/wos_base_inspection.json)、[ABI manifest](D:/gamelab_cache/_awm/20261117/wos_abi_inspection.json)、[资源manifest](D:/gamelab_cache/_awm/20261117/wos_asset_inspection.json)。

该安装包与白天独立`raw_1.34.19`资源目录是不同版本；本轮不拼表、不把1.33.9启动图当1.34.19资源验证。实际任务若联网热更，也须以画面/文件证据另记，不能靠旧包名推断。

任务计划：一台空闲安卓、目标包已存在则退出；安装三split、准确resolve launcher、启动、原图取回，仅在新鲜原生UI中出现唯一Google可选取消按钮时关闭一次。不填/选择账号、不改网络、不保留应用，完成后核释放。
