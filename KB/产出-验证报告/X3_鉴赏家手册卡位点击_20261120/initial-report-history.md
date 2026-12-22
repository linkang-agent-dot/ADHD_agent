UUID：01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498

受众关心：master/df修复是否可审、覆盖哪些卡位、是否实机及怎么生效。

已提交两个MR，均为opened、mergeable、无冲突，**未合入**。master !5940已指派zhangli；df !5941待leader审查后合。

|目标|MR|分支|commit|
|---|---|---|---|
|master|[!5940](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5940)|`fix/cardbook-handbook-click-master-20261120`|`fc8086f8bf55e33696280e57b5411e4aac2122b6`|
|dev_festival|[!5941](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5941)|`fix/cardbook-handbook-click-df-20261120`|`514c545c4d5f9cd1aae700c8d2a87a38ffb37e0e`|


实际改动：两支均仅`client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs:111-113`，3增0删。OnAutoLoad后给`m_GoSlot/Card`的MiniGameCardItem补同节点现有EventTriggerListener引用，随后克隆卡位时继承此引用，由原Start方法注册原详情回调。未改共享MiniGameCard.prefab、其他业务或B的工作树。

排查范围：普通/黑金两个页签、全部章节共用唯一Slot/Card模板，统一走RefreshPage→CreateAndRefreshChildren→RefreshSlot。两个页签按钮本身在Auto_UICardBookHandbook里已绑定；无需额外改页签。代码仅绑定现有组件，不新增点击处理、不重复注册、不更改奖励/许愿/分享/频道规则。

验证：修前静态绑定断言失败；修后两支通过。两份准确提交树均完成Unity自带Roslyn离线GameMainLogic全量编译，master 7724源/df 7729源，均exit0、0错误、306条warning（详日志）。编译源码SHA与交付文件一致。diff --check通过，正常commit/push钩子，未用--no-verify。ls-remote匹配上述完整commit，两支未推送提交数均为0；GitLab回读均仅1文件、3增0删。

**未实机复现过，未验证修后真实点击，未录屏。**未连接/改动共享Unity或主仓client。派单允许不能独占设备/编辑器时在MR明示未实机。本轮GUI inspect通过；finish仅因普通/黑金两页缺新鲜实机证据未通过，不能算GUI运行验收完成。

线上证据边界：4812起暴露、4818仍在、两名投诉玩家245次点击为派单继承结论；原始UI记录、线上构建源码/CDN清单未随当前任务提供，本轮未重新取得这些原件。已附本轮可复核的最新分支源码、原prefab序列化绑定、静态链路与冻结编译证据，不把继承结论冒充亲验。

生效方式：两支x3-mr-effect-check均判定**服务器不动 × 客户端发DLC**，不改配置/协议，不需为此导表或单独出整包。当前未发DLC、线上未生效。

未决项/主对话下一步：①leader通知B仅吸收本文件OnLoad的3行，避免续册整文件覆盖；②df由leader审查后合，master由zhangli处理，本窗口不合；③发布包含对应commit的DLC后，验证普通/黑金页、已拥有/未拥有卡、切章/退出重进，以及详情后续许愿/分享/频道选择，保留现有资格限制。

证据唯一入口：`C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/README.md`。
`n【最新实机纠正】3080/32693 首格失败：原模板Click listeners=0，8克隆各1。3行OnLoad修复不完整，!5940/5941已转Draft禁止合。拟改手册嵌套prefab序列化绑定，待扩展临时资源叠加授权后验证；共享主仓当前仍有已授权临时3行，后续必须还原。
