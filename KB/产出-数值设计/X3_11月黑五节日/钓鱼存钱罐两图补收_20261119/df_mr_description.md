钓鱼存钱罐底座和猪图由运行时代码按裸路径加载，没有 prefab / DK 引用；遗漏 PathLoaded 收集规则会导致正式资源包不含图片，加载失败后回退通用旧图。

本提交在 `Tools.PathLoadedAssetFiles` 的 `FishingGameAchieveArt` 旁显式登记现有 `img_fishing_piggy_base.png`、`img_fishing_piggy_pig.png`，消费代码、PNG、文案及校验白名单均未修改。

**Draft：BuildConfig 真实重新生成尚未完成，本 MR 暂不可按修复完成合入。** 仓内入口 `AssetBundleCollect.UpdateBuildConfig → Collect → Context.FlushToBuildConfig` 依赖 Unity 原生 AssetDatabase；本单要求不占共享 Unity，当前未找到可用的仓内离线生成入口。请 leader 提供该入口或安排已获授权的 Unity 窗口生成并补入同分支。没有手填 BundleConfig 冒充生成成功，也没有真实 AB/CDN 验收。

验证：独立稀疏 WT，基于 df `fcccf1a7872883ff388c3e57d8c1086ad17d4259`；`x3_client_csc_check.py GameMainLogic.Editor --src-root <WT>/client` 离线编译 exit=0 / errors=0，315 个源码、401 个引用、无缺失 DLL、未丢弃源码；`git diff --check` 通过。未启动或操作 Unity。

master 方案（等待 leader 决定，当前未执行）：从最新 origin/master 独立分支搬入两条 PathLoaded 规则，再按 master 上下文重新生成 BuildConfig；不直接覆盖整个 df 的 BundleConfig，不 cherry-pick，不推 master。15 语文案保持待用户审稿。

证据：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼存钱罐两图补收_20261119\README.md` 及同目录 `editor-csc.log`。
