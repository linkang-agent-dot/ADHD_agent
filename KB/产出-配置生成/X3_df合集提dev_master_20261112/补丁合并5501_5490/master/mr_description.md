本MR集中待合补丁，用户仅需审合master !5501与dev !5490。本轮源tip`51a1c0aea1be4581ec65a014e82e26829949c562`。

- 集卡册跳转：UIActvMainPanel.OnClickActivityTab的IsDirectWindowTab入口增加mAutoSwitchingTab时return及注释，6行新增、0删除；无整文件同步，保留本分支手动集卡册/钓鱼直达及既有改动。
- 私密皮图标：ActvOnline 100657.ActvIcon、ItemObtain 101920.ObtainIcon由DK_img_Activity_bf_icon_3改DK_img_Activity_bf_icon_1。master保持ad原2格修复不变；dev补同样2格，仅字段级修改，不覆盖整行其它值。
- **不含鉴赏证预览修复**：dev/master仍是CertPreview四项原型常量，按指令未动。df !5505已合入，merge eceb5af40c54d525e39d7f24aa11fb78568f0341，包含df跳转与配置预览。

验证：本轮离线编译exit0/0错，7599源/343引用，日志`D:\X3Export\bf-patch-bundle-master-20261112\client_build\client_compile.log`，命令`C:\Python314\python.exe C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py --root D:\x3p-wt-bf-smallbundle-master-20261112 --out D:\X3Export\bf-patch-bundle-master-20261112\client_build`，cwd`D:\x3p-wt-bf-smallbundle-master-20261112`。guard编译SHA`ee10da830870f43940469996d2bfcd6d7ec0066f8007ec9ff583842373cf57d7`与提交一致。原代码去掉guard新增块等于本轮修改前源文件。只读merge-tree对最新origin/master exit0，正常钩子提交推送，未绕过检查。

本轮TSV/资源与ad原tip逐字节一致，仅追加CS防护；保留其原本图标导表证据，本轮按要求新跑客户端编译，不重复导表。

代码与编译已验，**实机未验、未自行合并/部署**；未取得共享Unity交接，不改主仓/换DLL。CS须随客户端DLC发布，配置部署与DLC配套。待实际走集卡册退出重开活动中心、手动两类直达及仅直达页签边界；不宣称GUI完成。重复跳转MR !5508在内容纳入本MR后关闭。

证据：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/补丁合并5501_5490/。

---

以下保留原功能范围/固定基线证据；当前tip和本轮门禁以以上汇报为准。

## 改了什么
- `ActvOnline` 100657「黑五挚礼」（节日总累充·私密皮）的 ActvIcon：`DK_img_Activity_bf_icon_3` → `DK_img_Activity_bf_icon_1`
- `ItemObtain` 101920（艾琳娜「月下私语」获取途径）的 ObtainIcon：同上

## 为什么
`DK_img_Activity_bf_icon_3` 是死链：黑五活动图标只出过 bf_icon_1/4/5/6（KB `产出-本地化与美术\X3\黑五活动图标背景_20261026\_FINAL_候选\`），客户端 Display/Path 里也从来没注册过 bf_icon_3。这个名字是 999fbf19566（11-11）克隆万圣 100661 时，照万圣的 `halloween_icon_3` 起的。
改成黑五累充 100652 正在用的 bf_icon_1：同系列、零新美术。

被否决的方案：给私密皮累充单出一张 bf_icon_3。现在没有美需单，而且这个活动全程开、11-13 就上，等不了出图。

## 验证
在 worktree `C:\x3p-wt-bficon-df` 本地跑 ExportTable（X3_CLIENT_ROOT=worktree/client，带上 df 的 DisplayKey），exit 0，`generate localization bytes success` / `MD5 values generated` 都出了，零 Exception。
diff 只动了两格（word-diff 已核）。

## 生效
纯配置。服务端走同步配置；客户端要跟下一次 DLC（100657 这行本身也还不在线上 DLC 里，要一起带上）。
df 对侧 MR：!5498。