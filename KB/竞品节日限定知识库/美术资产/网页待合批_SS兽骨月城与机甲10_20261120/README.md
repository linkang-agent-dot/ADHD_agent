# SS兽骨月城与机甲10：已预检，待合批

10款精确批准媒体已冻结并通过只读来源预检，卡面偏小按本次精确派送：29200385，原manifest其他警告保留详情。没有apply/构建/发布/GUI begin，不能计成已上线或新增外观。原输入/宿主/profile/manifest旗标不改，新产物实际D，E只读。排除ID：无。

队列当前10款，按30–50合批，继续接后续精确批准，不因每10款报审单独发布。下一批新增来源可继续用admit_ss_approved_for_bulk.py登记；不要对本目录调用build/accept，缺media-before/GUI证据是有意的防线。

凑齐后新建独立发布证据目录，把选中的SS队列条目合成一个exact-key entry（保每份原来源与SHA，未选条目不动），配置accept_existing_queued_scope=true；用prepare_ss_manifest_union生成正式多来源scope，按各ID的source_native_variant_by_id及profile合并，卡面警告并集，expected_A按新独立外观数重算。当前正式发布计数0；第3次实际发布或2026-11-21T03:00:31.505643+08:00先到触发全站回归，正式发布前重新读全局节奏。不得按源包数重复发布计数。预检版本不自动给新版资格；源变化先对冻结SHA，不覆盖旧批准。

[来源准入证据](source-admission.json) · [精确批准](inputs/leader_dispatch.md) · [预检](attachment-plan.json)。

前5款visibility_v17、后5款visibility_v18，各自原profile与APK绑定；V16→V17→V18实际源码差异只包含精确allowlist、版本号和输出路径，原Night和三Sorter逐字节保持。预检120项通过，保护的页面/manifest/overlay/动态缓存四份SHA未变。[版本核对](V17_V18版本核对.json)。本批还未达到30–50合批，现网SS196/314；不能写成206已上线。
