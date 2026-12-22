> **15:10全局新规后最终回执**：已在干净临时WT `D:/X3Worktrees/siren-df11-4a4773-20261103`（detached df11@4a4773cd）重新完整本地导表，exit0、0错误、343条警告（342条未使用proto import、1条稀疏WT会所素材检查跳过）、556份配置bytes，前后干净。WT保留不删。日志 `D:/X3Export/siren-df11-4a4773-cleanwt-20261103/ExportTable.log`；命令、cwd、精确commit和警告见clean_df11_WT_export_verified.json。本人旧队列30537在核查时已运行成1464，按规则不取消、不等待；不再触发CI。以下先前feature同树导表和CI排队经过仅历史。

# 海妖!4878合入与本地导表回执

用户11-03先批准“合”，随后明确改走本地导表，避免等待Jenkins队列。本次以**合入+本地完整导表验证**收口，CI结果单独记账。

!4878已解除WIP并合入dev_festival_11，merge `4a4773cda15afb5c4947e856bc80015a2756b3a0`。源head6019与验收时一致，无冲突，带SHA保护合入；API与远端、双父及原执行记录已独立核对。fetch后的合入树与已验源树均为935f04545e42855439663f85861ab9f2da28b752。

本地官方全量ExportTable于15:12:56结束，exit0，protoc/本地化/MD5三签名齐，生成556份bytes。输出D:/X3Export/siren-merged-local-20261103/official_export/ProtoGen，日志在同根ExportTable.log。所有产物单独输出，未提交本地生成bytes、未写主仓CS或打开Unity。

二进制反查：650→七天普通54008x1；1200→永久普通54007x1；榜2099资格2400。普通独立模型/待机、传奇候选1头像+idle_v5+原0/2/3/4+SeaDragon3、拼图1/5均保持。关键四bytes与此前验收产物逐字节一致，whitelist与源相同，WT仍干净。精确SHA与proof见local_export_verified.json、local_source_tree_proof.json。

CI：按原指令运行jolt_verify，原文“触发失败: 任务不存在: excel”，exit3。去重后直连请求config_source=new、branch/code_branch=dev_festival_11，排队30537。它仍在后台，不冒称已有build/SUCCESS/FLOW=new，也不再阻塞用户最新要求的本地导表收口。

本次只合源与导表，不热更、不部署iGame、不动master/主仓/Unity。旧ROI等未完成事实保留；用户已撤销旧WIP禁合条件，不把允许合入写成新增数值测算通过。

独立最终验收7/7通过，见独立合入与本地导表最终复验.md。CI仍由既有后台导表任务等待；backfill_ci_report.py只读收取其最终build/result/FLOW并自动补写reports，不触发新构建，不阻塞本地导表收口。
