# X3功能开发：本地导表优先（用户2026-11-03最新指令）

适用：所有功能开发窗口。此规则覆盖此前要求jolt_verify/Jenkins补触发并等SUCCESS的旧步骤；不扩大为生产发版或其他运维任务授权。

- 在自己的worktree或隔离临时目录按x3-config-export/x3-local-server手册跑ExportTable.py；exit0且无错误即导表通过。不要触发jolt/Jenkins，不等待队列。
- 禁止在共享主仓C:/x3-project执行导表，不写主仓.cs，不另开Unity，不碰master/远端热更/iGame。
- 已排队未开跑的构建只取消自己触发的那一条；已运行的不处理，其他窗口/他人的队列不动。
- 每次回报必须有完整实际命令、WT路径与commit、exit code、错误/警告及日志路径。无配置变更或本轮没导表时如实说明；旧日志不能冒充本轮新跑。
- 11-03指令中队列30537与df11@4a4773cda15临时WT特定任务归海妖01a19b0d，不由拼图窗口代跑或取消。临时WT保留并记录路径，不自动删除。

本窗口历史：自己触发的重复队列30149已于11-02取消（HTTP204），证据E:/X3SirenPuzzle40Acceptance_20261102/cancel_own_duplicate_queue.json。旧1417是历史构建，不再触发补跑。自己的拼图WT C:/x3p-wt-siren-puzzle-20261030 @9c3b59b31e74edf36efd023d34da4d296acb5c30，无新增配置任务，11-03接规则时不空跑导表。
