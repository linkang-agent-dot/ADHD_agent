# Last Z 动态外显续取证

目标：从正常原客户端进入免费可见的主城、主城特效或行军预览，取得可接库MP4；启动/更新页不当成外显完成。

## 当前状态

- **12:31本轮已收尾：** 观察job为passed/exit0，但15分钟后仍Loading，动态外显新增0。已fetch原证据：安装前不存在、安装Success、versionCode3127，双安装时间均`2026-11-19 12:10:08`、时区`+0800`，落在原job安装窗口内。限定清理job `20261119-043104-6e92ca`重新逐项精确匹配后卸载，仅本轮`com.readygo.barrel.gp`；exit0/Success、`pm path`为空、其它应用集合不变。证据`D:\gamelab_cache\_awm\20261119\lastz_dynamic\cleanup_results\out\owned_cleanup.json`。S21登记12:31:41释放，后台当时ready无job。旧APK及全部取证文件保留。
- 下文是本轮执行过程；不再等待相同旧包Loading，不把passed当登录或外显成功。下一次需要可继续使用的原签名版本或明确的正常可见入口。

- job `20261119-040844-33ca4c`，mac13 / S21 `R5CR30YEZ2F`；本窗口登记至12:33。输入与旧三split均为原签名`com.readygo.barrel.gp / 1.250.728 / 3127`，本地未新下载APK；硬链接复用1,992,766,051字节原缓存，实际仅同步7KiB脚本。
- 新输入：`D:\gamelab_cache\_awm\20261119\lastz_dynamic\lastz_946aec9dec3c`；workspace=`gamelab-lastz-dynamic-20261119`；fingerprint=`1838ea8cb7ea3109ec407deb3b61ace3a6e6caf2a2032251f66944b0f8fd0f04`。唯一输出tag同目录名；原11-17输入及其指纹未改。
- 原runner先核目标包不存在，才安装并启动；预存目标包会退出42，不覆盖或打开未知账号。安装Success、版本及双安装时间戳写在远端`out/lastz_946aec9dec3c/`；在最终fetch前，不编造具体安装时间。
- 已收到PROBE_CHECKPOINT：当前为本游戏Unity Surface，初始画面可安全保存。12:12原屏仍为更新建议，右上显示App 1.250.728(3127)、Res 2116.2397。
- 按当前可见X位置请求一次关闭后，下一次前台检查为`com.android.vending`；没有保存商店画面、没有操作商店按钮或账号。这里只记录顺序，不将其直接判为“X必然打开商店”。随后一次正常系统Back返回Last Z，更新提示已不在，当前仍为Loading画面；**未到主城/外显，不称登录或皮肤通过。**

## 本轮证据

静图及操作均在`D:\gamelab_cache\_awm\20261119\lastz_dynamic\`：

- `lastz_step_1212.png` / `.meta.json`：更新建议和包名前台守卫。
- `lastz_close_x_1213.json`：关闭X的实际请求位置及操作前图片SHA。
- `lastz_step_1213_after_close.meta.json`：外部商店前台，privacy_check_safe=false，未取屏。
- `lastz_store_return_back_1214.json`：一次系统Back，未输入账号或购买。
- `lastz_step_1214_after_back.png` / `.meta.json`：回到游戏Loading，无更新弹窗。

## 继续与归还

等正常Loading结果，再取新屏；只在本job仍占原S21、包名前台匹配、无原生账号字段时操作。不得从旧图盲点；外部商店只做返回，不代填年龄或账号，不点GO。

本次使用`--device-keep-apps`仅保留新建的我方临时安装以供续测；必须fetch原“安装前不存在+Success+版本+双安装时间/时区”证据，后续先核严格归属，再续测或限定清理。不能覆盖/卸载任何未知预装包。普通job结束会force-stop本游戏，平台设备租约结束；本地登记仍须按时释放。

没有改设备网络，没有Editor/Unity/项目仓/iGame操作，没有重签名或变更版本检查。已有原包静态报告的datatable2408与这里Res2116.2397分开保留，不据此绑定同版资源或活动开启。
