# SS后半第六批批准5：已预检，待合批

5款精确批准媒体已冻结并通过只读来源预检，卡面偏小按本次精确派送：29201135,29201517，原manifest其他警告保留详情。没有apply/构建/发布/GUI begin，不能计成已上线或新增外观。原输入/宿主/profile/manifest旗标不改，新产物实际D，E只读。排除ID：29201279,29201038,29201247,29201455,29201658。

队列当前15款，按30–50合批，继续接后续精确批准，不因每10款报审单独发布。下一批新增来源可继续用admit_ss_approved_for_bulk.py登记；不要对本目录调用build/accept，缺media-before/GUI证据是有意的防线。

凑齐后新建独立发布证据目录，把选中的SS队列条目合成一个exact-key entry（保每份原来源与SHA，未选条目不动），配置accept_existing_queued_scope=true；用prepare_ss_manifest_union生成正式多来源scope，按各ID的source_native_variant_by_id及profile合并，卡面警告并集，expected_A按新独立外观数重算。当前正式计数2，下一次实际合并发布触发第三批全站回归。不得按源包数重复发布计数。预检版本不自动给新版资格；源变化先对冻结SHA，不覆盖旧批准。

[来源准入证据](source-admission.json) · [精确批准](inputs/leader_dispatch.md) · [预检](attachment-plan.json)。

## 本源分支的区别

本5款使用SSBack R10零附加脚本输入，原object闭包每根unsupported_MonoBehaviour均空，冻结APK在且源闭包SHA一致。zero_original_script_proof.json是source_roots映射，不是records脚本数组；不要套V16 Night/Sorter profile分支或伪造records结构。原input历史qualification和host旗标保持，当前媒体资格只取18:02精确批准。其余5款29201279,29201038,29201247,29201455,29201658明确不接；本目录没有GUI begin、没有apply或发布。
