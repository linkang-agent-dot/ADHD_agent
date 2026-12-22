# 集卡每日礼包业务类df单文件同步：接管入口

> **作废，禁止继续同步（leader linkang-b8 20:30更正）**：!5496 / !5497已由leader关闭，以下实施/验证信息仅为历史。两条fix/cardbook-daily-df-{dev,master}-20261112分支不再推送，不再开MR。目标多出的3行来自zoe于11-11在dev提交的有效礼包曝光埋点e630dc9b7ce；df缺该改动，不是更新版本，整文件覆盖会删掉目标功能。编译与字节一致性通过不能证明同步方向正确。今后先git log -S追差异行作者、引入提交及三分支历史，再决定逐处保留/迁移；此脚本链不得直接重跑。

用户要求：!5490/!5483保持原状，从各自最新origin/dev、origin/master另开fix，只把df版本UICardBookDailyPack.cs逐字节补齐，核依赖、离线编译0错后提两个小MR并close→reopen，不自行合并。

| 目标 | MR | 已核远端tip | 状态 |
|---|---|---|---|
| dev | [!5497](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5497) | `a3f8a86077722765f05d3c032f3076068f1e43fc` | leader已关闭，方案作废 |
| master | [!5496](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5496) | `0af1cfd46c5e41689d942b929f9764353214d139` | leader已关闭，方案作废 |

## 改了什么、为什么

两基线该CS blob均为44b62b8efcb，df为579e86d81fa85f4e0a9c8421f4efe67e91027827。差异只有RefreshBuyAll删除3行（1行注释＋2行PackViewTracer.Seen调用）；没有新类型/成员引用。该项会减少这次刷新曝光上报，未证明它属于重复曝光，也未验证其它入口上报，不将其描述为新增包装。

当前已带df完整字节，SHA256 `da80cb0701577b0946a8f7a3a803c9c3b64ffe4e1af0d22d47c429805b769286`。UICardBookDailyPack.prefab三支blob均4e86220944f；UIBlackGoldSkinPack.cs均bd45c112343，保持原状。购买、权益、价格和控件代码的保留部分与目标旧版逐字节一致。

## 验证与证据

- inventory.json与两份source.diff：固定dev8a6ab5addcb/masterd14618a7230/dfc7a875ec3b1，只有1个删除块、0增3删；源文件快照及blob已存。
- dependency_check.json：先核两目标GiftUtils（权益/全购解析）、PrivilegeMeta.CheckPrivilege、GiftMeta（查询/购买）、PayMeta.IsGoldBrickMode、UIHelper（价格/单行适配）、导航Refresh、SlotItem.BindData声明均存在。保留代码无新增依赖。
- inspection.json：从三支相同prefab抽取真实BuyAll与Btn RectTransform父链、锚点/位置/尺寸/pivot，并核OnLoad/RefreshBuyAll绑定；gui_sop inspect通过。布局/实机不作为本单MR迁移的完成声明。
- dev_compile_receipt.json：7583源/343引用；master_compile_receipt.json：7599源/343引用。两侧均exit0、0错误，各307警告（305 CS＋2分析器，未逐条证明既有）。日志分别D:/X3Export/cardbook-daily-df-sync-<dev|master>-20261112/client_build/client_compile.log；client.rsp含最终被测源路径。
- commit_receipt与final_verification.json：相对各自基线只1CS、0增3删，HEAD blob与df完全相同，工作区干净；ls-remote/API源SHA一致。正常提交/推送钩子通过，未绕过。
- 推送前fetch：目标新增HeroChat资源/表/版本项，不涉及本次文件；只读merge-tree无冲突，证据publish_receipt.json。未把目标更新的文件搬入本MR。
- 两份publish_receipt.json记录每单close→reopen及API确认；新AI只按匹配当前SHA的评论记结果，未返回则pending。未自行合并。

编译命令：`python C:/ADHD_agent/KB/方法论/tools/x3_client_offline_compile.py --root D:/x3p-wt-cardbook-daily-<dev|master>-20261112 --out D:/X3Export/cardbook-daily-df-sync-<dev|master>-20261112/client_build`。

## 发布与未验边界

客户端CS须随DLC交付。本单不改配置、资源或prefab，因此未跑ExportTable；未操作共享Unity，实机显示/按钮/曝光BI、真包均未验，GUI ledger runtime保持pending，不报GUI完成。原合集两个MR没有被本任务修改。

## 复用与历史

现役脚本cardbook_inventory.py→cardbook_inspect.py→cardbook_setup_compile.py→cardbook_commit_publish.py→cardbook_finish.py在上级目录。先确认源blob和依赖差集，复用离线编译，再独立小MR；不复拷已经相同的资源文件。
稀疏客户端WT必须检出仓根/scripts/（正常提交视频校验器在那里）；首次遗漏导致两提交被钩子拦截，已补官方脚本正常重试，保留*_commit_missing_script.log。补校验脚本没有改变CS编译输入，不重复编译。
