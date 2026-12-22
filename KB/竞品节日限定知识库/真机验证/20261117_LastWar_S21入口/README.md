# Last War：健康机源布局入口核对

目标：先核同包真实布局/绑定，再在当前健康机画面上验证单一新游戏入口，不按截图试坐标、不选账号入口。

**结果：实际停在年龄验证页，未代填年龄，游戏内部点击0次。** [当前原图](D:/gamelab_cache/_awm/20261117/last_war_smoke/live_before.png)显示AGE VERIFICATION、年龄为`-`、Next灰色。不是目标Start Game状态，因此不执行投影点击。本轮暂跳过该入口，继续其他竞品；不把年龄门槛说成强制账号或“没有游客模式”。

任务`20261117-150532-2b5d68`，SM-G9910 / `R5CR30YEZ2F`，借前ready。观察到边界后主动取消以释放设备；平台实际状态**cancelled**、退出-1、运行324.888秒。不是passed，不声称已入游戏。`awm verify matches=true`，自动卸载`com.fun.lastwar.gp`，设备ready无job，见[原任务状态](job.json)、[输入核对](verify.json)、[释放](device-after.json)、[清理日志](cleanup.txt)、[实际观察及取消原因](observation.json)。没有取回取消任务的诊断包，图为安全游戏前台实时原图；不保存第三方账号面板。

源证据见[布局/绑定研究](../20261117_LastWar_启动检查/开始按钮_布局与待证.md)、[同APK主程序集字节核对](D:/gamelab_cache/_awm/20261117/last_war_smoke/managed_origin_verified.json)、[画布参数](D:/gamelab_cache/_awm/20261117/last_war_smoke/canvas_scaler_parameters.json)。CanvasScaler字段顺序按同包UnityEngine.UI的SerializeField属性核出，未把运行时缓存字段当序列化值；参考810×1440、Expand，按钮锚底居中、250偏移、300×128，根运行时scale=1并四边stretch，底部safeArea为0。

已核本次物理显示、原生Unity Surface和SurfaceFlinger活动buffer/输出frame均为1080×2400，无旋转。[实时几何](D:/gamelab_cache/_awm/20261117/last_war_smoke/live_stage_geometry.json)。按源布局可计算候选触点，但当前年龄面板覆盖，不满足开始页条件，**没有用截图换点或尝试Next**。后续只有入口前置条件与真实信息齐备、画面吻合时才可继续；本轮不证明游客/服务器登录/节日可用。

输入：[input_live](D:/gamelab_cache/_awm/20261117/last_war_smoke/input_live)，控制源在`projection-source.json`；自动观察脚本不含游戏内点击。程序祖先链变化即停ADB，shell父进程变化即不执行退出force-stop，避免worker重启后继续动作；该守卫不替代平台租约。任务结束核清理释放。
