# 八个老虎机DK：Path平行数组修复

接手者关心：本轮只修了什么、静态检查是否足以进入新一轮冻结，以及还欠什么实机条件。**8个尾部values已补齐对应keys；2111/2111逐索引相等，原2103对与全部values字节保留。官方完整性门禁exit0。8图已按追加授权从本地LFS缓存物化，运行验收尚未完成。**

## 修复范围与根因

- 注册修复唯一WT写入：`D:/X3Worktrees/bf-slot-df-b776-20261105/client/Assets/Res/Config/DisplayKey/Path_Activity.asset`；后续新增授权仅物化其8张PNG，完整9路径见audit.json.onlyWTWrites。
- 修前：keys2103、values2111；前2103对正确，尾8值未进入反序列化字典。
- 根因已亲核：`SerializedDictionary.cs / OnAfterDeserialize`以`Mathf.Min(keys.Count, values.Count)`循环，按`keys[i]`加入`values[i]`。尾8项落在Min以外，不是单纯排序问题。
- 修法：仅在keys段末尾、values标记前插入尾8值对应的8行key，顺序与values一致。没有重排、重导、Save、改布局或改美术。
- 原值段完整SHA与前后文件SHA见[audit.json](audit.json)。修后源SHA256：`4707a88caa5a7250e83c365faa84e334812d5bc294deedceb19ad09a92c1102c`。
- 修前SHA256：`819fe3a76e4c07047e3cbc31ab9c8a3b1cbcb3daf21a1c2da97d247fd7c2453b`。完整预像保留在`Path_Activity.before.asset`，不是回滚授权。

八个完整key：

```text
DK_img_Activity_slot_machine
DK_img_Activity_slot_button_bar
DK_img_Activity_slot_button_round
DK_img_Activity_slot_button_small
DK_img_Activity_slot_title
DK_img_Activity_slot_result_tray
DK_img_Activity_slot_shop
DK_img_Activity_slot_close
```

## 静态链路已核

每项都有且仅有一个Display裸key、`exportCode:1`、对应GUID；Path的objPath指向本WT已存在资源和meta；8个GUID各自与该资源meta完全相等、8项互异；meta为Sprite导入（textureType8）；`DisplayKeyConfig.cs`有名称和值完全相同的public const string。8项由代码常量进入Editor有效集的静态条件成立，无需改Display、常量或tableResInfo。

此外已读现役`DisplayKeySetting.asset`的runtime路径与`PathAssetList.asset`，后者含`Assets/Res/Config/DisplayKey/Path_Activity.asset`。未改二者。有效集机制亲核HEAD中的`DisplayKeyChecker.GetCodeDisplayKeys`：反射DisplayKeyConfig string字段并合入；以及本WT `DisplayKeyExtension.ToDisplayKeyAssetPath`的Editor守卫。这里是源码/数据条件核对，**没有在运行中的Editor调用解析函数**。

**8张PNG现已物化，但没有Unity导入/显示证据。** 写前8图均为LFS指针；主会话随后明确授权只物化这8图。共享缓存8对象全部存在、size和SHA256都与`origin/backup/bf-slot-r6-20261104@298edf4a5bf5204d938fb571eff1df62ea8fbc51`逐路径指针一致，故没有网络fetch。对象总1,946,331字节，操作前D盘可用21,105,082,368字节。因为8图在本WT尚未入index，基于index的`git lfs checkout`不会选中它们；按授权仅把校验过的缓存对象写到8个精确路径，未触碰共享WT、缓存、index或refs。

全部通过PNG头、Pillow完整解码、原OID及size核验；8个meta/GUID和Path未变。尺寸：machine1238×1166、button_bar504×145、button_round154×112、button_small20×72、title444×140、result_tray774×194、shop256×256、close56×56。原指针预像在`png_pointer_preimages/`；[lfs_materialization.json](lfs_materialization.json)记录各图对象、字节、尺寸、模式、盘余量及9项检查，audit.json已更新为当前实体SHA。实机owner仍需在获批环境验导入、缓存刷新与真实UI绑定。

tableResInfo在当前稀疏WT未落地；8项不依赖表引用白名单，而是已有常量来源。没有手写这个导表产物。全工程GUID唯一性未扫；仅核8项互异与对应meta，遵守不扫描全Assets的任务边界。

## 官方门禁与增量证明

|检查|结果|边界|
|---|---|---|
|`displaykey_gate.py --pre-commit`|**exit0；BLOCKING0、WARN2**|本WT全部在场四类DK文件；tableResInfo不存在维度D跳过。完整日志`official_pre_commit.log`|
|官方`check_dk_integrity.scan`修前/后内存对照|读取120个四类文件，去掉8个缺key问题、新增0；修后blocking0|只将Path_Activity替换为预像作before，其余文件同批相同。`official_before_after.json`|
|静态目标审计|audit.json所有checks通过|2111/2111、逐下标、唯一性、原2103 keys前缀和整个values字节、8项资源链、受保护文件和index/HEAD未变|
|pre-build正式tracked-set检查|**待主会话新冻结ref**|旧HEAD未含本次功能资源，当前未提交盘面不等于CI干净检出；不以旧ref失败或稀疏本地缺图作本轮正式结论|
|feature-done漏注册脚本|**被稀疏工具缺失阻塞，未运行**|官方编排依赖`Tools/x2-to-x3-migration/scripts/scan_unregistered_dk.py`，HEAD中存在、盘面未物化。本任务不扩大写域补工具，不跑必然FATAL冒交差|
|pre-save全局GUID扫描|未运行|没有Save操作，也不获准全Assets meta扫描；不把稀疏目录当全工程|
|Unity/视觉/打包/支付/录屏|**未验证**|没有启动或占用Unity；不宣称视觉通过|

WARN2已用官方修前/后快照证明完全不变：Path_Item中5个既有孤儿；12个其它Display exportCode1条目没有const。均不是这8项老虎机DK。本任务不改它们，也不把全工程WARN称为已清零。

## 证据、复现与主会话下一步

- [inspection.json](inspection.json)：写前8项链路、SHA、根因和检查范围登记；属于注册数据静态修复，不是GUI布局/视觉验收账本。
- [audit.json](audit.json)：写后逐项索引、GUID/meta/objPath/常量、LFS状态、原值段SHA、12项守恒检查。
- [official_gates.json](official_gates.json)：各档门禁执行/未执行及原因；[official_before_after.json](official_before_after.json)：官方扫描的增量集合。
- `fix_path_activity.py`保留完整预像和并发写前守卫；**本轮已执行，不能再次在已修复文件上运行**。它只接受2103/2111的原始缺陷形态，以免新状态被盲写。
- `materialize_eight_cached_pngs.py`是本轮精确物化工具，原指针和并发守卫通过后才写8图；本轮已执行，不重复运行覆盖证据。
- 没有改共享主仓、Unity、Display、常量、白名单、meta、TSV、索引、分支/HEAD或refs；只有已登记Path修复和8PNG实体物化，未commit/push。

主会话应重新冻结审查ref（旧ref5203不再代表此Path源SHA），更新相关台账引用；按新ref运行正式pre-build门禁。后续实机owner导入已备好的图片、重进Play后，用真实入口核8项资源及图像绑定，取得新连续录屏；不复用旧R5视觉证据。
