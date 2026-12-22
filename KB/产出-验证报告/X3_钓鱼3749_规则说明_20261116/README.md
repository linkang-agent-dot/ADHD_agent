# 当前阶段：中文精简评审稿待确认

本轮按leader意见精简中文与目标收益表，当前先看`中文精简评审_20261116/README.md`和4张截图。仅为原生Unity评审预览，等待中文/版式确认后再持久化和16语；生产RankColumn有其他窗口未提交改动，已保留并报leader协调。以下保留前轮原生框架与历史正文。

# 当前UI：原生规则弹窗修正

用户已否定上一版整页规则窗外观。当前入口请先看`原生规则UI修正_20261116/README.md`（commit990526ad97c6）；下文保留前轮内容/数值与历史实现记录，不再代表当前UI。

# 钓鱼3749｜规则说明与通用目标收益

用户已批准中文稿，本地实现与实机验证已完成。提交 `60a99413c7f840aa4f98c735b0689cbb07b6c63b`，分支 `local/df-20261114`；未推送、未合MR。云端翻译总表尚未同步：本机gws OAuth返回401 invalid_grant（令牌过期/撤销），读取表头即失败，没有执行云表写入。本地Text16语和客户端缓存已经生效。

## 实现与决策

- `UIActivityFishGame.RankColumn.cs / ShowTargetColumnRules`：复用现役UiActivityCommonRules。页签依次为规则说明、钓鱼等级、额外收集目标，默认首个。基础鱼币、鱼竿倍率、批量档位和排名门槛直接读取当前CActvFishingGame*配置；没有另写业务数值。
- `BuildTargetRewardRules / TargetRewardCoins`：目标收益按本轮档位而非鱼自身品质；选取当前等级可用的最高MatchCount规则。界面列出基础/进阶/高阶三个轮次的全部等级段。原生表格模板只有两列，因此按档位分组纵排“等级 / 命中·集齐追加”，避免把七列硬塞手机宽度。不改通用窗或prefab。
- `UIActivityFishGame.cs`：提交必要的目标栏点击绑定。原有媒体DK修改没有带入此次提交。
- `gdconfig/tsv/i18n/Text__Text.tsv`：22个直接GUI语义key，16语352格。规则说明页签中文复用既有同文案行与全部现役译文；不改其他共享别名的翻译。其余文字按官方add/import入表。LocalizationMgr直接取新key，不能交给只有旧映射的FishingGameText包装器。
- 官方GenI18n只导出Text到工作目录；再按导出结果向现有16个客户端i18n缓存增量加入22键，并同步md5；其他人的缓存条目保持。备份和SHA在install-receipt，未提交生成的bytes，没有服务端或数值配置改动。

## 验证

离线客户端7627源/343引用：exit0、0错误（305既有警告）。Text官方导出成功；i18n增量校验0ERROR。独立验收逐格核对352项TSV/done/16bytes、占位符、非空、重复key、英中文泄漏及繁体，全部数据项通过。旧xlsx清单数字ID命名与现役GUI语义key规范冲突的适用性裁定保留在quality-adjudication.json；不将旧条款误判成产物缺陷。

共享Unity真实重编failed=false，新程序集MVID见editor-after-reload.json；未换DLL、未强制重启。正常退出Play/重载较慢，HTTP编排超时后原生6401桥确认空闲，再进入Play恢复同QA32693/3080。真实点击目标栏打开规则，三个页签切换、滚动、返回主界面再进入均通过。当前留在规则说明第一页。

基础鱼币2/4/10/50、三个档位18组目标收益均与批准稿和运行时数据逐项一致（numeric-check.json）；日榜门槛1200、总榜10000，鱼竿倍率1.2/1.6/2。截图自验无文字超框，选中态正确，底部规则与高阶Lv8可滚动看到。

## 直接查看

- `overview.png`：规则说明、基础品质表与倍率。
- `overview-scroll-14.png`：目标结算、鱼币用途与排行门槛。
- `level.png`：当前等级/经验与升级说明。
- `targets.png` / `targets-scroll-18.png`：基础、进阶、高阶通用收益表。
- `3749_规则三页签_实机.mp4`：连续Game视图录屏加右侧步骤说明。原始连续视频保留在工作目录tabs-raw.mp4，不是截图拼片。

配置出处与完整批准数值表继续看《规则中文稿与数值表_待确认.md》（历史文件名保留；现已批准并落地），以及config-snapshot.json / target-matrix.json。原始脚本、Text前像和缓存备份在 `E:\X3FishingRulesImpl_20261116`。待办仅为恢复gws登录后同步云翻译表；禁止报成已同步。


2026-11-16生产版交付入口：`C:/ADHD_agent/KB/产出-验证报告/X3_钓鱼3749_df交付_20261116/README.md`，MR!5696。此目录早期表格行框截图仅作历史，最终实机见新入口。
