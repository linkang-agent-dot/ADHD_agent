# coronation_1 最终处理：既存、未使用、不阻塞

依据leader18:00新指令，本MR保留coronation_1既存登记，不做孤儿清理。AI只看diff附近而误判未登记：df11/目标/候选均有Display裸key、Path keys与values，视频和meta也在；仅tableResInfo未列入，而现役配置未引用该key。传奇版现用0/2/3/4+idle_v5，因此运行时不会因本活动请求_1，没有业务影响。孤儿清理以后另说。

先前清理提交f0e53d0151e已由追加提交7937ab7a243撤销，不改远端历史。恢复后完整Git树8a051914d57063bae0998fa28f544d10f92baef0与清理前5b399125fde完全相同，净配置/资源效果为零；两文件登记恢复，mp4/meta从未删除。旧dk_coronation1_recheck_20261104是被此决策覆盖的历史方案，不能作为当前交付结论。

新鲜DK门禁见DK_gate.log：--pre-build --ref该树，objPath/四文件完整性均exit0、BLOCKING0，原两类WARN保留。全树相等证明5b的完整导表exit0、108表L1/语义、54+190项bytes、7426源客户端0错、完整协议生成及15项独立守门证据适用于当前内容；没有伪称重跑导表/编译。

现役MR为!5080，旧!5055已关闭。实际远端与MR状态见push_verified.json/MR_metadata.json；独立增量复核见independent_guard.json；等待leader对当前新头结论后按用户授权直接合dev_festival，无需再问用户。GUI/视频实播未验，不碰Unity/主仓工作区/iGame/Jenkins。
