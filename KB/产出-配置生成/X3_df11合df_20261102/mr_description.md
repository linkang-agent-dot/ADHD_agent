卡包整合 MR !4724、!4797、!4801 已全部合入 dev_festival_11，本 MR 将其合入 dev_festival，保留双方功能。

冲突裁决：
- Role/Video 的 Display 与 Path 登记取双方新增项，保留目标已有内容。
- 保留海螺背景 UIType=6、KVK 破冰=7；黑金皮肤礼包让号为8，同时保留两套弹窗路由。源分支无正式黑金Pack行，本次不新增投放配置。
- 旧 ProtoGen 与 TABLE_DATA_VERSION 保留目标占位，合入后目标分支重新导表。禁止 squash，保留本地2-parent merge commit 07dda6fb64e。

验证：完整 ExportTable exit0；68张表双向丢行与值级审计零丢失/零覆盖；Reward零串列；Pack家族零撞号；两父i18n key零丢失；DK增量0及14114条路径无悬空；GUID通过；协议生成对比一致；LFS pointer退化0。独立task-checker无阻断。

软告警：Text新增16行仅尾部空列格式差异；资源检查15个删除均是目标此前明确清理，本次目标diff无新增删除。DK存量14条未扩大。

本轮未运行Unity或服务端实机。源分支黑金正式礼包配置仍待接入(UIType=8)。客户端界面需DLC；服务端发布方式未核。本MR合入后触发dev_festival新流程导表。
