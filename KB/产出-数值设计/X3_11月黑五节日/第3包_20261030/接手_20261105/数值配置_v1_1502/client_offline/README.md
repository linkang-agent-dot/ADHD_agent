# 客户端离线编译证据

用户实测前关心：本 WT 当前老虎机及多倍券代码能否完整编译。本轮 **GameMainLogic 7452 源，exit 0、总错误 0、警告 75、生成器加载错误 0**。只证明离线编译，尚未证明 Unity 加载、支付、运行交互或活动部署。

## 唯一入口与复跑

- 机器收据：`offline_compile_receipt.json`；完整命令与 cwd：`invocation.json`。
- 完整日志：`GameMainLogic/compile.log`；输出程序集、每源 SHA、349 个引用 SHA：同目录 `result.json`。
- 执行：`python -X utf8 <本目录>/run_compile.py`。包装器顺序调用既有 `KB/方法论/tools/x3_frozen_rsp_compile.py` 的 prepare-only 与 reuse-prepared。
- WT：`D:/X3Worktrees/bf-slot-df-b776-20261105`，分支 `work/bf-slot-df-b776-20261105`，HEAD `b776a1d4c8492dfc9d1315beaa7ed32cfc23c87e`。
- 输入冻结 tree：`6fb08bd6338c498a7d2267cf88bd7c19588d0be7`；GameMainLogic 子树 `df1bf1be594dd63a8419592058f5d1bdc2ab7b30`。不是 HEAD 单独编译：用仓外临时 index 叠加 WT 36 个当前变更/新建 C# 或 asmdef，再写 tree；WT 真实 index 未改。`input_manifest.json` 列出叠加文件、Git blob、SHA256。
- 框架配置、框架、LoopScrollRect.Runtime、Protobuf 的 Git 子树 SHA 均与前一份成功构建 `df11单独合入dev_20261104/final_offline_compile_receipt.json` 相同，因此复用该次 D 盘冻结 DLL；未读取或修改共享主仓 DLL，未启动或连接 Unity。
- Roslyn：Unity 2022.3.61f1c1 自带 `Editor/Data/DotNetSdkRoslyn/csc.dll`，完整指纹在 invocation。模板包含真实 source generators；没有 stub、禁用生成器或忽略编译错误。
- 编译后叠加文件 SHA 均未改变。父会话后续只改数值 TSV，无 C# 变化时本证据仍适用；若导表改变 CfgProtos 的 C#，需要按最终源重新冻结/编译。

## 多倍券配置承接调查（只读）

**状态更新：以下11600建议为本轮只读调查时的历史建议，已被主会话采用的独立包取代。** 主会话已落正式券 Item3791004、规则3791、ActivityCfgID103791、PriceDollar1999、PackIDs3791106、BonusItemIDs7002、Multiplier2；独立美酒包3791106每日1次，原美酒10瓶，另有钻石/VIP原奖励。500耗币阶段发券1张；未用券不计已发酒。最终正式配置、导表和环境由主会话负责；本调查不再推荐复用老包11600。

### 当前为何无 TSV

`gdconfig/schemas/gift_coupon/ActvGiftCoupon.tsv.schema` 有 6 行表头，没有业务行；这不是漏导的现役业务表。原交付明确待正式券/白名单确认后才启用。

原生成器 `第3包_20261030/tools/generate_coupon_schema.py` 将该 header-only schema 作为 `TsvSheet` 交给官方 `GenProto` 与 `TableProtoGen.exe --only_gen`，只生成 `client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ActvGiftCoupon.cs`。没有把 schema 复制进正式 tsv，也没有业务 bytes。

官方 `gdconfig/Tools/table_exporter/ExportTable.py:73–87` 默认枚举传入 tsv 目录；`:171–180` 只接受 `.tsv`。schema 扩展名 `.schema` 且放在另一目录，故不扫描。`export_types/TableDefLoader.py:159–178` 允许没有独立 def 的默认表转换，不必为这张普通 schema 生造定制 def。

客户端配置类 `ActvGiftCoupon.cs:231–237` 固定加载 `Assets/Res/Config/ProtoGen/ActvGiftCoupon.bytes`；`GiftMeta.Coupon.cs:57–79` 在配置为空、背包无券、活动未开、价格或白名单不符时不会给出选券项。服务端 `GiftMeta.Coupon.cs:41–48` 再校验规则和当前开放活动实例。不能用“类能编译”冒充“正式规则已生效”。

### 500耗币给1张2倍券、只对19.99美酒翻倍的最小链

