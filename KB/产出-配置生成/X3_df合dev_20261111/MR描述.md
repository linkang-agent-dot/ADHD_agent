将 dev_festival 的代码、资源和配置整体合入 dev，并保留 dev 的既有修复、捐献活动下线及最新背景券热修。

合并：d50fcf29eeb（dev c250e72696f + df 3c85f25acd8，真实双父合并），随后 4fcd3f13ec6 补入 dev 最新 4920adaceef。两次合并均零冲突；不反向合入 df，不 squash。

验证：配置 L1-L4、双父 i18n key、未改行检查通过；39 张表零丢行、零覆盖。本人 D 盘 WT 本地 ExportTable exit 0，三签名齐、无 Exception/Traceback。补入最新 dev 只影响 5 个服务端文件，client/gdconfig 与已验版本完全相同。客户端离线编译 0 错（305 警告），GameServer.Hotfix 编译 0 错（3187 警告），规则测试 47/47。check_proto_gen.py --ref HEAD --all 通过，协议生成代码与生成器一致。原 hook 的生成失败系稀疏范围缺少生成器依赖，补齐同分支依赖后完整重跑通过。

资源检查的吞没提示已对照删除提交：dev 主动下线捐献活动/合并重复贴图，df 主动删除旧服务端技能；对侧未改相关文件，df 新资源对被删 GUID 零引用。9 个双改文件保留双方正交改动。此次是整支历史合并，保留源分支已有生成产物；未追加本地导表产物。

发布：包含协议与客户端/服务端变更。MESSAGE_VERSION=2670；需要相应服务端部署及客户端发布，不能仅靠配置热更生效。客户端具体 DLC/整包分组未核；未操作环境部署。未手动触发 Jenkins/jolt。

证据：D:/X3Merge_df2dev_20261111/audit/。推送仅跳过 Claude 配置 AI 审查（账号用量耗尽），其他 git hooks 正常执行；pre-push 0 硬拦截，存量 i18n 软告警另见日志。
补充复核：四份 ProtoGen MD5 清单已对账（dev=577、df=581、合并=581、本地新导=586）。入库合并清单与本地新导共 39 项不同；本地新导 586 份 bytes 与其清单逐一自校验 0 错。这证明最新 TSV 可导出，但现存入库 bytes 尚不是新导结果；合后必须由目标分支的正式导表流程重生成，禁止把旧 bytes 当本次最新配置发布。

合并权限：MR 当前 mergeable、has_conflicts=false、squash=false；API 回读 user.can_merge=false，带 SHA 的合并请求返回 HTTP 401。当前账号无 dev 合并权限，需 Maintainer 点击合并。
