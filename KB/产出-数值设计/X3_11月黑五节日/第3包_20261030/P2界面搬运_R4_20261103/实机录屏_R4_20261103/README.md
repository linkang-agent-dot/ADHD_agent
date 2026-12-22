# 老虎机R4六主题录屏与P2对照

六条连续实机成片已录完、完整解码并逐片抽帧复看。只走bridge，无鼠标键盘/前台操作；主仓已精确还原，Unity已交回leader。当前是**录屏交付，GUI仍未通过**；[视觉问题清单](视觉问题清单.md)列明全部观察。

|主题|时长|成片|
|---|---:|---|
|主界面与真实抽奖|20.767s|[播放](movies/01_main_final.mp4)|
|每日六档与前往|19.400s|[播放](movies/02_daily.mp4)|
|概率与13档奖励说明|18.133s|[播放](movies/03_rules.mp4)|
|累计阶段与奖励详情|25.467s|[播放](movies/04_stages_r4.mp4)|
|普通兑换入口与未开放状态|14.267s|[播放](movies/05_shop.mp4)|
|排行榜真实入口|11.233s|[播放](movies/06_rank.mp4)|

均为左连续GameView、右步骤/时间点/通过或问题标记，2000×1740、H.264、yuv420p、TV range；30fps为输出编码，原始实际采样约24～27fps，不以补帧评价性能。每片同名`_steps.json`保存实际标注，原帧与连续原片保留D盘。

## P2/X3并排

[主界面](P2并排对照/01_主界面.png) · [每日](P2并排对照/02_每日任务.png) · [概率](P2并排对照/03_概率规则.png) · [累计阶段](P2并排对照/04_累计阶段.png) · [兑换入口](P2并排对照/05_兑换入口.png) · [榜入口](P2并排对照/06_排行榜.png) · [结果浮层](P2并排对照/07_结果浮层.png)。两边原图均等比完整展示，P2均来自用户实录并标时间点；源片未录到的三类内页仅比对应入口，图上已明确。

## 业务证据与环境恢复

QA32491/3080，原累计4次/20铲/50分；本轮真实6抽均5倍（总10次/50铲/180分），未注入积分或领奖状态。主片一次真实抽奖；其余五次为真实准备第二阶段门槛。每日211597266、阶段90379102均真实Req/Ack0，分别19001+1；榜真实PullRankListAck0。服务器[同轮日志](证据/server_evidence_before_cleanup.log)与各片result/步骤时间可复核。没有改30978，没有换服务器Hotfix、配置或进程，没有iGame、部署、Jenkins或改服时间。

测试新增资源均回到开工前0：[回收确认](证据/qa_cleanup_confirm.json)。QA的真实抽奖/每日/阶段进度保留，未伪造回退。

还原41个原像文件SHA，移除27个清单新增文件及1个空目录；主仓1318条状态逐条与R3开工前相同，分支/HEAD不变。GameBoot从未写盘、SHA与HEAD相同，17项有类型/存在性的登录偏好完全匹配，原MVID5b9e15c1恢复，非Play/非编译/UID0/sceneDirty=false/录屏null，自己的bridge worker退出0。机器证据：[文件与status](证据/restoration_sha_status_reconciliation.json)、[Editor](证据/restored_editor_state.json)、[偏好](证据/restored_identity_result.json)、[交窗](证据/handoff_to_leader.json)。

## 提交与复验边界

生成的六页prefab已提交`072224e40920e4056c72f913b96d515cd543f00c`并推到[WIP !4876](https://git.tap4fun.com/x3/x3-project/-/merge_requests/4876)。机器核远端=本地=MR SHA，origin..HEAD为空；这是feature→WIP MR，未合到dev_festival_11，GitLab仍has_conflicts=true。WT余838项是接手时既有在途改动，未纳入本提交。

提交GUID门禁发现阶段模板已有1个悬空渐变脚本，标题克隆后变3处；仅清理三个MissingScript序列化块及组件引用后正常提交，未跳过门禁。[清理证据](证据/missing_script_cleanup.json)保存录制前后SHA。**阶段清理后未运行复验**，影片对应清理前实例，不能冒充新版本GUI已过。Builder源本轮未改，后续再生成应先修缺失脚本检查，避免复发。

静态路径/Canvas/六档/13档绑定均可解，但旧几何检查的规则文本框交叠项仍false；原git diff --check exit2，1850条全为Unity空标量的尾空格，未擅自清洗已录字节，未谎称格式全绿。GUI finish保留视觉失败及源变更失败，未complete。

## 接管入口

完整过程、桥请求、原像、原帧、失败尝试、源码指纹与配方位于`D:/X3SlotP2Port_20261103/takeover_01a1a18e/`。`04_stages_final`为旧脚本误点隐藏按钮的失败过程片，不作交付；最终采用`04_stages_r4`。当前真实阶段入口是`Root/SlotPanel/StageSummary`，旧`Stages`节点在R4隐藏。

后续修复优先：视频重复进入生命周期→结果旧装饰及背景层→规则标题/矩形边界→每日/阶段/兑换收边与空间。只在自己的WT修，重新取得owner后再做受影响页运行复验；任何旧overlay清单不可覆盖别人的后续现场。
