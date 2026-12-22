# 集卡册跳转与鉴赏证预览：重做5416

当前交付：[!5505](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5505) 已由他人于2026-11-12 20:37:49 +08:00合入dev_festival，merge `eceb5af40c54d525e39d7f24aa11fb78568f0341`，source tip `5055c3435b98edc0141d1ce0e6a721f136e34689`。20:50加急后API新查为merged；未由本窗口合并/部署，未占Unity，实机仍未验。旧!5416由leader关闭。

分支 `fix/cardbook-jump-certpreview-df-20261112`；WT `D:\x3p-wt-cardbook-jump-certpreview-df-20261112`；基线 `8196b3c57067dc5c0000b4ca6954b7bf192625f1`。只修改UIActvMainPanel.cs与UICardBookHandbook.cs，没有cherry-pick或复制旧分支整文件。

## 修复与原因

- 活动中心只隐藏，页签控制器保存旧索引；RefreshChildCount→SwitchTempTab会同步回调OnClickActivityTab。现于直达分支入口遇mAutoSwitchingTab直接return，手动点击路径、最新钓鱼直达分支、后续普通SwitchTab与仅有直达页签的原兜底均保留。
- 鉴赏证原先4项奖励为原型常量。现按当前册m_Groups全部卡的BpFirstGotRewards，调用现役EndowHelper展开子包，只读缓存、long合并、稳定排序。固定base现查54卡6项：52003×1、230017×1、230020×31、230019×32、7001×3、11004×2；与黑金页逐格领取同源。购买/权益/发奖/配置/文案/协议未改。
- 最新prefab的Rewards宽800、居中pivot，4格200宽×0.62缩放，横排组件禁用。运行时先补齐克隆再统一绑定；启用现有HLG与childScaleWidth，按实际模板宽收间距/必要时缩整行，证书激活后强制布局。6格静态宽度800、行缩放0.970873；不改prefab。

## 验证与证据

- compile_receipt.json：新离线编译exit0/0错，7613源/343引用，307警告（未逐条证明既有）；日志 `D:\X3Export\cardbook-jump-certpreview-df-20261112\client_build\client_compile.log`。源SHA与最终提交逐一一致。
- 编译命令：`C:\Python314\python.exe C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py --root D:\x3p-wt-cardbook-jump-certpreview-df-20261112 --out D:\X3Export\cardbook-jump-certpreview-df-20261112\client_build`；cwd `D:\x3p-wt-cardbook-jump-certpreview-df-20261112`。
- task_checker.json：独立静态6/6通过。config_preview_proof.json独立重算配置链；static_regression.json核自动/手动分支、原钓鱼分支、缓存只读、克隆/激活顺序及0/1/4/6/12格静态边界。
- inspection.json包含实际prefab父链/布局/嵌套Slot覆盖（stripped实例不能按完整RectTransform计数）；gui_sop inspect通过。gui-evidence.json保存最终源SHA与编译日志，runtime为空，不调用GUI complete。
- commit_receipt/publish_receipt/final_verification：正常钩子提交推送，ls-remote与MR源SHA一致，非Draft且已重开审查。推送前df仅新增QTE语音资源，两代码文件无交集、merge-tree预检无冲突。

## 尚未验证与接手下一步

实机未核：点集卡册→退出→重开黑五狂欢；手动集卡册与钓鱼直达；仅直达页签场景；鉴赏证6格视觉/数量/tips及重复打开。编译与静态检查不等GUI运行通过。

客户端CS须随DLC发布。leader审合此df MR并关闭旧5416。下游以20:40新指令为准：dev/master分别独立加最小guard，已提!5507/!5508，禁止整文件同步；两支鉴赏证预览仍写死，本轮只读回报，未授权迁移。详见../CardBookJump_dev_master_最小防护/README.md。未改!5490/!5483/!5496/!5497。

原MR描述及差异、最新df源快照、当前implementation.diff都保存在本目录。父目录cardbook_jump_*脚本可重放排查/实施/验证/发布过程；只按固定base重放，改动后重新编译，不拿旧证据冒充当前源。
