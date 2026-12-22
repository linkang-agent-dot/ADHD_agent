# 三项修复整合 MR

目标：把已审查的弹珠分榜、旧球回调隔离、同游票名称合并成唯一 master 审阅入口，三个产品文件内容不变。替代原 !4845 / !4846 / !4848，不合并、不部署、不触发 Jolt。

新分支：fix/aics-marble-tickets-master-20261102；worktree=C:/x3p-wt-aics-consolidated-20261102。fresh master=b7de7da34edc75b827d815bd97ccfab043feae01。三旧MR开工现读均opened未merged，见old-mrs-before.json。

## 整合与范围

- baseline.json：fresh master三目标文件与原共同base相同。
- integration-source-check.json、root_integration_review.json：三整合文件分别与d4c6627a997912ed1ab66ab7e35b981ec123ae5b / 6b748982ddedd059cb0e946d6902f7a802c6d120 / ec5330231ef67c9b5c4607c5f7e312e6062f7151逐字节一致，root独立审查PASS。
- final-integration.diff、final-numstat.txt：仅ActivityMarbleCondition.cs、MarbleManager.cs、Text__Text.tsv；numstat依次25/0、48/21、4/4。
- row-sync-dry-run.log / row-sync-applied.log：官方工具改4、增0、删0，逐字节不一致0；未cherry-pick或merge TSV。
- scope-verification.json：四key16语名称一致且与1020区分；CN/zh/其他列/key集合/1020原行不变，全部12任务整表、Item与ItemObtain不变。

## 当前源验证

- rank/probe_results.json：九路由全过；真实方法链与完整condition，player/config/window为控制plumbing。Program明确读取整合worktree的ActivityMarbleCondition。
- rank/server_guard_results.json：完整condition服务端分支隔离编译通过，服务器预处理代码token不变；不等于完整服务端build。
- lifecycle/run-result.json：17项整源回归全过，csproj直接Compile Include整合worktree真实MarbleManager源，Unity/时间/Launcher为stub，Destroy按endframe延迟。
- manager-realrefs-compile.log/rsp：整合MarbleManager实际客户端依赖DLL单源C#9编译exit0，不构建共享工作区。
- gen_i18n.log、gen_i18n-verification.json：整合Text实际GenI18n成功，33/33产物SHA与原已验名称修复一致；generated_i18n为离线证据，未提交。
- incremental_i18n_check.json：增量keys/refs/override/CoderTID均空；prepush-dry-run.log：显式HEAD vs fresh origin/master，exit0、无配置冲突、不发通知。
- native-evidence-reuse.json：整合manager+launcher+marble与原独立空工程9项原生生命周期验证的源SHA相同；本次不重启Unity。
- diff-check.json：exit0，保留TSV原尾空列，仅关闭blank-at-eol。

## 真实边界

未完成排名数字/奖励/累计入口三视图完整原生验收；票券文案游戏原生显示未验。原生9项仅Kinematic生命周期，不复现原截图具体物理卡点；原玩家四局有发奖流水，足额/降档/损失未证。不追扫旧版已失引用残球。竞技场、跑马灯、钻石/玫瑰无产品修改，12任务条件和数值不变，换1020/补计不在本发布。没有合master/部署/Jolt或Jira/AICS写操作。

commit-verification.json记录真实整合提交。新MR和旧MR关闭必须在新MR回读验证成功之后更新该目录，原分支/worktree/文件保留。

## 唯一有效审阅入口

[MR !4852 → master](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4852)，opened、can_be_merged、has_conflicts=false，SHA=`044e1c87292ed820d950f40a7b7f7a7453d4cbab`；new-mr-readback.json与new-mr-changes.json记录API回读恰好三文件。

原 !4845 / !4846 / !4848 已全部关闭（不是合并），描述添加新MR链接，见old-mrs-after.json。未新增MR评论、未删除任何原分支/worktree。

push-verification.json：ls-remote完整远端SHA与本地一致，origin/branch..HEAD为空；本轮PUSH-VERIFY✅。conclusion.json汇总最后提交树字节校验、测试、MR与状态。

实际新分支pre-push全量检查有一类Text坏key存量软告警；没有硬拦截，本MR key集合不变且显式增量i18n检查全空，未发钉钉通知。

收口时读取一次新MR机器人报告：pf-robot note877681返回“无问题”，仅diff审查；new-mr-notes.json保留原文。
