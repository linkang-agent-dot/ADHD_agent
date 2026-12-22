# Last Z：一次系统返回的实际结果

目标：验证带X的更新建议能否经正常返回关闭。**实际一次Back弹出“Exit the game?”，没有证明关闭建议后能继续游戏。**

复用前次完整原包输入与workspace，0字节上传，输入fingerprint仍`a52ca1f68927bbe22c6140374b98df0d8c01f9b7c43130a9d8c604e381815caa`。健康SM-G9910借前ready，任务`20261117-155832-66543c`。App1.250.728(3127)，资源2116.2397。

租约与游戏前台重新核对后，已目视[操作前更新建议](D:/gamelab_cache/_awm/20261117/lastz_smoke/back_before.png)。只发出一次`awm device key R5CR30YEZ2F back`，CLI退出0、没有takeover；随后安全筛查并取回[操作后退出确认](D:/gamelab_cache/_awm/20261117/lastz_smoke/back_after.png)。[一次请求留痕](D:/gamelab_cache/_awm/20261117/lastz_smoke/back_action.json)。

没有按Confirm/Cancel或X，没有进入商店或填写年龄/账号，没有修改版本检查逻辑。系统Back与游戏X按钮不是同一个绑定；本次不能代替X的验证，也不据此认定强制更新。

观察完成即主动取消并释放，实际**cancelled/-1/244.207秒**。输入verify真，自动卸载`com.readygo.barrel.gp`、设备ready无job；见[实际状态](job.json)、[verify](verify.json)、[清理](cleanup.txt)、[释放](device-after.json)、[观察](observation.json)。没有取回取消任务诊断包。原包细节见[首轮启动](../20261117_LastZ_启动检查/README.md)。下一步先核同包X的绑定/布局再操作，不重装试点。
