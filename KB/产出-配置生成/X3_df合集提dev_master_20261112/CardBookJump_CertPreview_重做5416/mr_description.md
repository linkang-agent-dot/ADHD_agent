玩家点过集卡册后退出，再点“黑五狂欢”，活动中心会按旧页签索引自动回调，直接重开集卡册；鉴赏证购买预览仍显示原型写死奖励。这两个修复未随旧Draft !5416进df，本MR在最新df基线重新实现。

### 1. 自动页签恢复不触发直达

UIActvMainPanel的RefreshChildCount→SwitchTempTab会同步回调OnClickActivityTab。IsDirectWindowTab分支先检查mAutoSwitchingTab并return，后续正常SwitchTab负责落到普通页签。玩家手动点集卡册仍可打开；保留最新df的钓鱼图鉴/排行直达分支及“只有直达页签”的现有兜底。SelectActivityTab三个调用方保持原状。

### 2. 鉴赏证预览读当前册实际黑金奖励

移除4项写死数量，汇总当前m_Groups所有藏品的CardGallary.BpFirstGotRewards，用现役EndowHelper.GetPreviewEndowItems展开子包，只读其共享缓存；同道具用long合并、按指定展示顺序排序，未列道具保首次配置顺序。54张卡静态配置反查为：万能传奇信物52003×1、感恩鉴赏宝箱红230017×1、藏品礼盒橙230020×31、紫230019×32、英雄美酒7001×3、1小时加速11004×2。显示完整6种，先克隆齐格子再统一绑定，未使用格隐藏。

最新prefab的Rewards宽800/pivot0.5、4个200宽且缩放0.62的嵌套Slot，HorizontalLayoutGroup被禁用。新CS启用现有布局并按childScaleWidth计算真实宽度，先收间距，超宽才整体等比缩小；激活证书面板后强制重排，避免照搬旧代码后克隆格重叠。未改prefab/美术/文案表。

### 范围与验证

- 仅`client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs`、`client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs`；没有cherry-pick旧分支，没有覆盖旧版整文件，没有改购买/权益/发奖/配置/协议/服务端。
- 基线`8196b3c57067dc5c0000b4ca6954b7bf192625f1`；当前tip`5055c3435b98edc0141d1ce0e6a721f136e34689`。推送前最新df`97ad418acce8274802196712f2d740845f697640`，本次两文件无交集、只读merge-tree无冲突。
- 静态核验自动/手动分支顺序、钓鱼分支保留、54卡→Reward子包→6种道具链、共享缓存只读、克隆先于绑定、激活后重排及0/1/4/6/12格宽度边界。
- 新离线GameMainLogic全量编译exit0/0错误，7613源/343引用；共307警告，未逐条证明既有。日志`D:\X3Export\cardbook-jump-certpreview-df-20261112\client_build\client_compile.log`；命令`C:\Python314\python.exe C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py --root D:\x3p-wt-cardbook-jump-certpreview-df-20261112 --out D:\X3Export\cardbook-jump-certpreview-df-20261112\client_build`。
- **未在Unity/真包内验证**：待实机走“点集卡册→退出→重开黑五狂欢”、手动直达、钓鱼直达，以及鉴赏证6格/数量/tips/多次开关。静态与编译不等运行验收完成；未操作共享Unity。

只改客户端CS，须随DLC发布，master线上不会因本MR自动生效。不自行合并；旧!5416由leader关闭。新MR合df后，再按安排用两个文件小MR同步dev/master，本轮先不做下游同步。

证据入口：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/CardBookJump_CertPreview_重做5416/README.md。
