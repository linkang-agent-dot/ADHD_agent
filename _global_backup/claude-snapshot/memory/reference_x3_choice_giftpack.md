---
name: reference-x3-choice-giftpack
description: X3「三选一礼包」（霍普金斯奇遇）全链路 ID 台账 + 一次「被合并冲了」的排查结论
metadata:
  type: reference
---

# X3 三选一礼包（=首充三选一 / 霍普金斯奇遇）全链路 ID 台账

客户端叫法多（三选一 / 首充三选一 / Pick Only One），但**只有一套配置**，2026-06 蒋华亮建的：

| 层 | 表 | ID |
|----|----|----|
| 活动 | `ActvOnline__ActvOnline` | **109002** 霍普金斯奇遇，ActvType=**64**（客户端 `ActivityConst.TRIGGER_TYPE_CHOICE_GIFT_PACK`），TimeCycle=3001 |
| 商城页签 | `Pack__PackTypeInfo` | **2025003**，MallType=**11**（客户端 `GiftConst.MALL_TYPE_CHOICE_GIFT_PACK`），Packs=2025003\|2025004\|2025005\|2025006 |
| 礼包 | `Pack__Pack` | **2025003**(4.99) / **2025004**(9.99) / **2025005**(99.99) / **2025006**(一键购买 99.99)；col14=5 col15=可见服列表 |
| 奖励 | `Reward__Reward` | RewardID **825327/825328/825329/825330**（对应上面四包，行号 25267-25408 段） |
| 入口 | `Pack__Pack` **19078** | 海风旅者·霍普金斯常驻包，col14=5 col15=`2025003\|2025004` |
| 道具获取 | `ItemObtain` | **100401** → Pack 2025005 |
| 周期 | `TimeCycle` | **5917** 注册开启、持续 14 天、不循环 |
| 无绑定 | `ActvGroup` / `ActvGroupSchedule` | 都查不到 109002 ⇒ 触发型常驻，不用提上线单 |

⚠️ `Reward` 24834-24850（RewardID 291310-291314）备注里也写着"首充三选一礼包-4.99/9.99/99.99"，**那是推币机翻倍门模板行的假标签，不是三选一的奖励**——别被名字列骗（Reward 名字列本来就是自由文本假标签）。真奖励看 825327-825330。

## 2026-08-28 排查结论：dev_festival→dev 合并**没有**冲掉三选一
- dev / dev_festival / qa / master 四条分支上，上表每一项**逐字段完全一致**。
- 最近 6 次 dev_festival↔dev 合并（23bfd85b / 488380fb / 55b6c739 / e2ee9f22 / 3f71fede / 83e0908b）跑 `x3_merge_lossaudit.py` 双向丢行审计，**全部零丢行**。
- **唯一实锤的历史事故**：2026-06-25 `b4adc545`（changxiaoyun，`dev_mj1 → dev_mj1_allages`）把 Pack 2025003-2006 的**名字/限购备注/价格三列清空**、ActvOnline 109002 的活动名清空，一直到 2026-08-13 `045d28f4` 才恢复。**不是 dev_festival 线干的**，且已恢复。客户端若是那两个月里踩到的，能对上号。
- 所以「客户端看不到/不对」若发生在今天，先怀疑**客户端本地配置产物脱节**（跑 `x3_protogen_feed_check.py`），别再查合并。见 [[reference_x3_client_stale_config_diagnosis]] / [[reference_x3_local_server_truth]]。

## 同批全量审计（2026-08-28，回答「其他配置怎么说」）
08-25~08-27 发版窗口内 dev_festival→dev 共 **8 次**合并（4bfeceaf / 332ab198 / 83e0908b / 3f71fede / e2ee9f22 / 55b6c739 / 488380fb / 23bfd85b），
两层审计（`x3_merge_lossaudit.py` 丢行 + `x3_merge_valueaudit.py` 值级）跑完：**零丢行 + 零值覆盖**。
唯一 6 处报警在 488380fb，逐条判定全是正常/假阳性：
- Item 5301412/5301413/5304312/5304313 的 col8：dev 侧 413e1a2f「至尊套装头衔/头像框改正规配法」的新值胜出，festival 侧是更早旧值 → 正确前进。
- i18n TXT_Pack_Name_130057/130058：festival 把 130061/130062 打包进同一行、dev 分行写，结果取分行版；两个 key 在 dev 上都在且译文正确 → 形式差异，非丢 key。

⚠️ 同窗口另有一次**真删除**（不是合并冲的）：`358d4d69`(08-27,「移除废弃至尊头衔」) 删掉 Item **5301413 / 5304313**（至尊头衔凭证），
`dc781748`(同日) 又加回。dev/dev_festival/qa 现都在（col8=108/109）；master 还是旧值 114/115 属正常未发版。
