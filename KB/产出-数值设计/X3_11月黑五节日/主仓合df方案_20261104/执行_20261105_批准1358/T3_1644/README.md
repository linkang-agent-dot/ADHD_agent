# 交还入口：主仓已升级，30978/3080登录已核

共享主仓、本地三服和Unity的环境升级已完成。19:28真实登录30978/3080，19:45再次核到Play、协议2654、无编译失败及三服存活。Unity保留Play；归属交回leader供后续录屏。**这里只验环境启动/协议/登录，不验具体活动、购买或成片。**

## 已落地

- 分支保持`local/bf-df11-merge-20261027`。新HEAD：`01f37379e9e256ea1e4baa1d6255284238cca7d7`，双父为原H `ef3fedabe6ca7e258ecf5afd08da5bc69e8e7304`与目标T `3632a379b6e160a12cc19377ee3330d533cc080b`。真实合并树精确等于核定M树`d4846291d0e74609f5312a5a0b4e54e058cf17c5`。
- 本地`ExportTable.py`和`GenCSharp.py`均exit0。客户端、Game/Map/Center四份ProtoGen各576文件MD5一致，构建后再核一次仍一致。见`main_*receipt.json`、`T3_four_copies.log`及`runtime/build-20261105T101116045198Z-3.log`。
- 三服均真实编译0错误。新一轮Center65、Game3080、Map3080启动成功日志分别为18:17:03、18:17:45、18:18:37；见`T4_build.receipt.json`、`T4_start.receipt.json`及`runtime/bootstrap/`。
- 非冲突W回放后保持未提交；冲突/四张老虎机和多倍券业务表留原patch。`io.tsv`原字节保留。最终status基线328项、SHA256 `fcc922a1f492f9d673e8eb038528e1aa3baf94b8a2511c116ff94caea4063b78`，见`final_status.txt/.nul`及`final_environment_snapshot.json`。55场景SHA全未变。原1319项逐项记录：898原字节生效、310当前字节变化、111原路径不生效；原像全部留patch。
- Unity导入新增23项status，并改变1项原有dirty元数据，共24处：纹理导入规范化/序列化和图集打包缓存，GUID变更0。当前328项全部在19228路径journal许可范围；新增clean-H图集原像已补齐，见`Unity_import_source_effects.json`、`Unity_import_effects_registration.json`。这些均未提交。
- 仓库视频合并规则按同一策略函数、精确暂存LFS内容核656/656、阻断0：`staged_merge_video_policy.json`。其余提交钩子保留，ClientRules 47/47。存量UISaveData路径提示仅记录于提交log，未扩修。

## 运行证据与后续边界

实际Unity编译：`native_client_compile_verified.json`，原始bridge证据`http_login_events.json`显示`isCompiling=false`、`scriptCompilationFailed=false`，已加载协议2654及MD5 `9BB9853626650F762596D9B846CAB1B5`与源一致。初始HTTP重编240秒超时是资源导入耗时，保留失败receipt，不冒充成功；最终以Bee exit0、native标记及实际登录补证。

实际登录：`login_verified_http.json`、`handoff_live_runtime.json`；真实GameView `login_30978_3080.png`已自看，显示登录后的既有周年玛琳娜皮肤自动促销弹窗，未购买。GUI记录仅当前环境登录视图，`../gui-evidence.json` finish/complete已过。最终独立只读三项复核3/3、阻断0：`final_three_checks_report.json`。

后续窗口只需取得owner，按328项新baseline保护现场后开展各活动本地造状态/录屏，不再沿用旧1318行，也不用重跑本轮升级。具体3735/海妖等界面、奖励逻辑和连续MP4由对应录屏任务验收。工具复用说明见`KB/方法论/tools/X3共享主仓升级_保护与验证.md`。

## 原像与回退

原现场实际1319项：原1318外新增用户窗口的`io.tsv`。完整raw patch为`D:\X3MainPatch_01a1a18e_20261105_1648`，SHA256 `780aea28f22db2af5aac9e645d3ab9c366b05acfdf17049bc6685ca223893d7f`。已独立逐项解码复原核SHA，真实执行前dry-run通过。辅助stash为`a06434fab9446aafd1ffc715cc2ef7959a7c72c2`，保护ref为`refs/codex-backups/main-upgrade-01a1a18e-20261105-1644`；不要盲目stash pop。

现场真实运行回退未执行。已验证的是源回环、11个故障/守卫演练、执行前真实dry-run及旧H+W双端重建；不宣称实际完整回退跑过，也不承诺旧DLL/MVID原字节。最终profile取消了过期hold重用，恢复时必须重新停Play/建立维护hold；代码执行失败包会被拒绝。

需在正确owner下执行的一键回退（先校HEAD/全部路径SHA，遇未知编辑会拒绝；包含停服、原像恢复、重建启动和运行核验）：

```powershell
pwsh -NoProfile -File C:\ADHD_agent\KB\方法论\tools\Restore-MainSnapshot.ps1 -PatchBundle D:\X3MainPatch_01a1a18e_20261105_1648 -Journal "C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\主仓合df方案_20261104\执行_20261105_批准1358\T3_1644\transaction\live-journal.json" -RunId main-upgrade-01a1a18e-20261105-1644
```

`D:\X3MainFreeze_01a1a18e_20261105_1648\files`是指向主仓的只读输入junction，**不是备份**；恢复真源是独立raw patch。旧保护包、worktree及中间产物全部保留，不做清理。本轮未动旧df11 MR线、iGame、Jenkins或任何`.unity`文件。
