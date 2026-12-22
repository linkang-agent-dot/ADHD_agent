主题贴图与配置贴图会竞争写入同一节点，且主题加载没有配对释放资源引用。DisplayKey 打包前静态门禁无阻断，本轮未运行 Unity 实机验证。

Full review comments:

- [P2] 防止主题贴图覆盖配置驱动的图标 — D:/X3Worktrees/xmas-cardbook-ui-theme-20261202/client/Assets/Scripts/UI/CardBook/CardBookFestivalTheme.cs:227-231
  首次打开圣诞册时，绑定器会仅凭 prefab 的初始精灵名接管图片，包括开包展台的 `PackIcon`、手册卡位的 `FrameBlack` 和主册的 `GrandShowcase`。这些节点也由业务通过 `SetImageWithDisplayKey` 异步赋图（[客户端图片加载约定](AIDocs/x3-frameworks/ui-helper-facade-client.md#L133)）。主题回调若后完成，就会把当前选中的卡包图标换成通用冬季宝箱，或覆盖奖励品质框；主册奖励底板同样取决于加载顺序。请将配置驱动的节点排除出通用绑定器，需要换皮的节点由其业务刷新路径统一选图。

- [P2] 释放主题图片加载持有的资源引用 — D:/X3Worktrees/xmas-cardbook-ui-theme-20261202/client/Assets/Scripts/UI/CardBook/CardBookFestivalTheme.cs:133-137
  打开圣诞册后，`LoadResourceAsync<Sprite>` 每次都会增加资源引用计数，但这里既不绑定窗口 owner，也不调用 `Unload`。因此池化窗口销毁后，主题贴图仍无法通过正常资源回收释放；反复打开开包页还会重复增加页签贴图的引用计数。`CancelPending` 只让回调失效，不会释放引用。请给主题缓存和页签加载绑定明确的窗口生命周期，并清理被取消的请求和不再使用的资源（[客户端异步取消约定](.agents/rules/client/unity-csharp-framework.md#L37)）。

- [P3] 让底栏主题在贴图加载失败后重试 — D:/X3Worktrees/xmas-cardbook-ui-theme-20261202/client/Assets/Scripts/UI/CardBook/FestivalAlbumNavigation.cs:137-143
  首次打开圣诞册时，只要底栏任一贴图加载返回 `null`，`themedBookId` 就已经将本册标记为处理过。即使资源随后可用，刷新或重新打开同一本册也不会重试，因为窗口池化后仍复用同一个导航实例（[集卡册窗口池化约定](.agents/skills/cardbook/SKILL.md#L109)），底栏会继续显示黑五默认图或混合皮肤。请区分加载中、已成功和失败状态，并在同册下次打开时重试缺失贴图。