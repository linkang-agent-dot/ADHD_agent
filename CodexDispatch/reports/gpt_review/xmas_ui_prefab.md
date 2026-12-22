礼包折扣角标的绑定无法点亮初始隐藏的节点，导致本次要显示的 `2700%` 仍然不可见。另有两处特定场景下的界面回归；结论基于源码和预制体核对，未运行 Unity。

Full review comments:

- [P2] 让初始隐藏的礼包折扣角标能够显示 — D:/X3Worktrees/xmas-w1-ui-fixes-20261202/client/Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs:188-188
  打开圣夜松翠礼包时，预制体里的 `Root/Middle/Discount` 初始未激活，且 `Txt` 位于其子节点。`SetPackBasic` 调用的 `SetTagText` 使用默认的 `GetComponentInChildren<TFWText>()`，找不到未激活的子节点，因此不会执行后续的 `SetActive(true)`，配置中的 `2700%` 首次打开和重开都不会显示。请直接绑定 `Txt` 或在查找时包含未激活节点，再根据标签内容切换显隐。

- [P3] 保留累充积分角标的底部净空 — D:/X3Worktrees/xmas-w1-ui-fixes-20261202/client/Assets/Scripts/UI/Package/UIBlackGoldSkinPack.cs:525-526
  以弹窗打开礼包且累充积分角标显示时，`UIBtnPurchase.prefab` 中 `Integral` 相对按钮中心固定下移 60.6 像素，缩短按钮高度不会收回这段偏移。按钮中心改为距底 124 后，角标底图的矩形下沿实际距底约 30 像素，而不是注释估算的约 42 像素，底图会压到旧黑金框距底约 36–41 像素的金线。请用积分角标的实际下沿计算购买区位置，或保留弹窗原有的底部偏移。

- [P3] 别让静态纪念卡在挖孔活动显示空白入口 — D:/X3Worktrees/xmas-w1-ui-fixes-20261202/client/Assets/Scripts/UI/Date/UIMemorialCardPreview.cs:34-35
  挖孔活动若复用一张只配置海报的纪念卡，共用的 `TryResolve` 现在会返回成功。`UIDigKeys.MemCardPreview.cs` 随即显示入口并清空卡图，但其加载方法遇到空视频路径就直接返回，导致入口一直没有卡图；改动前这个入口会隐藏。请让支持静态海报的调用方显式启用此行为，或同步给挖孔入口补上海报加载兜底（[共享组件旁路规则](.agents/rules/shared/editing-discipline.md#L55-L60)）。