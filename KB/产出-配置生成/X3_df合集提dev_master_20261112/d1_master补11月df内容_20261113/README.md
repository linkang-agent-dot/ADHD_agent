# master 补 11 月 df 内容（d1，2026-11-13）

用户令：除钓鱼外 11 月 df 内容一个 MR 进 master；星璃 104404 不进；dev 本单不做。

## 现状
- **现役唯一：master 合集 [!5525](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5525)**（11-13，用户要求「整合成一个MR」）。分支 d1/master-collect-20261113，tip 3df376f0b06，26 个文件 = 原 !5519 的 22 个 + !5521 至尊徽章 2 张 png（07）+ !5523 传说艾琳娜入场 mp4 和 HeroSkin 104702 DK_Video（e9）。可合，已 close→reopen，等 Maintainer 合。描述见 `mr_master_collect.md`。
- !5519 / !5521 / !5523 已留言「已并入 !5525」并关闭，下面关于 !5519 的记录只作历史。
- **11-13 MR [!5519](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5519) 已开**（tip c858b0f8efb，22 个文件，三项都进，用户放行），可合，已 close→reopen，等 Maintainer 合；AI 审查结果待出。编译 0 错，ExportTable exit 0。
- worktree `C:\x3p-wt-d1-elina-master`（分支 d1/elina-voice-master-20261113，基于 master edd23aba64a），已落 #1 的 20 个文件。

| # | 内容 | 文件 | df 提交 | 结论 | 生效 |
|---|---|---|---|---|---|
| 1 | 艾琳娜 104703 四语配音 | Res/Audio/HeroClubQte/104703/voice/{en,de,fr,ru}，含 .meta，共 20 个 | 4d340880ed7 | 进 | 客户端 DLC |
| 2 | HeroClubQte 进包校验白名单 | BuildConfigValidatorSettings.asset | 78545df95ff | 建议进 | 打包期 |
| 3 | 集卡册鉴赏证按配置汇总预览 | UICardBookHandbook.cs | 5055c3435b9 | 待用户定 | 客户端 DLC |

## 决策记录
- **不按提交祖先判断**：merge-base 3c85f25acd8 之后 df 改了 255 个文件，其中 168 个已和 master tip 逐字节相同（!5483/!5501 已带走）。
- **master 比 df 新的不搬**：tableResInfo（bf_icon_3→1 修正）、AtlasItmeIcons_P6（master 已挪到 P8）、Tools.cs、UIActvMainPanel。搬了等于倒退 master。
- **tsv 本单不碰**：三方逐行比对后，df 独有的行只有钓鱼 19 条 Text 和星璃 7 条 Text。ActvOnline 100653~656 的白名单只是顺序不同。
- **排除**：钓鱼（含服务端两处、VersionControl）和星璃 104404 全部。

## 工具（可复用）
- `tsv3way.py <tsv...>`：按行比对 master / df / merge-base 三方，输出 DFONLY / BOTH，Text 表按 key 拆开比。
- `both_cmp.py <tsv> [keys]`：逐列比对，末尾 strict 段会去掉 Text 的行打包和尾部空列，只列出内容真正不同的 key。
- 判读坑：BOTH 多半只是行打包或列表顺序不同，要看 strict 段和集合比较，不能看原始差异。

## 11-13 用户放行后（三项全进）
- **#3 不整文件取 df**：master 上有 df 没有的 e630dc9b7ce 礼包曝光埋点（PackViewTracer.Seen），整文件 checkout 会把它删掉。改为把 `git diff 5055c3435b9^ 5055c3435b9 -- <文件>` 用 git apply -3 打到 master 版本上，结果 +85/-7，埋点保留。
- 不碰 `VideoRes/HeroSkin/elina_skin02_entrance_sbs.mp4`：e9 在核，由 leader 决定怎么处理。
- MR 描述草稿是本目录的 `mr_elina_master.md`。
