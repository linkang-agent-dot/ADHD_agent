# 钓鱼存钱罐两图补收

目标：正式资源包能收集弹窗底座图和猪图，避免裸路径加载失败后回退通用图。

## 11-23最新复核：等效规则已由其他MR合入并进入线上DLC构建

!5908仍为Draft/c2b7bdde3d5，本窗未改MR。当前master已含!5898/e33d503f728（df亦有相同两图规则）；真实玩家出现的Android4844/iOS4026均为ffef6aea37d构建，含该替代修复且CI真实生成BuildConfig（45.7s/76.3s）。不能再因!5908未合推断线上缺图。CDN实际资源映射与手机显示仍未核；建议leader决定重复MR处置，无需为重复规则先占共享Unity。完整证据及边界见[W2线上体检_20261123](../钓鱼优化开发_20261105/W2线上体检_20261123.md)。

## 11-19历史结论：当时本分支阻塞，禁止按已修好验收

已在独立稀疏 WT 的 PathLoadedAssetFiles 中、FishingGameAchieveArt 条目旁补入两张现有 PNG；未改白名单、资源、消费代码或文案。

- `Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_base.png`
- `Assets/Res/UI/Spirits/FishingPiggy20261111/img_fishing_piggy_pig.png`

消费链：UIMonopolyPigBanck.FishingGame.cs 的 FISHING_PIGGY_SKIN → LoadSpriteAsync；UIActivityFishGame.WebLayout.cs 的 FishingPigSprite → LoadSprite。

## 新鲜验证

离线 `x3_client_csc_check.py GameMainLogic.Editor --src-root <WT>/client`：315 个源码、401 个引用、缺失项目 DLL 为零、未丢弃源码，exit=0 / errors=0。日志见本目录 editor-csc.log。仅读取主仓已有引用 DLL，输出在 D:\X3Build\fishing-piggy-pathloaded-20261119，未启动或操作 Unity。

`git diff --check` 通过。提交 `c2b7bdde3d50932a2a94f5d81a6e820f2984e8da`。

## 阻塞与接手

真实 BundleConfig 尚未重新生成。仓内 `AssetBundleCollect.UpdateBuildConfig()` 经 `Collect()` 再调用 `Context.FlushToBuildConfig()`；后者使用 Unity 原生 `AssetDatabase.LoadAssetAtPath<BuildConfig>` 和 `SaveAssets`，收集阶段同样依赖 AssetDatabase。已查到的仓内入口需要 Unity，尚未找到获认可的离线生成入口。此次授权明确不占共享 Unity，因此未调用该入口，也未手填配置或冒充生成成功。

下一步由 leader 指定已有离线生成入口，或安排有授权的 Unity 窗口完成真实收集生成；生成后的 BundleConfig 需纳入同一分支并复核两图，再解除 Draft。当前不声称进包成功。

## 分支与发布方向

- WT：`D:\X3Worktrees\fishing-piggy-pathloaded-df-20261119`
- 基线：`origin/dev_festival` = `fcccf1a7872883ff388c3e57d8c1086ad17d4259`
- 分支：`fix/fishing-piggy-pathloaded-df-20261119`
- df 先提交 Draft MR；master 等 leader 决定。建议从最新 origin/master 单独建分支，搬入两条收集规则，并以 master 的收集上下文重新生成 BuildConfig；不直接覆盖整个 df BundleConfig，不 cherry-pick，不推 master。
- 15 语文案保持待审。
