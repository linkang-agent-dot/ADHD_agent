# Last Z：原包启动与更新建议

本轮要确认原包能到哪一步，尚未实测节日界面。

健康机SM-G9910 / Android14。gamelab原始三split均为`com.readygo.barrel.gp / 1.250.728 / versionCode3127`，合计1,992,766,051字节（约1.86GiB），未重签名。大资源分包下载209.03秒；平台任务安装及观察共742.762秒，其中计划观察600秒。

任务`20261117-153027-e1715d`实际passed、exit0；这里表示脚本安装/观察结束，**不表示进入游戏或节日**。`awm verify matches=true`，自动卸载该应用，设备ready无job。见[任务](job.json)、[输入核对](verify.json)、[清理](cleanup.txt)、[释放](device-after.json)。

已目视核对[600秒原图](D:/gamelab_cache/_awm/20261117/lastz_smoke/outputs/out/after_cancel_600s.png)：App Ver1.250.728(3127)，Res Ver2116.2397；弹窗建议前往Google Play更新，带关闭X及GO。这轮未操作关闭X，也未执行原计划的一次系统返回键（计划执行时任务已结束并清理），因此能否关闭、关闭后能否继续均未证，**不称强制更新**。无账号输入/选择、游戏内点按0次。

原始输入与下载回执：[D盘缓存](D:/gamelab_cache/_awm/20261117/lastz_smoke/)。三包清单、清单版号与SHA在`apk-set-evidence.json`；没有把账户或认证Key写入文件。原生UI仅暴露Unity Surface，不能据此定位游戏内部X按钮。

包内历史[节日拆解](../../LastZ/节日限定拆解.md)来自datatable2408；本轮画面资源2116.2397，二者分别保留。圣诞训练营静态主城门槛10级，不能把当前启动截图当活动在线证据。后续应先核同包关闭按钮绑定/布局，或经正常系统返回验证后再推进。
