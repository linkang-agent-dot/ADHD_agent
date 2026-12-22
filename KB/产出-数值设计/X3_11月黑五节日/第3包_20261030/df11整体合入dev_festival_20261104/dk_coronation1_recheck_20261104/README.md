# !5080 — coronation_1 DK 补核

> 历史方案，已被leader18:00“本MR不清理，既存未用不阻塞”覆盖。清理提交f0e已由7937追加撤销，当前内容精确回到5b整合树。最终结论见[coronation1_nonblocking_restore_20261104](../coronation1_nonblocking_restore_20261104/README.md)，以下仅保留取证历史。

目的：回应 leader 17:40 对旧!5055的两项要求；旧单已关闭，由现役!5080承接，不回退旧d67。最近的完整整合为5b399125fde，已包含最新df11 ae67（!5051、!5024及后进!4997）和目标82fa。其108表L1/全量导表exit0/7426源客户端0错/完整协议生成证据见../refresh_82fa_ae67/。

## 发现与决策

df11、dev_festival和5b候选的coronation_1状态完全相同：Display裸key存在，Path的keys及values都存在，视频与meta齐，GUID一致；tableResInfo无该key，exportCode=0，代码常量也无。LFS原片970820字节，本机对象缓存存在且SHA256与指针一致。不是并集只带了一处，也不是文件缺失；这是未使用的登记。

现役MechaSkin40020203仅引用coronation_0/2/3/4+idle_v5，AO106031引用idle_v5。精确key在配置、业务CS、UI prefab及资源/编辑配置中的扫描只命中Path登记。依“以df11现役引用为准，可撤未用登记”的授权，撤掉该Display五行和Path的keys一行+values两行，合计两文件8删除；原mp4和meta保留，不改tableResInfo或虚增白名单。

补充提交f0e53d0151e，tree f470b18e87c6b5f838310f0e3f18ec0768b95052，parent5b399125fde。

## 验证

- x3-repo-displaykey的`displaykey_gate.py --pre-build --ref <冻结tree>`已跑：全量objPath存活和四文件完整性均exit0，BLOCKING=0。保留两类既有WARN：5条heroChat Path孤儿、12条exportCode常量缺失，本单未扩修。
- Path_Video keys/values各366，逐位一致；现役五条视频的Display/Path/tableResInfo均保留，mp4/meta未删除。
- gdconfig、client/Assets/Scripts、TFWCore/Script、TFWConfig、Packages子树与5b完全相同。以verification.json的SHA证据沿用5b完整导表、7426源编译和协议校验；未声称本次又重跑这三项。
- 本轮只验离线登记；没有连接Unity、改界面或验证播放/实机。主仓工作区、iGame、Jenkins未动。

## 证据与下一步

state_comparison_before.json记录三支六个视频逐条状态；reference_scan_before.log为真实引用扫描；staged_review.json、verification.json和DK_gate_after.log绑定本次修改；独立增量结论见independent_guard.json。推送及MR状态以push_verified.json、MR_metadata.json为准。

等leader对新头结论；确认后按既有授权直接合dev_festival，不再问用户。旧!5055不重开，所有中间产物保留。
