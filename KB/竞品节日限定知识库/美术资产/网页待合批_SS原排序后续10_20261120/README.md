# SS原排序后续10：已预检，待合批

17:57精确批准29200307/29200308/29200317/29200339/29200340/29200359/29200389/29200390/29200424/29200425，原manifest SHA31afce5257c34f8b55170502e84445e25b28f1b89b82aaa84b15db164b9058fa已冻结，116项只读预检PASS。卡面按精确派送标29200307/29200389偏小；原source warnings还包含29200308/29200424/29200425，保留在原manifest及详情描述，不擅自改为这三款卡面指定标签。

本10已入队，按17:38的30–50合批等待后续精确批准；没有apply/构建/发布/GUI begin，现网SS仍181/314，不能记成191或线上新增A10。原input/host/profile/manifest旗标不改。源版本V16实比V15只追加10ID allowlist/版本与输出路径，Night及3原Sorter源码不变，原0/Max枚举和组件PathID/root SHA绑定，不扩世界昼夜等价。

后续新增来源继续用scripts/admit_ss_approved_for_bulk.py入队。凑齐后新建独立发布证据目录，将所选SS队列条目合成一个精确keys entry（保各原来源和SHA，未选条目不动），配置accept_existing_queued_scope=true；用prepare_ss_manifest_union按各ID原variant/profile合并，原source SHA先比对，警告按各精确批准并集，expected_A按新独立外观数计算。当前正式发布计数2，下一次实际合并发布触发第三批全站回归。不得把每10源包算一次发布。

勿对本准入目录调用build/accept：无media-before/GUI证据是有意防线。最初预检因准入cfg漏source_manifest失败（保preflight.log），补为当前冻结union后preflight-retry.log通过，原源及四个受保护现网文件SHA均保持；修复已回到可复用准入工具。新JSON/证据实际D，E只读，本窗设备/渲染/AWM/删除0。

[来源准入证据](source-admission.json) · [精确批准](inputs/leader_dispatch.md) · [只读预检](attachment-plan.json) · [V16字节对照](V16-version-binding.json)。
