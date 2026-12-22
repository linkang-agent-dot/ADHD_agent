# 集卡册跳转：dev / master 最小防护

20:50加急状态：master !5508优先审合，已立即回报leader；本单使用现有等价fix分支，不重复建MR。远端新查master !5508/dev !5507均opened、非Draft、mergeable、无冲突；df !5505已合，merge eceb5af40c54d525e39d7f24aa11fb78568f0341（20:37:49 +08:00）。快照master_priority_remote.json；三处实机均未验。

目标：自动恢复页签不误开集卡册，手动集卡册/钓鱼直达仍沿用目标代码。按leader 20:40指令，各自从最新目标独立插入guard；不覆盖df整文件。

| 目标 | MR | tip | 基线 |
|---|---|---|---|
| dev | [!5507](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5507) | `425a76cd04b23bd90530cad7454bbfd1c2ceade8` | `cec53277f92973962430ec8e1f0db285420dbfdc` |
| master | [!5508](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5508) | `e34dfdf58e72b3d47104b201968ffaa38ad6fab1` | `d1dea1d6697c8b8530da66953a8b6f58ff1615d0` |

分支分别`fix/cardbook-auto-direct-guard-{dev,master}-20261112`；WT分别`D:/x3p-wt-cardbook-guard-{dev,master}-20261112`。两单正常钩子提交/推送，ls-remote与MR源SHA一致，已close→reopen触发AI重审，非Draft；未自行合并。

只改`client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs`，在IsDirectWindowTab分支开头加mAutoSwitchingTab判定并return，共6行新增、0删除。去掉插入块逐字节等于本目标基线，无整文件同步、无cherry-pick。自动状态本已由ShowActivityInfos围住RefreshChildCount/SwitchTab，本次让直达分支遵守它；玩家手动点击false不受拦截。

现查两目标源文件blob都是`8d66e749151df0d69c459a1d1c23ead00600e3ff`，已含ActvDirectWindowTab钓鱼直达，均原样保留。dev推前目标更新到e3ebec10c4d5，新增配置产物/钓鱼引导等，无本文件交集；两侧只读merge-tree exit0。这里的“最新”是本轮固定快照，不据此推断其它分支文件应整份覆盖。

两边新离线编译各exit0/0错，7601源/343引用；编译输入SHA256均为`ee10da830870f43940469996d2bfcd6d7ec0066f8007ec9ff583842373cf57d7`，与当前源一致。各子目录compile_receipt.json含完整命令/cwd，日志`D:/X3Export/cardbook-guard-<dev|master>-20261112/client_build/client_compile.log`。命令：`python C:/ADHD_agent/KB/方法论/tools/x3_client_offline_compile.py --root D:/x3p-wt-cardbook-guard-<dev|master>-20261112 --out D:/X3Export/cardbook-guard-<dev|master>-20261112/client_build`。编译器报告305条CS警告，另有分析器警告，不将其统称为既有。

## 鉴赏证只读结论

两基线`UICardBookHandbook.cs`的CertPreview均为`{ (11004, 32), (19003, 13), (7001, 11), (4302, 4) }`；OpenCert直接调用view.Refresh(CertPreview[i].id, CertPreview[i].num)，不是从当前册卡牌配置汇总。两者blob均`a165003383ddca2f2cc32ca357fad069a2b0d040`，引入历史log -S指向00a6352f950（2026-10-28，linkang）。本轮只读快照与history存各子目录，**不改此文件**，等leader/用户决定是否另补预览修复。

df的!5505仍为2文件修复；旧“df合后整份同步这两文件”的建议被20:40指令替代：dev/master跳转现已独立小补丁，预览未授权迁移。

## 验收与接手

代码/MR已提交；实机未核、未部署，C#需随DLC交付。未取得共享Unity交接，不写主仓、不换DLL，不把静态编译当GUI完成。两个gui-evidence.json均保留runtime空。

需后续实机：点集卡册→退出→再开活动中心；自动选中普通页签；手动集卡册与钓鱼直达；仅直达页签边界。df另需鉴赏证6格数量/tips/多次开关的运行证据。leader安排运行窗口后按被测源码SHA取证。

各子目录inventory/before.cs/implementation.diff/guard_history/inspection/compile_receipt/commit_receipt/publish_receipt保留可核证据；根脚本cardbook_guard_dev_master.py与cardbook_guard_publish.py按固定基线执行，禁止盲目重跑prepare/publish生成重复分支或MR。
