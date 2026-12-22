# 当前唯一执行入口：T1 已收口，等用户交回 Unity

目标 dev_festival `3632a379b6e`（16:13 远端复核），正式隔离合并 `db0c08d98817`，叠加不冲突W后树 `310ad24a96c0`。本轮不操作任何 MR。

- 本地 ExportTable/GenCSharp：exit 0；三服：各 0 错（three_server_builds.json）。
- GameMainLogic：最终含两份gift生成消费方，7427源0错；最新目标逐源核对实际代码差异0（GameMainLogic_latest_source_binding.json）。目标新增Editor代码125源0错，产物在 D:/X3MainUpgradeOffline_01a1a18e_20261105/Framework.Editor_latest3632/result.json。
- 回退工具 Restore-MainSnapshot.ps1 / x3_restore_inflight.py：11故障/守卫演练与独立12项检查通过；原H+W客户端7242源及三服隔离重建0错。真实现场尚未回退或升级。
- 按16:0x裁决：冲突W只留原patch，标量import偏好用T，T删掉的两组旧钓鱼资源不再激活；不冲突来源保留。原1318保护包不删。

当前共享现场 owner=user(linkang)，HEAD仍ef3fedabe6ca；最近status1319（新增io.tsv），本窗口未改主仓源码、未stash/merge、未停服或重编Unity。

T2：已报“准备写主仓”，等leader明确用户空出。确认后先重新冻结1319及全部SHA、刷新保护patch/偏好和进程快照，生成本轮journal并dry-run，才开始写入。T3从确认后+30分钟；T4再+30分钟。未知漂移拒覆，不占用户仍在使用的Unity。

本页仅记录离线准备与等待状态，不代表实机、录屏或GUI验收完成。
