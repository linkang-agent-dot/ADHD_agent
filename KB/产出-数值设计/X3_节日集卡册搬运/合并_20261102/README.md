# 黑五集卡＋黑金皮肤＋礼包 · 11-02合并唯一入口

## FINAL：实际合入

用户明确授权三者一起合入dev_festival_11，并在非配置冲突的具体报告打开后回复“提交合入可以的”。

| 内容 | MR | 合并提交 |
|---|---|---|
| 集卡册最终界面、三组资源及两项16语依赖 | [!4724](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4724) | ceaf1d256034085a76df25b094a3392e5686920c |
| 黑金皮肤103603＋AutoUse永久道具5303603 | [!4797](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4797) | b745695ae77beaa3754d0b1733c6063d6cc4573a |
| 黑金礼包双入口、Claude第7版最终包装 | [!4801](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4801) | f00c41722ae6cde7af9bb99e85b7138513043bb6 |

远端最终tree为`68bfebce25ad647c0b9984de9ddb656ddf5e28b4`，与用户审核候选精确相同。三个源提交均为其祖先；UI/资产最终字节（文本仅忽略CRLF）及8条DK登记已回读核齐。

## 决策：为什么这样合

- 只清理截图授权的三个目录及本地分支：hci-supreme-unlock、marble-m、regatta-merge-settle-fix。regatta测试日志先备份，未执行远端删除；其他有改动的worktree保留。C盘从0字节恢复可用空间。
- 主工程与原worktree在途内容不作stash/reset。集卡册先从原工作区精确提交20文件，测试Pack/i18n bytes与.githooks均未带入；礼包和皮肤后用E盘隔离现场处理真实三方合并。
- 原礼包worktree停在旧候选。正式采用主工程里与Claude第7版GUI ledger精确匹配的三文件，未用旧WT覆盖定稿；源片、封面、500积分和支付模式均不改。
- Text用已注册的官方key级driver合并；原两个缺失key从10-30已完成16语new_copy.json取回，不重新编译文案或整表覆盖。
- 唯一手工冲突是tableResInfo结尾分别追加5礼包DK、3皮肤DK。两组无重名，保留8条后做双父diff、GUID/DK与独立检查；用户审核后才提交。两次MR详情接口500均在源追加与目标的真实三方合并后恢复，本轮只记录这个观察，不推断GitLab内部根因。
- 独立检查发现UIBase在OnLoad前禁用根，导航默认不查inactive祖先，最小改为GetComponentInParent(...,true)。缓存与普通册恢复未改；本轮有新鲜编译和静态链复核，未接管共享Unity重新实机回归。

## AI“空prefab”审查：已反证

[远端实体核验](Prefab空文件审查_远端实体核验.json)：prefab实际397747字节、13136行，完整Unity YAML，135个GameObject、145个RectTransform；.meta为154字节、GUID 1e4dbbbeca4ee1e449303fa10a8e84f3。SHA与Claude第7版一致。

MR changes接口该文件new_file=true但diff为空；不能据此推断零字节。VideoRoot为嵌套prefab的m_Modifications改名，不要求出现字面m_Name: VideoRoot。此次未为误报重建或替换已验资源。

## 验证与范围

- 两个完整客户端程序集按真实Bee引用离线编译exit0；这是当前Editor引用环境的候选源码编译，不冒充远端CI或本轮实机。
- 皮肤组合及最终三者组合各一次官方全量ExportTable exit0，16语生成成功；源TSV SHA已存。输出在E盘，未灌live。可选会所/全局DK导表校验因隔离client映射未完整启用而跳过，新增DK/meta/实体链另经独立核验及正式门禁。
- HeroSkin/Item/Text三方审计丢0、值错0；GUID通过；DK相对目标增量BLOCKING0/WARN0。四条存量其他皮肤const缺失保留。
- 独立最终组合检查5/5通过；首次顶栏绑定与两个16语key阻断关闭。GUI_顶栏回归.json明确运行待回归，没有伪造截图或finish。
- 正式礼包数值、生产活动ID、获取渠道、累充白名单、GSheet、真实支付、DLC和必要运行回归仍待业务闭环；本次是代码/资源/配置合入，不是生产投放。

## Jenkins：真实排队，未宣称SUCCESS

旧excel及绑定export-config已失效。以当前Jolt已授权客户端的实际任务路径`run /X3导配置`成功触发，队列29901，branch/code_branch均dev_festival_11、config_source=new。取证时正在等待#1399，尚未分配本队列构建号；Jolt服务端已启动完成通知。队列与后续状态：[队列29901](http://172.20.110.29:8080/queue/item/29901/)。旧脚本读到的master构建#1398不算本次导表结果。

## 接管 / copy-and-swap清单

- 合并流程骨：按依赖顺序→原WIP完整快照→精确路径提交→三方driver→双向审计→全量隔离导表→非配置冲突用户确认→原MR追加→API merged及远端tree/内容复核。
- 本案皮：三个MR/分支ID、Claude第7版三文件SHA、8条DK、2个16语key。换下一期时更新这些键，不复制9901xxx测试夹具或产物bytes。
- 合并证据：[FINAL_合并结果.json](FINAL_合并结果.json)。大快照、完整patch、全部构建日志与可复用脚本保留在`E:/X3Worktree_BFAlbum_20261102`，没有复制到C盘增加负担。
- 原C盘礼包WT与原E盘皮肤WT已在用户追加清理授权后归档删除；业务文件先与已合远端逐项核对，日志与本地生成文件先备份。详见[11-02清理完成](清理完成_1053.md)。
- 历史11-01优化HTML为第5版录像与冻结数值阅读材料；本次最终礼包源为第7版，合入状态以本目录为准。未覆盖历史已交付HTML。

## 11-02追加清理

用户确认的六个worktree及本地分支已删除；六份ZIP和regatta残留补备份留在E盘。远端引用一致，主工程及其余六个在途工作树保留。[完成清单与接管说明](清理完成_1053.md)。
