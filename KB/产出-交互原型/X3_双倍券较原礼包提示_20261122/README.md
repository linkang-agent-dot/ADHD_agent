# 双倍券提示：标记奖励较原礼包 ×2

**当前为可审代码候选，离线编译通过；真实游戏界面验收待共享Editor交接。** 不将源代码/翻译/离线编译称为已上线或实机通过。

## 本次改动

用户要求在双倍提示增加“较原礼包 ×2”。最新master与dev_festival已经有原奖励删除线及绿色最终数量，本次原样保留；原44×24小角标容不下俄英解释，不把文字缩小塞进去，而是保留核心奖励原×2角标，在每张卡奖励区下方加一次**“标记奖励较原礼包 ×2”**。

只改2个文件：

- `client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs`：新增提示克隆现役Limit文本风格；600×28框、24号字、位置(-180,-108)；只有核心奖励确有原量→更高终量时显示。卡片高度230→260，实际高度控制者是每张卡RectTransform，Content的ChildControlHeight/ForceExpandHeight均为0；现有间距12不变，并显式MarkLayoutForRebuild其Content父节点。购买按钮、限购、券、档位、原量及终量规则不变。
- `gdconfig/tsv/i18n/Text__Text.tsv`：仅追加`TXT_GiftCoupon_CoreCompare_3740`一行，完整16语；旧行逐行不变、key唯一、状态AI、无占位符变化。EN “Marked rewards: ×2 vs. original pack”；RU “Отмеченные награды: ×2 от обычного набора”。

没有修改游戏奖励/价格/支付/发货、生产、主仓源码、现役日报或竞品网页。

## 分支与提交

- 稀疏工作区：`C:/x3p-wt-coupon-relative-x2-20261122`
- 分支：`feature/coupon-relative-x2-20261122`
- 基于dev_festival `7e3be92070c08d77da5a08666cebef6336a1a3a0`
- 本地commit：`1b91881f965`（完整哈希见当前git log；未推送／未提MR／未合入）
- 两文件共31行新增、1行变更；工作区干净。

## 已核证据

- `inspection.json`为真实prefab父链与Layout数据。600宽提示在卡片坐标x[-480,120]，y[-122,-94]；原数量最下边界-91，间距3；260高卡片底边-130，提示离底8。提示留在左侧奖励区，不移动右侧购买节点。真实字体preferredWidth及滚动末卡裁切仍须实机核。
- `binding-layout-verification.json`核10张卡的Limit：只附RectTransform、CanvasRenderer、TFWText，无额外Animation/Animator/Tween/Outline/CanvasGroup组件。克隆名RelativeRewardHint与原Limit路径不同，原窗口开关动画共同继承；未新增独立动画。
- `tfwtext-binding-source.txt`对应现役TFWText.cs:401–442：赋值`.text=新key`会用LocalizationMgr.Get解析并重设languageKey；不是沿用克隆Limit的旧键。切语言RefreshLanguageContent使用新键。新key需要先导出进配置包，旧运行配置不会凭空识别。
- `verify_candidate.py`及`candidate-verification.json`：该独立UI候选源码通过Unity Roslyn离线编译，exit0/0错；编译产物仅在证据目录，未写入或加载共享Editor程序集。当前C# SHA256为`a3318206e97cf4d58d94a835c36e0cac040a4fae3bde766138fd778008343c41`，Text TSV为`7be3e55e95e98fde3eb3c30d88040d519ee37a76f1b67251c8f59eefc20eb93d`。
- i18n走当前仓官方`gdconfig/scripts/i18n_translate.py add/import`（已接替旧CompositeI18n）；直接维护Text TSV而不重建清表。未跑全表翻译、未改xlsx，未同步Google Sheet、未导出二进制或发布DLC。生成输入`i18n_add.json`、16语`i18n_translations.json`保留可复跑。

## 尚未验证的边界与下一步

21891桥可达，但核查时Editor不在Play且PlayerID=0；6401 Roslyn读探针超时。没有共享Editor交接，也没有装载候选代码；不改主仓、不重编、不换DLL、不新开Unity。**没有候选CN／EN／RU实机截图、长文本实际字体测量、滚动末卡或现金／金砖界面验收，不宣称它们通过。**

正常GUI证据台账为`gui-implementation-evidence.json`，以hook指定父会话ID关联。`inspection`通过，`targets`已刷新，`build`记录exit0；runtime刻意留空，状态`source_candidate_ready_runtime_pending_handoff`，未运行finish/complete伪造收口。早期`gui-evidence.json`是子worker独立ID未关联闸门的历史记录，不作为现役台账。

leader下一步取得共享Editor交接后核单卡CN／EN／RU24号字、核心/非核心及滚动末卡；候选源码真实装载与临时布局预览分开记账。文案需局部i18n导出进入后续客户端包，按当前发版安排处理，不擅自混发DLC。未获得交接前即可审核本地两文件diff和commit。
