# 双倍券 Viewed 俄语标签修复

已提 [MR !6021](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6021)，`feature/coupon-viewed-ru-master-20261122 → master`。API回读 opened / can_be_merged / has_conflicts=false / merged_at=null；本轮未合并、未触Jenkins、未发布。

## 交付改动

仅 `gdconfig/tsv/i18n/Text__Text.tsv` 中 `TXT_GiftCoupon_ViewedPack_3740` 的RU一格：`Недавно просмотренный пакет` → `Вы смотрели`（您看过的；当前卡片即所指礼包）。其他15语、其他表格字段、C#/prefab、奖励数量、价格及支付链路均未改。

master正式分支/工作树：`D:/x3p-wt-coupon-viewed-ru-master-20261122`；基于 fresh-fetch master `f08fb95f26f7e9543082f89c18cfbe3850cb7818`，使用该分支官方 i18n_translate.py import精确单格重做，未搬入df整行。真实提交 `f0073de1792d47d621b9ee34f238a28180ed8c07`，1文件1+/1−。master改动行57025、列12；其余格逐格比对不变。

最初GUI候选在独立稀疏树 `C:/x3p-wt-coupon-viewed-ru-20261122`，base origin/dev_festival `7e3be92070c08d77da5a08666cebef6336a1a3a0`，表58,502行、改动行57028。该树保留未提交的同一RU候选，未推送；它不继承我们的旧1b91881候选。master已单独移植，key/原RU/新RU一致，分支与表快照不混用。

## 根因及真实运行

Viewed语言键由10张券包卡共用。固定210×42文字框，字号26，换行且纵向Overflow；旧RU过长跨三行并压到限购/购买区域。新RU实测一行，preferredWidth173 / preferredHeight30 / lineCount1 / 实际字号26；没有缩字、改坐标或加宽红条。

使用唯一现有Unity + 本地QA32850/3080，通过真实 `UIHelper.OpenGiftCouponShop(2810006)` 定位传奇卡；没有购买、长录屏或主仓CS同步/编译。截图使用现场旧UI程序集，所以没有超哥原量删除线/绿色终量——不是数量逻辑退化，本次没有修改那段代码。

真实截图在 `D:/CodexEvidence/X3_Coupon_Viewed_RU_20261122/`：
- `ru_fixed.png`：修后RU单行，已由leader目视认可。
- `cn_unchanged.png`：同卡中文一行130×30。
- `en_unchanged.png`：同卡英文未改，原文仍有既有两行268×60溢出；本次未扩改，不声称英文原本无问题。

`gui-evidence.json`按RU修复范围complete检查通过，CN/EN保留未改回归证据与上述边界。

## 官方导表、推送及MR证据

在master工作树执行官方ExportTable一次：exit0，InputPath指向该WT tsv，protoc / generate localization bytes / MD5三签名齐全，导出ru.bytes包含新文案。日志：`D:/CodexEvidence/X3_Coupon_Viewed_RU_20261122/master-export.log`；`master-export-receipt.json`保存出口与二进制指纹。产物留WT且未提交、未灌入共享Unity或生产。

push通过原钩子；新鲜PUSH-VERIFY明确远端功能分支等于本地f0073de179。`push-verification.json`另证ls-remote SHA完全一致、origin/branch..branch未推提交为空。master尚未含该修复，通过MR等待审阅。`master-conflict-check.log`实算无冲突，API也回can_be_merged。

`mr-detail.json` / `mr-changes.json` / `mr-verification.json`保存最终回读。GitLab将65MB Text.tsv当binary，不返回逐行diff；API明确只改Text.tsv一个文件且head SHA恰为本地逐格核验提交，单格结论来自同SHA的Git对象/`master-single-cell-verification.json`，没有假称网页提供了文本diff。

## 恢复与接手

本轮仅临时覆盖RU该键的内存LC值。退出Play前恢复该键、原中文、账号/语言Prefs及Boot UUID；退出后再次校原Prefs和编辑态UUID。`restore-receipt.json`实证 playing=false、compiling=false、uid0、Prefs/Boot匹配备份；主CS仍原SHA `8b730f6bca859bb28d78f663bbeaa82d8815aa7bc8c6b84b464a650f6fb93fcc`且git clean，44个既有tracked dirty逐SHA未变。

下一步仅等Maintainer审阅/合并MR，之后按团队流程导表并随客户端配置资源发布；本轮不自动合并或发布。英文既有标签溢出和此前顶部说明未接线均不在本轮修复范围。

## 空间收口

本轮master稀疏WT与必要导表占用了D空间：导表开始记录D余4.971GiB，结束回执D余约4.514GiB，已低于5GiB预警线。已停止额外构建、下载或导出；保留候选、工作树与证据，不自行删除。
