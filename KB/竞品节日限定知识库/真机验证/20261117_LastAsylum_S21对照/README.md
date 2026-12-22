# Last Asylum：健康设备同包对照

目标：只更换设备，检查首台SM-T860的异常环境是否影响同版竞品启动，不改手机设置或游戏包。

结果：任务`20261117-134929-89f0f3`通过，设备SM-G9910 / Android14 / `R5CR30YEZ2F`。实际[60秒原图](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/s21_outputs/out/after_cancel_60s.png)显示正在下载更新资源`27/628，2.48/119.03MB`，画面Version`1.0.789`、App Version`1.0.108.108`。本次截图未再见host解析错误，但仍未进入游戏/游客/节日，不能宣称所有联网问题已修复。

远端129.031秒，19文件取回，输入verify matches=true，任务后已自动卸载、设备ready无job。见[任务](job.json)、[输入核对](verify.json)、[释放](device-after.json)。借前ready，且[只读检查](../设备环境_20261117.md)已核当前时间、两个域名能解析。原包仍为`com.phs.global 1.0.108(108)`原始四split，总计542,309,063字节，与[首次测试](../20261117_LastAsylum_最小用例/README.md)相同APK字节。两设备的系统版本/语言等环境同时不同，不将结果严格归因于单一时钟或DNS变量。

新输入：[input_guest_s21](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/input_guest_s21)。保留旧任务输入供指纹复核，另建目录；唯一交互仍为按新鲜原生树关闭可选Google登录，未输入或选择账号。第三方登录面板、原生密码/邮箱字段出现时不保存截图；仅允许游戏前台的安全画面。

后续：给同一健康机留一次更长的更新观察窗口，减少短测卸载导致下载反复归零。设备时间/DNS正常不等于游戏已可登录，仍以实际画面为准。
