# MR1183 快速切换 GameServer：etcd NodeID 租约未释放

- 时间：2026-08-06
- 场景：3080 主仓 GameServer 停止后立即启动 MR worktree GameServer。
- 现象：进程正常 exit 0，但日志显示 `NodeID 3080 already used` → `InitDiscovery Failed` → `Server Start Failed`。
- 根因：旧 GameServer 退出后，etcd discovery 中 PlayService/NodeID 3080 的租约尚未过期；端口已释放不代表服务注册已释放。
- 绕道：不改 etcd、不强删注册；等待租约自然过期后重试同一启动命令，并以 `PlayService started` + 26080 监听双证据验收。
- 防复发：本地 GameServer 切版本时，停服后至少等待 discovery 租约释放；端口检查与 etcd 注册检查缺一不可。

- 再犯 2026-08-28：dev_festival GameServer 启动日志报 NodeID 3080 already used，随后 Server Start Failed

- 再犯 2026-11-02：查询server/GameServer/Modules/EnsureDBIndexes*触发os error 123

- 再犯 2026-11-06：搜索server/GameServer/Tgs时该目录不存在，rg报os error2。

- 再犯 2026-11-12：把不存在server/GameServer/Service加入rg多根导致os error 2

- 再犯 2026-11-24：kill候选GameServer后立即启动的PID退出，日志NodeID3080 already used；Popen返回不代表已就绪

- 再犯 2026-12-08：定位棋盘 IsLocked 时把 server/GameServer* 当路径触发 os error 123
