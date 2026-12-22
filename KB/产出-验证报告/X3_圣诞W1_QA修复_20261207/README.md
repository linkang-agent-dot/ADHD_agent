# 圣诞 W1 QA 修复接手入口

- dev 同步单 [!6749](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6749) 已创建，非 Draft、无冲突、待有权限的维护者合并。远端功能分支和 MR head 同为 a56c4353161201de97184fba2a82ae76c5922584。保留 dev 原有团购过滤及多语言表新增列。21 文件范围、本地导表、转盘及 VIP 探针已核，无真机或发布。证据见 D:/CodexEvidence/X3_XmasW1_QABugs_20261207_01a24e80 下的 dev-replay-audit.json、dev-merge-probe.json、export-mr-dev.log。

- 初始候选在 D:/X3Worktrees/xmas-w1-qa-20261207（分支 fix/xmas-w1-qa-20261207），基线 73b89b2822c4ec91465cd1327073eb459263b9a5。
- 用户随后授权直接合并。[MR !6744](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6744) 已解除 Draft 并于 2026-12-07 14:20 CST 合入 dev_festival，合入提交 b61e65715526c0d93e1cac652390a90f72e3883f，已 fetch 并逐个核对 21 个文件均与 MR head 86d70e0ce4d9fac75f6626db67d18694b507e5a7 相同。三表目标行已回读，合并前最新基线官方本地导表 exit 0。未触发远端导表、未同步配置、未发 DLC、未做新版真机。
- 逐项结论、改动补丁、QA 原文快照、验证及 SHA 在 D:/CodexEvidence/X3_XmasW1_QABugs_20261207_01a24e80/README.md。源报告共 16 不通过、14 待确认、4 未测，全部列账。
- 转盘礼包装外显但保购买的根因与最小解法：活动自建 25 个交易实例，普通 HUD 从 PACK_TYPE_ALL 全读，须按专属 Pack 表过滤展示，不删交易对象、不改 PackType16、档位/白名单/奖量。VIP 改在结果关闭后再弹，不改 VIP 到账。
- 常用证据：HUD 红 25/绿 0，普通包 3 和转盘实例 25 保留；VIP 九项通过；配置官方导表 exit 0，独立验收 6/6。客户端离线对比既有依赖错误 39/39，新增 0，不等于构建成功。没有改共享 Unity、beta 或线上。
- 下一步：新版包跑手机/平板 HUD、金砖首购、各语言和福箱视频。酒红蔷薇空白及榜单第二名抓实际运行状态；源素材类见 skin/skin_rank_triage.md。SK-13 7 张原生立绘和 3 张视频备选的逐图交接见 skin-card/SK-13-handoff.md，不拿非原画直接上线。
