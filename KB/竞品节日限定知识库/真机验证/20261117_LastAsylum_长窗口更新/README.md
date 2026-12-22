# Last Asylum：十分钟更新观察

目标：健康机短测已能开始下载更新，给同一版原包一次600秒窗口，确认更新后能到什么界面。

**结果：已进入首段新手剧情。** 任务`20261117-135529-6cd352`在SM-G9910 `R5CR30YEZ2F`上通过，600秒[真实原图](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/s21_long_outputs/out/after_cancel_600s.png)显示树林、城墙、Plague Doctor对话“What happened to this town?!”和“Tap to Continue”。没有输入或选择账号；本次Google可选取消按钮匹配0个，实际点按0次。没有点击游戏内继续，节日仍未到达；不据剧情截图单独证明服务器登录状态或完整资源已下载。

原包和设备与[60秒健康机对照](../20261117_LastAsylum_S21对照/README.md)相同，只延长观察时间。实跑666.665秒、19文件取回，passed/exit0，输入verify matches=true；新装应用已自动卸载、设备ready无job。[任务](job.json)、[核对](verify.json)、[释放](device-after.json)、[捕获策略](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/s21_long_outputs/out/capture_policy.json)。第三方登录面板未保存；末次图名准确标为600秒。

先前短测图显示资源下载`2.48/119.03MB`、Version`1.0.789`/App`1.0.108.108`；长窗口越过该更新界面进入剧情。旧平板的解析报错不能当游戏不可用结论。后续要继续到活动解锁等级，仍需核游戏内部对话/引导按钮的布局与绑定，不用截图试坐标。

输入：[input_s21_long](D:/gamelab_cache/_awm/20261117/last_asylum_smoke/input_s21_long)。旧输入与旧截图均保留供复核；没有改共享设置、Unity、beta或项目仓。
