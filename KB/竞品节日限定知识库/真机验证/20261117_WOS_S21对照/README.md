# WOS：健康设备更新对照

目标：相同1.33.9(304)三split，更换到时间/DNS已核正常的SM-G9910，检查能否越过首台设备的更新失败。

**最新结果：健康机可显示更新通知，但旧版必须下载新版才能继续。** 恢复任务`20261117-142315-50440e`通过，212.160秒、8文件取回，[180秒原图](D:/gamelab_cache/_awm/20261117/wos_smoke/s21_permission_outputs/out/after_recovery_180s.png)显示`1.33.9.1`及major new update提示。未点游戏内Update/应用商店、未输入/选择账号、未进入主城或节日。

原任务`20261117-141033-f324b9`在worker重启时被标为**lost**，不得升级为passed。平台报`worker mac13 no longer reports the job (restarted?)`；host日志写明result unknown。随后用原快照只读收集任务`20261117-141757-c237cc`恢复17文件，日志确认源同步0写入/0删除/6 unchanged，无手机借用。恢复文件显示原安装前目标包不存在、安装Success；本机脚本曾继续结束，但这不替代平台原任务状态。

原图未产生的原因：当时前台为Samsung原生权限面板，保护策略拒绝保存系统/账号面板，控件树只留脱敏字段。后续设备重新空闲时，先比对包名、versionCode304、首次安装/最后更新时间仍在原任务窗口，才恢复本次应用。恢复时权限面板已不在前台，**实际权限拒绝0次，Google取消0次**，未把计划点按说成已执行。

恢复结束后只卸载本次原先不存在的`com.gof.global`，`pm path`为空、退出0且Success；设备ready无job。见[归属证明](D:/gamelab_cache/_awm/20261117/wos_smoke/s21_permission_outputs/out/ownership.json)、[限定清理](owned-cleanup-reviewed.json)、[恢复任务](job.json)、[输入核对](verify.json)、[设备释放](device-after.json)。APK和截图原件均保留D盘，没有删除工作文件。若worker祖先进程在执行中变化，恢复脚本停止ADB操作，避免失租后继续控制。

原包共893,018,381字节，与[旧平板首测](../20261117_WOS_启动检查/README.md)的三APK完全复用；来源、同版manifest和指纹在首测报告。输入由通用`scripts/awm_prepare_observation.py`从已验证集合生成，[准备记录](D:/gamelab_cache/_awm/20261117/wos_smoke/input_s21-preparation.json)，目录[input_s21](D:/gamelab_cache/_awm/20261117/wos_smoke/input_s21)。仅改观察设备、时长和账号面板保护；不改游戏包或共享手机设置。

当前缺口是可继续使用的新版安装包；不把健康机上的强制更新与旧平板DNS失败合成一个故障，不与独立raw_1.34.19资源混为同版。先查gamelab已有目录；未得到新包前不重复装旧版。
