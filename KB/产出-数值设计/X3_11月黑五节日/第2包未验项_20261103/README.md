# 黑五第2包未验项 · 11-03验收入口

> **iGame只读提单盘点**：[黑五iGame提单总表](../iGame提单总表_20261103.md)，含39个主题明确AO、4个钓鱼关联候选、自动子活动及待定日期；生产951条可见活动记录无匹配，未提交草稿/DEV未查。没有提单或改活动。


> **11-03钥匙流通补核：** 唯一消费福箱计划11-19结束，抢购11-21～22仍卖钥匙，后续福箱未定；详见[可用性、所有引用和两个换算候选](3733配置草案/万圣8208对照_黑五3733草案.md#11-03补核11-2122卖的黑五钥匙能否使用)。只读发现，未改配置/MR。老虎机16:53已回交leader，录屏等待leader正式转交本窗口。




> **3733最新状态：用户授权先合后测，!4985已合入，实机待共享窗口。** 合并 `8914a697cac9`，合后6表SHA回读一致。已向老虎机owner申请交接，并向leader报告等待；未开始录屏、不声称实机通过。详见[合入与等待回执](3733配置草案/共享短窗等待_合入后.json)。


> **16:04追加任务已交WIP草案：[!4985](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4985)，未合入。** 3733按万圣8208原值新增配置、本地导表exit0、独立18/18通过；详见[万圣逐项对照及Skin15三候选](3733配置草案/万圣8208对照_黑五3733草案.md)。下方缺配置结论对应df11主线，草案尚未合入；其余实机继续排老虎机之后。




用户关心：11-04包哪些能交、哪些会缺入口或奖励、哪些还必须进游戏确认。





**本轮已完成离线核验与本地导表，未完成实机。** 只读源为 `origin/dev_festival_11@4a4773cda15afb5c4947e856bc80015a2756b3a0`，隔离WT `D:\X3Worktrees\bf-wave2-audit-20261103`。没有修改/提交任何业务配置、代码、资源；自动安装hook的4个文件变动保留，未提交。





## 每项结论





|项|结论|关键证据|


|---|---|---|


|3767返场阶梯|**通过：静态/导表；要实机**|AO106111/106112→Chain907/908→Pack19408–19413→Reward15901701–15901706；两套各三档$49.99、限1；100652–100656均覆盖六包|


|3733限时抢购|**有问题：黑五配置未接**|全量Type84活动只有马戏/周年/万圣；FlashSale只有8202/8205/8206/8208/8209，没有本期黑五AO、货架或包组|


|3733累计购买阶段奖（单列）|**有问题：黑五未配；代码要实机**|服务端/UI阶段逻辑已在；只有8208万圣A配置3/6/10与奖励302/2022/100，不能当作黑五已经接入|


|Skin15|**有问题：获取途径仍万圣ICON；要实机**|FurnitureSkin1001015＋2001020＋3001016→Pack211173；AO105609→Visit5610；ItemObtain101119跳转正确，ObtainIcon仍halloween_icon_7|


|丰收神殿Skin1025|**通过：静态/导表；要实机**|预购D0 Reward15921904→Item81158→UseParameter1025/1/-1→DK_Homeland_thanksgiving，模型/DK/meta引用存在|


|活动中心外框、HUD|**通过：静态/导表；要实机**|组168/173的Top/Bottom/Exit/Light/Dark均感恩节；168火鸡入口、173黑五大富翁入口，无万圣键|


|预购罗盘|**通过：静态/导表；要实机**|106911.ExpiredItemReplace=1242,4,15921908；D3钥匙125→31罗盘、D14钥匙60→15；仅当没有仍回收1242的活动在跑|


|卡111 L2-L6|**通过：静态/导表；要实机**|组1041六级1/3/6/12/20/20张；L2–6依次剧情1/私密面/剧情2/动态1/动态2；额外61、从零总62；两段12行剧情存在|





静态详情、原行与源SHA见 [static_audit.json](static_audit.json)。11张本地bytes已解析；六包白名单反向索引各为629/632/630/631共4组、无重复（100652/100653共用629，所以不是重复5次计点）。36个本范围DK的Display/Path/meta GUID及目标文件被Git跟踪均通过；这不证明DLC已下发或实机已加载。





## 发现的问题：只列方案，不改





|问题|建议修法|影响分支/范围|


|---|---|---|


|df11无黑五Type84活动及专属ActvFlashSale货架/阶段奖；仅8208万圣A启用3/6/10|从最新df11新修复分支补黑五专属AO/FlashSale/PackGroup/Pack/Reward与阶段阈值奖励；明确同窗与付费包后补100652..100656白名单，需用户定投放数值，不借旧万圣行冒充|origin/dev_festival_11 @4a4773cda15afb5c4947e856bc80015a2756b3a0；尚未应用|


|ItemObtain101119仍指DK_img_Activity_halloween_icon_7；跳转105609正确|用户确认后只改ItemObtain101119.ObtainIcon为本期活动一致的DK_icon_global_bf_invitation，先核登记/尺寸，不改跳转和投放|origin/dev_festival_11 @4a4773cda15afb5c4947e856bc80015a2756b3a0；尚未应用|





返场两AO的GroupId/TimeController为空并不直接判BUG：ActivityChainPackCondition明确无通用活动页，由礼包/商城链式入口负责。尚需真实活动部署后核关闭找回与持续时长；不能仅因没挂168而要求随意补组。





## 本地导表：本轮新鲜证据





```text


命令：C:/Python314/python.exe -X utf8 ExportTable.py


cwd：D:/X3Worktrees/bf-wave2-audit-20261103/gdconfig/Tools/table_exporter


commit：4a4773cda15afb5c4947e856bc80015a2756b3a0


环境：X3_CLIENT_ROOT、CLIENT_PATH均指该WT/client


起止：2026-11-03T15:52:03.359721+08:00 → 2026-11-03T15:54:45.528701+08:00


exit code：0


错误：0；protoc / 16语言 / MD5 三签名齐


警告：343条；protoc未使用import，以及稀疏WT缺会所素材目录而跳过该检查


产物：D:/X3Worktrees/bf-wave2-audit-20261103/gdconfig/temp_dev


```





[完整日志](ExportTable.log) · [机器结果（含所有警告）](export_result.json)。导表检查覆盖配置与本案纪念卡DK真源；会所素材未覆盖，不能称全客户端资源验收。未跑GenCSharp、未灌共享client/本地服、未排Jenkins。





## 共享Unity与本地服：已排队





current_owner读到01a19b0c，已send申请排在老虎机之后，尚未获交接。进程快照确认Game3080/Map3081/Center65及现有Unity在用；本窗口没有开桥、GM、起停服或修改live。详见[runtime_wait.json](runtime_wait.json)。





实机逐项清单：[runtime_acceptance_queue.json](runtime_acceptance_queue.json)。每个主题需连续实机MP4＋步骤/服务端到账及重登证据；此前10-27截图和40铲Lv1片仅作历史参考，不覆盖此次待验。





## 接手与复跑





```text


python -X utf8 audit_scope.py D:/X3Worktrees/bf-wave2-audit-20261103 <本目录>


python -X utf8 run_local_export.py


```





audit_scope.py复用本分支官方TsvSheet读取多行TSV，并以RewardID（非序号ID）追组。先本地导表再跑audit；源换版后必须核WT/HEAD并重新取source_snapshot，旧源码指纹不能代表新源。发现问题不自动修；等leader转用户拍板再安排对应分支。临时WT保留不删。





未做：实机/GM/录屏、3733正式配置与数值、Skin15图标修正、任何提交/合入/主仓写入/master/远端热更/iGame/DLC。


