# 圣诞币9820070 · 已落产出，消费与结束回收待定

leader需要确认：新币与194枚产出已隔离，**结束回收尚未配置**，!6135保持Draft，不合并或部署。

## 本次配置

| 表/行 | 改动 | 数量/边界 |
|---|---|---|
| Item9820070 | 从3791001复制，新名「圣诞币」，独立描述/16语 | 借DK_icon_global_bf_celeste_slotcoin，12-01前换圣诞图 |
| ItemObtain965269/965270 | 新币获取指向圣诞预购10072148/倒数日历10072151 | 不保留黑五老虎机或锚点购买跳转 |
| Reward98600493（组98222297） | 3791001→9820070 | AO10072148→Chain5090→Pack5826540→该Reward，150枚不变 |
| Reward98600529（组98222313） | 3791001→9820070 | AO10072151→Login9242/543..559→该Reward，17格各2枚 |
| Reward98600530（组98222314） | 3791001→9820070 | Login9242/560→该Reward，末格10枚，签到共44枚 |
| AO10072151.TopResource | 改为9820070 | 仅余额显示，不是回收字段 |
| AO10072148.ItemRecycle | 删除230015与3791001段 | 只改本次圣诞克隆行，不清理旧共币背包 |
| AO10072151.ItemRecycle | 删除3791001段 | 不把发币入口当最终消费入口 |
| AO10072148.ExpiredItemReplace | 删除旧3791001段 | 钥匙段9820047,4,15921908逐字保留 |
| Text | 新增6个独立Key，中文+15外语完整 | 全本包318新Key完整；此前312个与旧Key未改 |

194=预购150+签到17×2+10，仅两种途径名义每人数量，不能当全服余额或实际补偿敞口。

## 尚缺什么，为什么没有猜填

1. **最后消费圣诞币的AO与窗口。** 本包20个AO没有消费3791001或9820070的玩法；现役唯一旧币消费者是黑五老虎机103791。排期未列圣诞老虎机，小额随机转盘!6136也非该币消费者。后包「圣诞寻宝」尚无可核的消费者AO。请leader给实际消费AO/所属包/owner；消费窗口应覆盖签到与预购D17的12-25发币，不可挂福箱12-15或巡游P1的12-16收口。
2. **230015收藏链的业务范围。** Exchange9812654/555/668/669→箱230012/230013→Reward826150/826151→金秋黑金Book1081002→重复藏品RecycleCoin230015→Shop1603、商品1603001..4。旧收藏并非无关；是否保留返场，还是另建圣诞册/星/箱/商店，仍待用户定。本次不改共享旧定义，先移除圣诞预购AO误清旧星的配置。
3. **结束回收与逾期领取联动。** 依据当前补偿规则，继承抽奖币用途的新币应挂最终消费者AO的ItemRecycle=`9820070,2100`，Reward2100真实为1002×1。若最终用途改为兑换币须重核分类，不能直接套用；共享Reward内容不改。新消费实例及回收段明确后，再补预购ExpiredItemReplace的新币段。

不能现在只在预购加新币ExpiredItemReplace：代码ActivityUtils.ExpiredItemReplace.cs中HasRunningActivityRecyclingItem只认玩家已有、尚未结束、ItemRecycle包含该币的实例；未开始但已创建的实例可算。无该实例时新币会被当过期道具立即折钻。需要部署owner在未来投放时保证实例创建顺序，本窗口不碰iGame。

## 验证与限制

- `verification.json`：两层以上产出/获取路由反查、限定字段diff、旧黑五及共享行保全；钥匙SKU9812670与整个Exchange表字节不变。最终消费者为空是明确业务阻塞。
- `export_result.json` / `export.log`：本次本人D盘WT，`python -X utf8 ExportTable.py`，完整本地导表exit0；07:24:13~07:26:26 UTC，5个源码文件导表期间SHA稳定。稀疏client严格资源检查跳过，不能当实机/资源全通过。
- `i18n_scope.log` / `i18n_residue.log`：真实318新Key精确scope检查exit0；新增6Key每语各6个完整单元格。
- `Item_allocation.json` / `ItemObtain_allocation.json`：分配前核HEAD、最新df/master/dev与另一个圣诞MR分支，ID无碰撞。
- 父目录`audit.json`：38业务表旧字节与母版一致，602奖励数量/权重、63包价格/限购保全；声明引用断链0。`borrowed_assets.json`：74个DK默认静态链通过。主图清单438字段引用/74独立DK，新增1主题DK、3主题字段引用，主题图12-01前换。
- `ExpiredItemReplace_code_source.cs.txt`：从本人git HEAD保存的代码原文；`legacy_collection_two_layer.json`为旧收藏链窄字段证据。
- GSheet同步仍是上一阶段401 invalid_grant阻塞，未写云端；本地/feature同步不能表述为三层全部已同步。运行、支付、真实部署窗口及总持有量未核。

接管：先拿最终消费AO及收藏册范围；补新币回收和有实例保护的逾期领取配置，重新导表/独立验收；收到leader「可合」前继续保持Draft。福箱钥匙跨窗商品仍等用户选择，本轮未改。

## 提交与独立验收回执

提交`1b3415b1552b8997d2ad58041912392db674f3f4`，远端feature机器回读一致，工作区干净；MR !6135回读opened/draft=true、head一致。dev_festival/dev/master/qa均未含本提交，只交Draft不合。`delivery_state.json`把5源导表SHA与提交blob逐一核成一致。独立`independent_config_check.json`确认离线结构，但消费者/价值对账及清单P2接口适配仍阻塞，不报任务完成。推送钩子因路径前缀判断退全表并报2类旧i18n软告警；显式正确增量复核`pre_push_i18n_soft_warnings.json`为空，318Key官方scope检查另通过。云同步新增6Key单列`cloud_sync_deferred.json`，未写云端。新发现的逾期实例保护陷阱已补共享must-check，固定582台账只加45行覆盖说明，不改原结论。
