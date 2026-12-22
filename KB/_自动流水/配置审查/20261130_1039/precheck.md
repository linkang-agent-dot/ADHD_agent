# X3 节日封包前机检 — Group 178 @ ebd72be686f37572c32c57ab24a96435588ce4f8

**BLOCK 274 · WARN 16 · OK 28**

读取基准：feature/fishing-early-d16-df-20261130 -> ebd72be686f37572c32c57ab24a96435588ce4f8；配置及Server代码均来自该tip，iGame仅GET。
本次范围：GroupId=178，共 **8** 个活动

| ID | 备注 | 活动名 | Type | IsOn | TC | Group |
|---|---|---|---|---|---|---|
| 10072106 |  | Text_FishingGame_EVENT | 501 | 1 | 0 | 178 |
| 10072107 |  | 钓鱼战令 | 22 | 1 | 0 | 178 |
| 10072108 |  | 鱼币兑换 | 13 | 1 | 0 | 178 |
| 10072109 |  | 每日补给 | 5 | 1 | 0 | 178 |
| 10072120 |  | 钓鱼图鉴 | 87 | 0 | 0 | 178 |
| 10072121 |  | 钓鱼排行 | 87 | 0 | 0 | 178 |
| 10072111 | 26黑五-钓鱼大师配套拼图；照海妖拼图 18 | 钓鱼拼图 | 18 | 1 | 0 | 178 |
| 10072113 | 钓鱼大师-前期服龄单服版(TC374901, | Text_FishingGame_EVENT | 501 | 1 | 374901 | 178 |

圈到本节日付费/链式包 **26** 个。

| | 检查项 | 结论 |
|---|---|---|
| 🔴 | BUG-01 历史单未转成检查 | 120 条 A/B 级历史单在复查项/清单/机检里都没有：逐条判「换个活动会不会再犯」，会就按 bug_library_by_type.md §3 写复查项或加机检，再重跑。BP通行证 X3NEW-3815 [A] 【线上问题】玩家连续登录天数由73天变为2天,VIP通行证天数由28天变为22天；BP通行证 X3NEW-3847 [A] 【线上问题】支付-万圣节幸运礼盒/至尊通行证购买时结账窗口报 "Error on；兑换集市 X3NEW-2771 [B] 【线上问题】英雄获取途径-佐伊(Zoe)信物获取途径指向Glory Summon；兑换集市 X3NEW-3287 [B] 【海上贸易港】兑换商店内「贸易商店」页签缺少红点提示；外显皮肤头衔 X3NEW-1116 [B] 【线上问题】付费购买「糖杖小红帽·弗莱彻」皮肤礼包，皮肤(Item_530300；外显皮肤头衔 X3NEW-1183 [B] 【集卡册】大收藏家头像框奖励无法获得；外显皮肤头衔 X3NEW-1353 [B] 【首充自选礼包】英雄皮肤获取途径位置的礼包与首充自选第3挡礼包购买需要互斥；外显皮肤头衔 X3NEW-1374 [A] 【线上问题】IAP支付模块-iOS玩家Pack19084($39.99刹那丰收)；外显皮肤头衔 X3NEW-1530 [B] 英雄本体+皮肤打包礼包：解锁时未主动弹出礼包界面，仅显示HUD；外显皮肤头衔 X3NEW-1531 [B] 英雄本体+皮肤打包礼包：点击礼包界面中的英雄或皮肤图片未弹出皮肤详情；外显皮肤头衔 X3NEW-1533 [B] 英雄本体+皮肤打包礼包：礼包内奖励道具排版样式需对齐海妖界面排版；外显皮肤头衔 X3NEW-1534 [B] 英雄本体+皮肤打包礼包：副标题硬编码中文，应从本地化配置表动态读取；外显皮肤头衔 X3NEW-1535 [B] 英雄本体+皮肤打包礼包：后续档位购买按钮未置灰，应按顺序解锁；外显皮肤头衔 X3NEW-1688 [B] 【英雄酒馆】换上皮肤后，拼图游戏玩不了了；外显皮肤头衔 X3NEW-1690 [B] 【玩家信息】玩家信息界面(UIPlayerInfo)角色形象不显示——有Spin |
| 🔴 | PACK-02 包存在性 | 白名单/PackList 引用了不存在的 Pack： 4903064 , 4903065 , 4903066 , 4903067 , 4903068 , 4903069 , 4903070 , 4903077 , 4903078 , 4903079 , 4903080 , 4903081 , 4903082 , 4903083 , 4903084  |
| 🔴 | PAY-A01 cumulative | 26个在售真金Pack，但范围内没有cumulative AO，无法计入本节日该类进度 |
| 🔴 | PAY-A01 daily | 26个在售真金Pack，但范围内没有daily AO，无法计入本节日该类进度 |
| 🔴 | PAY-B01 主玩法累充承接 | AO 10072106 Content=21219100：真金Pack 4903063,4903064,4903065,4903066,4903067,4903068,4903069,4903070,4903077,4903078,4903079,4903080,4903081,4903082,4903083,4903084,4903086,4903087,4903088,4903120,4903121,4903122,4903123,4903124,4903130,4903131；对应累充且纳入白名单/全局900无 |
| 🔴 | PAY-B01 主玩法累充承接 | AO 10072113 Content=21219100：真金Pack 4903063,4903064,4903065,4903066,4903067,4903068,4903069,4903070,4903077,4903078,4903079,4903080,4903081,4903082,4903083,4903084,4903086,4903087,4903088,4903120,4903121,4903122,4903123,4903124,4903130,4903131；对应累充且纳入白名单/全局900无 |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法: 9201070  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062012  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201077  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062013  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201038  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062014  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201039  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062015  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201040  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062016  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201041  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062017  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201042  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062018  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201043  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062019  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201044  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062020  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201045  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062021  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201046  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062022  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201047  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062023  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201048  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062024  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201049  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062025  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201050  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062026  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201051  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062027  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201052  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062028  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201053  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062029  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201054  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062030  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201055  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062031  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201056  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062032  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201057  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062033  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201058  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062034  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201059  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062035  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201060  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062036  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201061  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062037  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201062  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062038  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201063  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062039  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201064  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062040  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201065  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062041  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201066  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062042  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201067  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062043  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201068  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062044  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201069  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062045  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201092  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062046  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201093  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062047  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201094  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062048  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201095  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062049  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201096  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062050  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201097  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062051  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201098  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062052  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201099  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062053  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201100  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062054  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201101  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062055  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201102  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062056  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201103  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062057  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201104  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062058  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201105  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062059  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201106  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062060  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201107  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062061  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201108  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062062  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201109  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062063  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201110  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062064  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201111  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062065  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201112  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062066  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201113  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062067  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201114  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062068  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201115  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062069  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201116  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062070  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201117  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062071  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201118  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062072  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201119  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062073  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201120  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062074  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201121  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062075  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201122  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062076  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  9201123  |
| 🔴 | PAY-D00 回收格式 | AO 10072106 ItemRecycle格式不合法:  82062077 |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法: 9201070  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062012  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201077  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062013  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201038  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062014  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201039  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062015  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201040  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062016  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201041  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062017  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201042  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062018  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201043  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062019  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201044  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062020  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201045  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062021  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201046  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062022  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201047  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062023  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201048  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062024  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201049  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062025  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201050  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062026  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201051  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062027  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201052  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062028  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201053  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062029  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201054  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062030  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201055  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062031  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201056  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062032  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201057  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062033  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201058  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062034  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201059  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062035  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201060  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062036  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201061  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062037  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201062  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062038  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201063  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062039  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201064  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062040  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201065  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062041  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201066  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062042  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201067  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062043  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201068  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062044  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201069  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062045  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201092  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062046  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201093  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062047  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201094  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062048  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201095  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062049  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201096  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062050  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201097  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062051  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201098  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062052  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201099  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062053  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201100  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062054  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201101  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062055  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201102  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062056  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201103  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062057  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201104  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062058  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201105  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062059  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201106  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062060  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201107  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062061  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201108  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062062  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201109  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062063  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201110  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062064  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201111  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062065  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201112  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062066  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201113  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062067  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201114  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062068  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201115  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062069  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201116  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062070  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201117  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062071  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201118  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062072  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201119  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062073  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201120  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062074  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201121  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062075  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201122  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062076  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  9201123  |
| 🔴 | PAY-D00 回收格式 | AO 10072113 ItemRecycle格式不合法:  82062077 |
| 🔴 | PAY-F00 数据未核 | iGame分页不完整/重复页，拒绝按最近300条报缺单 |
| 🔴 | SKIN-01 皮肤展示 SBS 非空 | DK_Video 未注册或文件缺：<br>100890 无价之约·克里斯塔尔 → DK_video_100890<br>101190 初酿之誓·哈珀 → DK_video_101190<br>104790 海誓山盟·艾琳娜 → DK_video_104790<br>100490 海誓山盟·鲁比 → DK_video_100490<br>101403 翡翠大学士·柳柳 → DK_video_101403<br>104005 猎魔女侯·爱莉希雅 → DK_video_104005<br>104290 海誓山盟·夜玫瑰 → DK_video_104290<br>104390 海誓山盟·凌霜 → DK_video_104390 |
| 🔴 | TITLE-02 铭牌三图 DK_np_* | 342 并肩入林 缺 DK_np_342,DK_np_342_other,DK_np_342_map<br>327 海誓之约·鲁比 缺 DK_np_327,DK_np_327_other,DK_np_327_map<br>343 夜色玫瑰 缺 DK_np_343,DK_np_343_other,DK_np_343_map<br>344 收势之后 缺 DK_np_344,DK_np_344_other,DK_np_344_map<br>345 海誓之约·哈珀 缺 DK_np_345,DK_np_345_other,DK_np_345_map<br>346 海誓之约·克里斯塔尔 缺 DK_np_346,DK_np_346_other,DK_np_346_map |
| 🔴 | TITLE-04 铭牌道具文案 | 铭牌道具名/描述写成「头衔」：<br>82059 海誓之约·露娜<br>82060 海誓之约·尼西斯<br>82058 海誓之约·阿什顿<br>82145 海誓之约·哈珀<br>82144 海誓之约·克里斯塔尔 |
| 🟡 | AO-01 IsOn=1 | IsOn≠1 ⇒ 整行不导出。确认是有意下架；☠ 63 类「配好暂不上架」靠删 PackTypeInfo 行，IsOn=0 拦不住商城入口：10072120,10072121 |
| 🟡 | AO-03 合服屏蔽 | shield 为空（现行政策=节日活动一律 1；历史上被错误改动冲空过三次）：10072107,10072108,10072109,10072120,10072121,10072111,10072113 |
| 🟡 | AO-04 顶部展示道具 c33 | 组内出现 3 种取值，逐个确认不是上期残留：9201070 \| 9201077→10072106,10072113；9201077→10072108；9201070→10072111 |
| 🟡 | AO-07 入口排序 | Priority 重复（同值时按 AO 号升序，新活动会掉到组末）：99999→10072106,10072120,10072121,10072113 |
| 🟡 | AO-08 活动图标 复用 | 多个活动共用同一张图，玩家分不清入口：DK_FishingGame_Tab_main_20261016→10072106,10072120,10072121,10072113 |
| 🟡 | AO-09 需单独提 iGame 单 | TC 空且无绑定行 ⇒ **必须逐个出现在提单清单里**，漏一个该活动就不开：10072106,10072107,10072108,10072109,10072120,10072121 |
| 🟡 | AO-10 禁止单独提单 | 在 ActvGroupSchedule 的 **ActvID 列**里（＝子活动），由宿主带开，**单独提单会双开**：10072111 |
| 🟡 | AO-10b 宿主必须提单 | 在 **MainActvID 列**里（＝宿主），它带着子活动一起开 —— **漏提单会连同它下面所有子活动一起不开**：10072106,10072113 |
| 🟡 | AO-11 自带 TimeCycle | 这些活动靠 TC 自动开，**封包前必须核 TC 的起止时间是本期而不是上期残留**：10072113 |
| 🟡 | CODE-01 上期活动ID硬编码 | 未提供 --client 或 --prev-id，跳过（换皮必查） |
| 🟡 | ENTRY-01 入口链路 | MainEntrance 与 Calendar 都空 ⇒ 入口不走 AO 这两个字段，确认它走哪条链路（商城 PackType / 宿主界面 / 自有面板），真机点一次：10072106,10072107,10072108,10072109,10072120,10072121,10072113 |
| 🟡 | PAY-B02 daily配套 | AO 10072106：[] |
| 🟡 | PAY-B02 daily配套 | AO 10072113：[] |
| 🟡 | PAY-B04 上期对比未核 | 未传--prev-group，缺上期同玩法对比；不据此报完全覆盖 |
| 🟡 | PRICE-03 档位分布 | 逐档核「显示价 = 真实 IAP 价」（id↔金额非顺序，克隆最容易继承错档）：$19.99×1　$4.99×1　$49.99×1 |
| 🟡 | TITLE-03 NameplateDeco 登记 | sMapBorder/sNodeExpand 未登记（走默认外扩，装饰可能被压/裁）：342,327,343,344,345,346 |
| ✅ | AO-02 MailID 兜底 | 非 Type8 活动 MailID 全部已填 |
| ✅ | AO-05 道具回收 c44 冲突 | 无「同源道具、不同转换目标」的冲突 |
| ✅ | AO-06 规则文本独占 | RuleTips 未与组外活动共用（通用规则 1017/15007 已豁免） |
| ✅ | AO-08 活动背景 复用 | 无复用 |
| ✅ | ATLAS-01 图集分页族一致 | 各分页族收录与文件夹一致 |
| ✅ | BG-01 活动背景尺寸同类一致 | 本期背景与同类往期一致 |
| ✅ | BIND-01 绑定意图 vs 实际 | 无「备注称绑定但实际没绑」的活动 |
| ✅ | BP-01 BP 档位行 id=组×100+等级 | 1813 行全部满足 id==组×100+等级 |
| ✅ | BP-02 BpFund 档位行 id=组×100+等级 | 160 行全部满足 id==组×100+等级 |
| ✅ | ENTRY-02 HUD 入口有图标 | 有 HUD 入口的都配了图标 |
| ✅ | ENTRY-03 日历背景 | 上日历的都配了背景 |
| ✅ | EX-01 兑换 SKU 排序 | 16 行 Sort 均已显式填写 |
| ✅ | I18N-01 活动名/描述 key | 8 个活动的 ActvName/Desc key 齐全 |
| ✅ | I18N-02 逐语言完整 | 命中的 key 16 语无空列 |
| ✅ | PACK-01 阶梯礼包商城入口 | 本节日无 ActvType=63 活动 |
| ✅ | PACK-03 主数据名尾空格 | 无尾空格 |
| ✅ | PACK-04 名字源文残留 | Name 源文无上期节日词 |
| ✅ | PACK-05 主数据名为空 | Name 全部已填 |
| ✅ | PACK-06 永久售卖窗 | 无 6001 永久窗 |
| ✅ | PACK-07 礼包名 i18n | 礼包名 key 齐全 |
| ✅ | PAY-B02 bp配套 | AO 10072106：[{"ao": "10072107", "evidence": "实际奖励含主玩法消耗道具9201070"}] |
| ✅ | PAY-B02 bp配套 | AO 10072113：[{"ao": "10072107", "evidence": "实际奖励含主玩法消耗道具9201070"}] |
| ✅ | PAY-B03 上期同玩法差异 | AO 10072106：[] |
| ✅ | PAY-B03 上期同玩法差异 | AO 10072113：[] |
| ✅ | PAY-E00 读取基准 | 全部配置及Server代码读取固定commit ebd72be686f37572c32c57ab24a96435588ce4f8；不读取工作区作为存在性依据 |
| ✅ | PRICE-01 价格档位存在 | 26 个包的价格档位全部有效 |
| ✅ | PRICE-02 既不卖钱也不卖钻 | 付费包都有价 |
| ✅ | TITLE-01 Category 只许 1/2 | 全部为 1/2 |