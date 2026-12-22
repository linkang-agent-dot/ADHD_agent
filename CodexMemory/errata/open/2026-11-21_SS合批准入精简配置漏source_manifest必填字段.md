# SS合批准入精简配置漏source_manifest必填字段

- 日期：2026-11-21
- 现象：只读SS准入预检在adapter构造provenance时KeyError source_manifest，未apply未登记队列
- 根因：新建准入配置未完整核对既有adapter读取的必需字段，漏了真实来源union路径
- 处理：补source_manifest为当前冻结union，保首轮失败日志，在原目录续跑只读预检；不重建目录不apply，成功后登记合批队列
- 状态：排查中

- 再犯 2026-11-21：只读预检最后组装来源证明时KeyError provenance

- 再犯 2026-11-21：技术5首轮只读预检找source_fields_checked_each_frame失败，尚未apply