| 环节 | 配置建议或实证 | 说明 |
|---|---|---|
| 真实券 | 新 Item，名称“异国美酒礼包2倍券”，ID由主会话占号，UseType=0，不沿用QA模拟道具1244 | 必须可入包且两端 CItem 能读取；若有图标/获取说明，需要配套文案和资源引用 |
| 500耗币奖励 | 独立 ActvTask，ContentID=103791、TaskType=440、Count=500、Parameter1=3791001、PreTrace=0，独立 RewardID 发新券×1 | 复用现任务系统整期一次；不能把券追加进现役多档共用的 Reward379107，否则每档都发券 |
| 新规则表 | `gdconfig/tsv/ActvGiftCoupon__ActvGiftCoupon.tsv` 复用现有 schema 6行表头，再加正式业务行 | ID另占；ActivityCfgID=103791，CouponItemID=新券ID，PriceDollar=1999，PackIDs=11600，BonusItemIDs=7002，Multiplier=2 |
| 原现金包 | `Pack__Pack.tsv:274` ID11600，Price=111，Content=8994，UseGem未启用 | 不改其原包奖励；原包的活动上下架由本身 TimeCycle6001 控制，选券另要求103791当前实例开放 |
| 价格 | `Pack__PackPrice.tsv:17` Id111，Dollar=1999，Points=200 | Dollar单位美分，等于$19.99 |
| 原奖励 | `Reward__Reward.tsv:4127` 主键ID1711，**RewardID8994**，ItemType=1，ItemID7002，MinNum=10 | Reward按RewardID分组；不是按主键ID8994取行 |
| 实际道具 | `Item__Item.tsv:247` 7002“异国美酒”，UseType=0 | 可进入额外回馈白名单 |
| 最终结算 | 服务端 `GiftMeta.Coupon.cs:191–216` 对本单实际原奖励中的7002追加 `(2−1)×10`，成功扣新券1张 | 原10+追加10=20；无券正常买仍10；不翻钻石/VIP/充值积分/老虎机币 |
| 产物 | 官方 ExportTable 后核正式 ActvGiftCoupon.bytes、Proto与生成 C#，并核阶段奖励bytes | 只有新TSV、没有打包/服务端配置产物仍不能用户实测 |

### 需父会话明确的边界

- **440是通用耗币，不是抽奖次数。** `CSSharedHotfix/Common/Task/TaskType.cs:486` 定义 ItemUsedTypeTotalCount=440；StorageMeta.cs:1028/1136 等扣物品会转到 TriggerMeta.cs:479–492。该函数只排除 GM 和凭证换银元，不区分旋转、兑换或其他扣物品。因此兑换店若也花3791001，同样推进500档；要严格500次旋转需专用旋转事件或代码改动。该结论已及时回报主会话。
- 新券没有自动到期字段；选券有效期由规则 ActivityCfgID103791当前开放实例决定。不要直接把待支付预约的券纳入统一 ItemRecycle：未知支付保留预约，先前交接已明确全局回收可能让真实迟到支付可靠消息待修复。剩余券到期处理需单列。
- 客户端 GiftMeta.Coupon.cs:61–76、服务端 :231–257 已挡折扣/赠送/全买/动态自选/存钱罐/每日选包及自动使用奖励；本方案只固定11600和普通7002，不扩其他类型。
- 仍需真实环境走领券、选券、明确取消、未知状态、支付成功、重复回调、退款；离线编译不替代这条测试。

## 实际改动

仅新增本证据目录内的冻结输入、构建产物、日志、收据及包装脚本。未改任何 WT C#、数值 TSV、主仓或共享 Unity，未提交、推送或部署。

## 本轮多语言交付（主会话补派）

- 产物：上一层 `i18n_numeric_v1.json`，28个key，每key完整16字段（cn/en/sp/fr/id/de/kr/zh/ru/ua/jp/it/pl/po/tr/th）。只在KB生成，未改WT Text表、GSheet或历史翻译。
- 来源：主会话 `tools/configure_numeric_v1.py` 与 `numeric_pending.json`，逐表第5行TXT标注反查，25个变更非空字段全部覆盖；另补原来部分缺语的活动名/币名和纠正兑换商店货币的说明。
- 不是仅按主题检索：新增兑换店角标4个key已补，两个百分比按各语相同原样保留，两个“专属”逐字复用福箱16语；富文本 `<size=40>` 原样保留。
- 术语参照：现役Text的异国美酒7002与星璃5304405各语（EN Celeste/FR Céleste/ID Xingli/KR 성리等）；只本轮新文字自主翻译，不重翻历史。
- 校验：`verify_i18n_numeric.py` 产 `i18n_numeric_v1_receipt.json`；官方 `i18n_leak_audit.py --tsv <仓外audit TSV>` exit0，EN_LEAK/CJK_LEAK/EMPTY/ZH_RAW均0；关键数量/价格/概率/门槛和富文本标记一致。单数/一次/双倍在中韩日泰写作文字或1/2的差异已单列人工复核，不视作数值改动。
- 应用注意：`TXT_Item_ObtainTips_5304412` 与5304712原在同一多键行，应用时只拆出5304412，保留5304712原“黑五珍宝集市”出处。
- 本28key中文已与主会话当前源文案核对无差异；最终Text写入、官方导表及最终客户端重编由父会话串联。本目录旧7452源编译证据保留，父会话后续已升级目标基线3632，不能把旧编译直接作为最终升基线结果。
