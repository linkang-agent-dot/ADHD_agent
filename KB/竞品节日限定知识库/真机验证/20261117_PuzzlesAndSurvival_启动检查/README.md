# Puzzles & Survival：安装与版本下载超时

目标是补原包实机入口证据，未进入节日。

从gamelab观察到的APKPure来源XAPK取包，压缩包550,896,790字节、下载59.806秒。保留原压缩包并解出三split，合计550,372,771字节；全部AXML版号为`com.global.ztmslg / versionCode369`，base版名7.0.299，ABI与资源split齐全，未重签名。

借前健康SM-G9910 / Android14空闲，任务`20261117-155159-96ae17`。已目视[游戏前台原图](D:/gamelab_cache/_awm/20261117/pns_smoke/live_before.png)：弹窗“Failed to connect to server. Reconnect now?(versionTime:下载超时)”，按钮Confirm。未点Confirm、未输入/选择账号、游戏内点按0次；未到登录/主城/活动，不以此证明服务器普遍故障。

看到边界后主动取消，平台实际状态**cancelled**、退出-1、运行161.277秒，不声称脚本passed或游戏可用。输入verify真，自动卸载`com.global.ztmslg`，设备ready无job。见[状态](job.json)、[verify](verify.json)、[清理](cleanup.txt)、[释放](device-after.json)、[观察范围](observation.json)。没有取回取消任务的诊断包；只保留租约核对和原生敏感字段筛查后的游戏原图。

原始输入、XAPK、分包和回执在[D盘](D:/gamelab_cache/_awm/20261117/pns_smoke/)，版本来自`manifest_0.json`至`manifest_2.json`，提取CRC/原件指纹在`apk-set-evidence.json`。不保存账户、登录信息或Key。

[历史节日拆解](../../PuzzlesAndSurvival/节日限定拆解.md)与此前公开视频证据继续保留；本次无法进入游戏，不能据启动图给历史活动补“当前线上已验证”。后续可从同包版本下载URL和请求错误查起，先只读诊断，不改共享网络、不盲目重装。
