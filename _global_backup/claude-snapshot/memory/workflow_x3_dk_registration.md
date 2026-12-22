---
name: workflow_x3_dk_registration
description: X3 客户端 DK 注册全流程 —— 两处都写、稀疏 worktree、复用件必先查注册；含工具 x3_dk_register.py
metadata: 
  node_type: memory
  type: project
  originSessionId: b1de4433-33b3-4b78-8a9b-4b759a8ebfaf
  modified: 2026-09-23
---

X3 出的图要能在游戏里显示，必须**在客户端两个 asset 文件里都登记**，且两处 key 写法不一样。
只写一处不报错，只是显示空白 —— 或者被 Unity 下次「生成dk」全量重导出**静默清掉**。
> ⚠️ 2026-09-23 已修正：DK 不存在时 `ToDisplayKeyAssetPath` 返空串，多次实证统一为**控件沿用上一张 sprite**（显示成别的图）；若代码先判 `IsNullOrEmpty` 再赋图，则停在 prefab 占位色块；「只空白不报错」不准确，按控件实测别直接下结论；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + 本文 09-09/09-22 多段实证；详见 skill `x3-dk-register` references/conflicts.md #8

**Why**：世界杯 278 个 DK 就是因为只写了 Path 没写 Display，被重导出清光；
周年庆块B 又踩了另一半 —— 配了个**根本不存在**的 DK（`deepsea_weekcard_bg`），
导表 exit 0、pre-push 全绿、收口扫描全绿，**唯一后果是运行时那块界面一片空白**。
这条链路上没有任何一环会报错，只能靠专门的核查项拦。

**How to apply**：

1. **两处 key 写法（唯一容易踩的坑）**
   - `client/Assets/Editor/Config/DisplayKey/Display_<ns>.asset` —— key **不带** `DK_` 前缀，要配 png 的 meta **guid**
   - `client/Assets/Res/Config/DisplayKey/Path_<ns>.asset` —— key **带** `DK_` 前缀，要配 objPath
   - 用同一个字符串 grep 两边 → Display 恒 0 假阴性
   - `Path_*.asset` 内部还是**两段**：`paths.keys` 纯 key 列表 →「`    values:`」分隔行 → `- key/objPath` 映射表。
     新 key 插在 `values:` **之前**，两段都要加，漏一段不显示
   - 两边条目本来就不严格按字母序（存量 276 处逆序），**追加末尾即可**

2. **namespace 别填错**：道具图标 `Item` / 活动图与背景 `Activity`，两套独立，填错整个不显示

3. **工具**：`KB\方法论\tools\x3_dk_register.py`（进工程 + 两处注册 + 收工自查条目数对齐）
   ```
   python x3_dk_register.py --repo <WT> --ns Activity \
       --dir Assets/Res/UI/Spirits/ActivityImg_Download --from-dir <出图目录>
   ```
   目录模式下**文件名即 DK 名**（出图时就命名成 `DK_xxx.png`，落盘自动去前缀）。
   `--dir` 传的是 objPath 用的 `Assets/` 相对路径，脚本自己补 `client/` 前缀。
   幂等；**meta 已存在绝不覆盖**（换 GUID 会让引用它的 prefab 全断链）。
   🔴 **别用 `skills\x3-media\scripts\x3_dk_ingest.py`** —— 它只写 Path 不写 Display。

4. **核查**：`KB\方法论\tools\x3_dk_registry_check.py --ref <远端ref> DK_a DK_b ...`
   ⚠️ 必须查**远端 ref**，`C:\x3-project` 主工作区常年落后几百个提交

5. **写配置引用「复用现有资源」时，DK 名不能凭印象写** —— 先跑上面那个 check 确认两处都有。
   建议把 DK 核查做成该案子收口扫描的一项（周年庆块B 已加，见 `anniv_scan.py` [7]），
   已知挂起的列进 `DK_PENDING` 显示成 ⏸️，别让扫描常年飘红。

6. **一律开稀疏 worktree 提交**，别在 `C:\x3-project` 主工作区（常年有别人的未提交文件）：
   ```
   git -C C:/x3-project worktree add --no-checkout <WT> -b <分支> origin/dev_festival
   cd <WT> && git sparse-checkout init --cone
   git sparse-checkout set client/Assets/Res/UI/Spirits/ActivityImg_Download \
       client/Assets/Res/Config/DisplayKey client/Assets/Editor/Config/DisplayKey
   git checkout
   ```
   提交**只 add 自己的路径** —— 检出会顺带改 `.githooks/*`，别混进去。
   图走 **Git-LFS**：`git add` 后 `git show :<path>` 应是 `oid sha256:` 指针而非原始 png。

相关：[[reference_x3_client_resources]] · [[reference_x3_art_resource_spec]] ·
[[workflow_x3_multiagent_worktree]] · [[feedback_verification_end_to_end]]


## ☠ 第三个坑：Display 有、Path 有、白名单有 —— **objPath 却指错目录**（2026-08-26 纪念卡实证）

前面两条讲的是「两处都要写」。这条讲**写了也可能是错的**，而且所有既有核查全绿：
`x3_dk_registry_check.py` 原本只数两处「有没有这个 key」，**不校验 objPath 指的文件是否真实存在**。
**2026-08-26 已给它加上实体校验**（默认开启，`--fast` 可跳过）：objPath 走 `git cat-file -e`、guid 在全仓 `.meta` 索引里反查，输出多一列 `guid✓/path✓`。实测能把尼罗 88/89 那两条死链直接标成 `guid死/path死`（旧版报 OK）。

**实例**：周年/尼罗五张纪念卡的 T2 动态卡面，`Path_Video.asset` 里全写成
`Assets/Resources/MemorialCardUpgrade/<角色>/xxx_t2_faceN_dynamic.mp4`，
但那些角色目录下**只有 4 张 png，mp4 实际在 `Assets/Res/Video/Memory/`**。
后果 = 运行时 `ToDisplayKeyAssetPath()` 返回空 → `UIMemorialCardTemplate.PlayConfiguredDynamic` 直接 return
⇒ **T2 动态卡面一次都没播出来过**（84/85/87 周年 + 88/89 尼罗全中，跨了两个节日没人发现）。

**为什么没人发现**：导表 exit 0 / 注册核查全绿 / 界面上「动态」按钮还在（按钮显隐只看配置字段非空）
—— 点了没反应，只有真机点进去才知道。

**判据（加进 DK 收口）**：
1. `Path_*.asset` 的 objPath 必须能在仓里 `git cat-file -e` 到（图 png 和视频 mp4 分属不同根目录，**别假设同目录**）
2. `Display_*.asset` 的 guid 必须能反查到 `.meta`（伪造/手编 guid 长这样：`a84f0510-0000-4f84-a1b2-c3d4e5f61001`，
   一眼可疑；真 guid 是随机 32 hex）—— 全量比对法见 `KB\方法论\tools\x3_activity_audit.py` 的 dump-client
3. 图资源根目录有两套：`Assets/Res/UI/Spirits/**`（普通 sprite）与 `Assets/Resources/**`（走 Resources.Load 的），
   视频在 `Assets/Res/Video/**`。改 objPath 前先 `git ls-tree` 确认真实位置。

## ★ 借号建 DK 的后患（同日实证）
纪念卡 84 是**老卡**（无 T2 无视频），90 才是新卡。周年整合期 84 被临时改成「月下定心」，
于是按 84 号建了 `img_memorial_card_84_face2/memory1/memory2` + `video_memorial_card_84_face1`
装凌霜内容；后来 84 还原成老卡，**这批 DK 名没跟着改** ⇒ 名义属老卡、实际装新卡内容，
且新卡的一级卡面（`frost_t2_face1.png`）压根没注册，配置只能退而指老卡的 `img_card_image_84`
⇒ 玩家在周年看到马戏的卡面。
⇒ **ID 被换过身份后，连它名下的 DK 命名一起还原**，别只还原配置表那一行（同 [[project_x3_anniversary_blockA]] D16 教训的下半段）。
改名成本很低：guid/objPath 不变，只改 Display+Path 两段+白名单的 key 串，并同步配置表引用（本次 MemorialCard 1 行 + Dialogue 14 行）。


## ✅ 好消息：纪念卡这条链**导表有强校验**（2026-08-26 实测被它拦下）
`Tools/table_exporter/def/memorialcard_content_validation.py` 会读**客户端仓**的
`Display_Memory.asset` / `Display_Video.asset`，校验 `MemorialCard.DK_ImageBig2` 等字段引用的 DK 是否已注册，
不存在就 `raise Exception` 让导表挂掉 —— 所以「配了不存在的 DK 却全绿」那条**在纪念卡上不成立**。

⚠️ 但它定位 client 仓的顺序是：`X3_CLIENT_ROOT` 环境变量 → `<盘符>\x3-project\client` → 嵌套布局。
**默认命中的是主工作区 `C:\x3-project`，那里常年落后几百个提交** ⇒
在 worktree 里改了 DK 又在别处跑导表，会拿旧注册报假失败（我这次就是：DK 已推 dev_festival、
`x3_dk_registry_check.py --ref origin/dev_festival` 全绿，本地导表却报「不存在于 Display_Memory.asset」）。
**修法 = 跑导表时显式指过去**：
```
cd <gdconfig-wt>\Tools\table_exporter
X3_CLIENT_ROOT='C:\x3-wt-xxx\client' python ExportTable.py
```
（稀疏 worktree 只 checkout 了 `DisplayKey` 目录也够用 —— 它只读那两个 asset 文件。）


## ★ 两类死链的后果不一样，别只修看得见那类（2026-08-26 全量扫实证）
| 死链 | 运行时 | 后果 |
|---|---|---|
| `Path.objPath` 指的文件不存在 | `ToDisplayKeyAssetPath()` 返回空 | **直接坏**：资源加载不到（纪念卡动态面点了没反应） |
| `Display.guid` 反查不到 `.meta` | 运行时不读 guid，**当下不坏** | **隐患**：Unity 下次「生成dk」全量重导时按 guid 找不到资源，会把该 DK 清掉或写错 Path |

⇒ 只看「界面有没有坏」会漏掉 guid 那类。**我第一轮就只修了 objPath 没修 guid**，
以为修完了；第二轮给工具加实体校验、全量扫 Video+Memory 462 个 DK，才发现 85/87 的 guid 同样是死的
（8 条死链：85/87/88/89 各两面）。
⇒ **修同族缺陷别只修手头那几个，用工具把整个命名空间扫干净**：
```
python x3_dk_registry_check.py --ref origin/dev_festival --ns Video Memory --only-bad
```
建议把这行加进节日收口扫描 —— 这类死链**导表和肉眼都拦不住**（导表只校验 key 存在；界面上按钮照样显示，
因为显隐只看配置字段非空）。

## 判「guid 是不是手编占位」的土办法
真 guid 是随机 32 hex；手编的一眼可疑，如 `a84f0510-0000-4f84-a1b2-c3d4e5f61001`（带 0000 段、尾部像序号）。
但**别只靠眼力** —— 有些假 guid 长得很正常（`37e736885ac9477a8aa57bca36ee8c27` 也是死的），
必须拿全仓 `.meta` 索引反查。工具已内置。

## 跨仓：配置仓合并不会带走 DK

gdconfig 合并（dev_festival→dev 等）只搬配置，**客户端 x3-project 的 Display/Path 注册与图片实体留在原分支**。
合完配置必须按目标分支验一遍 DK：`x3_dk_registry_check.py --ref origin/<目标分支> --file <从 diff + 行捞出的 DK 清单>`；
`--ref` 不显式写 = 默认 origin/dev_festival = 假绿灯。详见 [[workflow_x3_config_merge_truth]] §⑲-E。


## ⚠️「不存在的DK」行为两种说法并存（2026-08-27，未实测裁决）
本条旧结论=「不报错只空白」；块A会话 08-27（拜访bg案）称=**「沿用上一张贴图」（串成别的活动图），且注册一个指向不存在文件的 DK 会把缺口变成静默错误**。两说可能各对应不同控件的 fallback。遇到时先实测该控件行为再决定"占位注册 vs 留空"，别照任一说法直接干。
> ⚠️ 2026-09-23 已修正：DK 不存在时 `ToDisplayKeyAssetPath` 返空串，多次实证统一为**控件沿用上一张 sprite**（显示成别的图）；若代码先判 `IsNullOrEmpty` 再赋图，则停在 prefab 占位色块；「只空白不报错」不准确，按控件实测别直接下结论；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + 本文 09-09/09-22 多段实证；详见 skill `x3-dk-register` references/conflicts.md #8

## 🔴 「两处都写」只是**文件层**，后面还有两道闸——注册全绿≠运行时加载得到（2026-09-01 补）
`x3_dk_register.py` 跑完、`x3_dk_registry_check` 三层全绿（Display 1 / Path 1 / guid✓ path✓），
**DK 仍然显示不出来**。差的是这两步，配置侧和脚本都碰不到：

1. **Unity DisplayKey 面板：先 `LoadFromDisk` → 再 `Save And Generate Code`**（顺序反了会用旧内存覆盖磁盘、把新 DK 清掉）。
   原因＝`DisplayKeyExtension.cs:239` 的 `ToDisplayKeyAssetPath` 开头有**编辑器专用白名单闸门**，没「导出到代码」的 DK 一律返回空串。
   ☠ **症状不是白图，是显示成"别的活动的图"**（查不到 → 组件沿用上一次的 sprite）
   ⇒ 极易误判成「DK 映射错位」，往排序/下标平行性上死磕。
   **定性手法（别猜，问运行中的客户端）**：
   `client.py invoke --type "TFW.DisplayKeyExtension" --member "ToDisplayKeyAssetPath" --kind call --args "DK_xxx" --arg-types "System.String"`
   → 新 DK 返 `""` 而老 DK 正常 ＝ 闸门问题；再测别人同批新增的 DK（插入位置不同却一起返 ""）⇒ 排除排序/下标嫌疑。
   好消息：`Save And Generate Code` 以 Display 为真源重生 Path，手写的排序问题会被 Unity 自己整平。
2. **`tableResInfo.txt` 是另一份 DK 白名单**，名单里没有你的 DK 就一定显示不出来。
   jolt 导表会自动做；**本地 `--only_gen` 不做**，要手动：
   `CLIENT_PATH=C:/x3-project/client python <gdconfig>/Tools/table_exporter/copy_numeric_files.py`
   查法：`grep <你的DK名> client/Assets/Editor/Config/tableResInfo.txt`
   ⚠️ Edit 模式下闸门不激活，在 Edit 里测「能解析」是**假绿灯**，必须 Play 模式验；跑真实 AB 模式还需重打 AssetBundle。

⇒ **交付话术要诚实**：脚本跑完只能说「文件层完成」，别说「DK 已生效」。

## ☠☠ 第四个坑（也是本地验证的头号假信号）：`tableResInfo.txt` DK 白名单本地导表**不搬**（2026-09-02 周年皮肤实证）
`ToDisplayKeyAssetPath("DK_xxx")` 返回了真实路径 **≠ 资源能加载**。还有一道白名单：
`client/Assets/Editor/Config/tableResInfo.txt`。**本地 `ExportTable.py` 只生成到 `Tools/table_exporter/tableResInfo.txt`，不搬进客户端**（jolt 导表自动搬），所以本地验证时新 DK 一律加载不出来。

**症状极具误导性**：礼包弹窗里**新道具图标全空、新皮肤立绘/视频不播，而老道具（如金币袋 1002）正常** ⇒ 极容易误判成「Reward 配置没生效 / 视频没做好 / prefab 缺 VideoRoot」，往错方向查半天。
**判据（一条命令定性）**：
```bash
grep -c "DK_你的新DK" client/Assets/Editor/Config/tableResInfo.txt   # 0 = 中了
grep -c "DK_同型老DK" client/Assets/Editor/Config/tableResInfo.txt   # 1 = 白名单本身是好的
```
**修法**：
```bash
cd <gdconfig>/Tools/table_exporter && CLIENT_PATH=C:/x3-project/client python copy_numeric_files.py
```
（它同时搬 NumericType.cs / FunctionType.cs / CfgProtoTextEx.cs / TableConst.* 等生成物）→ 然后**必须完全关 Editor 重开**（新 bytes / 白名单要 Unity 重导）。
✅ 本案实证：补白名单 + 重开 Editor 后，皮肤头像、钻石/VIP/钥匙/罗盘 5 个奖励图标、SBS 立绘视频**全部一次到位**。

## ★2026-09-07 周年表情三连补充（Emoticons namespace，三条）

### ① 「追加末尾即可」不是通用结论 —— **先量该文件的单调性再决定插法**
本文前面写「两边条目本来就不严格按字母序（存量 276 处逆序），追加末尾即可」——
那是 `Path_Item` / `Path_Activity` 的状态。**`Path_Emoticons` 不一样：158 条 key 忽略大小写后 0 处乱序，严格单调**
（世界杯那批 56 枚落地时为此专门整体 `str.lower` 重排过）。往这种文件末尾追加就是引入第一处乱序。

**做法**：动任何 `Path_*.asset` 前先量一遍：
```python
keys=[l.strip()[2:] for l in L[L.index('    keys:')+1:L.index('    values:')]]
low=[k.lower() for k in keys]
print(sum(1 for i in range(len(keys)-1) if low[i]>low[i+1]))   # 0 = 严格单调 ⇒ 必须按排序位插
```
0 ⇒ 用 `--anchor` 按排序位插；非 0 ⇒ 跟最近那批新增 DK 放同一区段（那批是能用的）。
> ⚠️ 2026-09-23 已修正：仓内权威判定 Path 反序列化**只按下标 zip**，末尾对齐追加不会让编辑器丢条目（下次 Save 自动重排）；真不变式只有 `keys[i]==values[i].key`（`check_dk_integrity.py` 维度 B 验）。落手仍用工具 `--anchor` 插同族区段（diff 好审、工具强制要求），但「末尾追加会丢」不再是理由；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md`；详见 skill `x3-dk-register` references/conflicts.md #2
**Display 恒为无序 list，末尾追加。** 本次实测：Path 插到下标 3-5 与 20-22，164 条逐下标平行、未引入新乱序。

### ② Emoticons 一个 DK 家族＝**两个 DK、两种资源、两个 objdir**
| DK | objdir | 资源 |
|---|---|---|
| `DK_<名>` | `Assets/Res/UI/Gif` | `<名>.bytes`（GIF 容器，Emoticons.Res 字段读它；静态件也走这里，见外显生产链路 §1.2）|
| `DK_icon_global_<名>` | `Assets/Res/UI/Spirits/Emoticons/Icon` | `icon_global_<名>.png` 256 透明（面板缩略图）|
⇒ `x3_dk_register.py` 要**分两次跑**，`--objdir` 不同。

**工具已为此改通用两处（原来只能吃 png）**：
- `ensure_meta` 抄**同扩展名**的 meta 模板（`.png`=TextureImporter 带 spriteID/压缩覆盖、
  `.bytes`=TextAsset、`.gif`=DefaultImporter）——**抄错类型资源导不进来**
- 落仓文件名 = DK 去前缀 + **源文件扩展名**（原先硬编码 `.png`）

### ③ 不用跟着放 `.gif` 源文件
`Res/UI/Gif/` 下 **82 个 `.bytes` 只有 23 个配了 `.gif`**（早期件遗留），运行时只读 `.bytes`。
世界杯那 56 枚就只落 `.bytes`。**跟最近先例走，别为"配套"多提交一份**。

## 🔴🔴 上一段的结论**被实机推翻了一半**，先读这条（2026-09-07 当天实证）

下面那段说「编辑器校验闸 `sValidDisplayKeys` 默认 null＝no-op，所以 DK 面板 Save 这批用不着」——
**「默认 null」是对的，但 Editor Play 会话里它并不是默认状态**：实机日志明确报
```
[ThreadID:1] displayKey 'DK_icon_global_AnnivCake01' 未被配置表使用或导出到代码!
  at DisplayKeyExtension.cs:242 → UIHelper.SetImageWithDisplayKey → UIEmoticonsItem.BindData:36
```
⇒ 有人（工程启动流程）调过 `OpenDisplayKeyValidation()`，**闸门在跑游戏时是开着的**。
**教训：只读了默认值就下「no-op」的结论，没验运行时。** 判 DK 闸门开没开，只能看运行时日志。

### ☠ 但真正缺的那一环不是 DK 面板 Save，是 **`tableResInfo.txt`（DK 白名单）**
`sValidDisplayKeys` 的来源＝**配置表引用到的 DK**，落地文件是 `client/Assets/Editor/Config/tableResInfo.txt`。
jolt 导表会生成新版并回推到**你自己的分支**，但**别的工作区（如主仓 `C:\x3-project\client`）那份还是旧的**
—— 名单里没你的 DK ⇒ `ToDisplayKeyAssetPath` 返空 ⇒ **整个 item 渲染抛错、面板什么都不显示**。
本次实测：主仓 9097 行/111 个 Anniv vs 我分支 9102 行/117 个，差的 6 行正是我的 6 个 DK。
⇒ `x3_dk_register.py` 收尾告警把这条列为「🔴🔴🔴 第一优先」是**对的**，我当时只当成 DK Save 的附注、漏了它。

**判据/修法**：
```bash
grep -c -i 'anniv' <工作区>/client/Assets/Editor/Config/tableResInfo.txt   # 跟你分支那份比
```
该文件**不严格排序**（实测 85 处乱序）⇒ 是个集合、顺序无关，缺行直接**追加**即可（保留原 CRLF）。
它常被别人也改着 ⇒ **别整份覆盖，只补自己缺的行**。补完 Editor 要重进（启动时读）。

---

## ★纠正：「Unity DK 面板 Save And Generate Code 必做」被说过头了 —— 分情况（2026-09-07 代码级查证）

`x3_dk_register.py` 的收尾告警写着「本工具只完成了文件层，DK 现在还显示不出来，
必须 Unity 面板 LoadFromDisk → Save And Generate Code」。**这句对「只写了 Display」的场景成立，
对「Display + Path 两处都手写且一致」的场景不成立。** 三处代码实证：

1. **编辑器校验闸默认是关的**。`Assets/Scripts/DisplayKey/DisplayKeyExtension.cs:240` 是
   `if (sValidDisplayKeys != null && !sValidDisplayKeys.Contains(displayKey))`，
   而 `sValidDisplayKeys` **默认 null**，只有显式调 `OpenDisplayKeyValidation()`（同文件 :430）才非空。
   ⇒ 平时是 **no-op**，不是常开闸门。告警里「没导出到代码的 DK 一律返回空串」只在**开了校验模式**时才对。
> ⚠️ 2026-09-23 已作废：`sValidDisplayKeys` 在 **Editor 进 Play 时由 `DisplayKeyChecker` 构建有效集、闸门是开的**（Edit 模式不开；真机无此校验但打包按有效集收资源），不是「默认 null = no-op」；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + workflow_x3_dk_registration 09-07「被实机推翻了一半」段；详见 skill `x3-dk-register` references/conflicts.md #4
2. **`GenerateCode()` 只处理 `exportCode: 1` 的条目**。`Display_Emoticons` 里 **164 条全是 `exportCode: 0`**
   （Emoticons 家族的惯例），⇒ 对这个 namespace 它一个常量都不生成，跑不跑没区别。
   **动别的 namespace 前先数一下 exportCode 分布**，有 1 的才需要 GenerateCode。
3. **运行时读的就是手写的那个 Path 文件**。链路＝`DisplayKeySetting.GetRuntimePathAssetListPath(group)`
   → `PathAssetList.asset`（列出各 `Path_*.asset`，`Path_Emoticons` 早在里面）
   → 逐个 `LoadScriptableObject<H1DisplayPathAsset>` → `DisplayKeyAsset.TryGetValue(dk).objPath`
   （`DisplayKeyExtension.cs:185-205, 254`）。`Save()` 的作用是**以 Display 为真源重建 Path**——
   两处都写对了，重建出来就是同样内容。
   > 副作用：`PathAssetList.asset` 的 `displayKeyTotal` 会偏小（没跑 Save 就不更新），
   > 但它只用于 `new Dictionary(capacity)` 的初始容量（:195），不影响功能。

**⇒ 判据**：
| 你改了什么 | 还要不要跑 DK Save |
|---|---|
| 只写 Display（或用只写 Display 的工具） | **要**，否则 Path 里没有它 |
| Display + Path 两处都写且逐下标平行已验 | **不要**（本工具就是两处都写的）|
| 该 namespace 有 `exportCode: 1` 的条目 | 要跑 GenerateCode |
| 新增了资源文件（png/.bytes/mp4） | **一定要重建 AssetBundle** ← 这条才是真必须的 |

## ★命令行跑 DK Save 的官方路径（不用手点面板）

- Unity 侧 batchmode 入口：`TFW.DisplayKeySaveRunner.SaveAndGenerateCodeHeadless()`
  （`client/Assets/GameMainLogicEditor/Tools/DisplayKey/DisplayKeySaveRunner.cs`）。
  它**失败时抛异常**而不是只打日志——batchmode 下 `-executeMethod` 不抛异常 Unity 就以 0 退出，
  调用方会把静默失败当成功。
- 封装：`make dk` → `server/Tools/dk_save_cli.sh`（Git Bash 专用）。**两道闸**：
  1. **孤儿预检（不可绕过）**`.claude/skills/displaykey/scripts/scan_path_orphans.py` ——
     `Save()` 会 `paths.Clear()` 后按 Display 重建，**只在 Path 里、没在 Display 登记的条目会被静默清除**
     （工程历史有 DK 大面积损坏事故）。确认要删才 `ALLOW_ORPHANS=1`（**故意与 FORCE 分开**，
     绕 lockfile 是日常需求、绕孤儿闸是销毁数据，不让前者顺手关掉后者）。
  2. **Editor 占用闸**：`$CLIENT_PROJ/Temp/UnityLockfile` 存在就中止 ——
     batchmode 不能与已打开的 Editor 争同一工程。要么关 Editor，要么在 Editor 里手点。
- ⚠️ **稀疏 worktree 里跑不了**：它只 checkout 了几个目录，不是完整 Unity 工程。
  要 headless 跑就得在完整工程（`C:\x3-project\client`）里，而那儿常年有别人的在途改动
  —— **两难点在这里，别默认能自动化**。

## ☠☠☠ 第五个坑（新形态，2026-09-08 周年福箱·柳柳实证）：**只被 C# 硬编码引用的 DK，永远进不了白名单**
> ⚠️ 2026-09-23 已修正：「永远进不了白名单」不成立——有效集第②源 = `DisplayKeyConfig.cs` const，代码硬引用走四处（Display `exportCode:1` + const）是合法路线；只是策划侧改不了 C#，所以「补一个配置表引用」仍是策划能自己做的首选；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md`；详见 skill `x3-dk-register` references/conflicts.md #3

前面第四个坑讲的是「本地导表不搬 `tableResInfo.txt`」——那是**同步问题**，jolt 导表能自愈。
这条是**结构问题，jolt 也自愈不了**：

`tableResInfo.txt` 的生成规则 = **扫配置表里出现过的 DK 字符串**。
所以一个 DK 如果**只写在客户端 C# 里**（`const string XxxIconDK = "DK_xxx"`），
不被任何配置表字段引用 ⇒ **导表永远不会把它写进白名单** ⇒ 运行时
`ToDisplayKeyAssetPath()` 的闸门恒返回 `""`。
**图在、meta 在、Display 在、Path 在、objPath 实体在 —— 全绿，就是显示不出来。**

**症状最坑的地方**：不是白图，是**串成同一个控件上一次显示过的那张图**（`TFWImage` 保持旧 sprite）。
本例＝周年福箱切到柳柳池，「至尊」预览徽章渲染成**凌霜的黑金半身图**，
看起来像「配置里填了凌霜的 ID」，实际配置表（`ActvCrafting.SupremeSkinID=101402`）完全正确
—— 甚至同一段代码里按 `101402` 判定的「关掉凌霜专属金环」还生效了，
**一半对一半错**，最容易往「配置错/ID 错」上死磕。

**定性（两条命令，别猜）**：
```bash
# ① 白名单里有没有它 —— 拿同族一个「能显示的」老 DK 做对照
grep -c -x "DK_你的新DK"   client/Assets/Editor/Config/tableResInfo.txt   # 0 = 中了
grep -c -x "DK_同族老DK"   client/Assets/Editor/Config/tableResInfo.txt   # 1 = 白名单本身没坏
# ② 问运行中的客户端（调试桥），一次分清「闸门」和「注册」
python .claude/skills/DebugUtils/scripts/client.py --port <Editor> invoke \
  --type TFW.DisplayKeyExtension --member ToDisplayKeyAssetPath --kind call \
  --args "DK_xxx" --arg-types "System.String"
# 老 DK 返真实 objPath、新 DK 返 "" ⇒ 就是白名单闸门，跟排序/下标/图/meta 都无关
```

**修法（治本，别去手改白名单）**：**给这个 DK 找一个配置表引用**。
本例＝把它配成对应道具的 `Item.DK_Icon`（柳柳套装组件 `5301411`），
导表后自动进白名单。**凌霜那张之所以一直正常，纯属它早就被配成了道具 `5304311` 的图标**
——不是代码那条路能用，是它蹭到了配置表引用。
⇒ **看到「同族两个 DK 一个好一个坏」，先查坏的那个是不是压根没有配置表引用。**

手改 `client/Assets/Editor/Config/tableResInfo.txt` 追加一行只能**本地验证**用
（该文件是无序集合、追加即可、别整份覆盖），下次导表按配置表重生成就没了。
> ⚠️ 2026-09-23 已修正：`tableResInfo.txt` 是**导表产物，别手改**（`Utils.py outputDependRes()` 整文件重写），手插只限本地临时验证；真要临时插就按 **ordinal** 插（2026-09-23 实测主工作区 9702 行 ordinal 有序、0 逆序，「无序集合、追加即可」不成立）；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + 当日实测；详见 skill `x3-dk-register` references/conflicts.md #6

**推广判据（写新界面时就该问）**：
> 我在 C# 里硬编码的这个 DK，有没有任何一张配置表引用它？
> 没有 ⇒ 要么把它挪进配置表（推荐，顺带可运营），要么这个 DK 从一开始就用不了。

⇒ 顺带一条：本例的 `img_hero_supremeset_icon_skin_liuliu` 当初**只写了 Path 没写 Display**
（Path 孤儿，下次 DK 面板 Save 会被 `paths.Clear()` 静默清掉）。
**两个缺陷叠在同一个 DK 上**：白名单缺失让它现在就不显示，Display 缺失让它以后会被清掉。
修的时候两个一起补（x3-project MR !2064/!2065）。

## 🔧 2026-09-08 更正：`x3_dk_register.py` 的真实参数（正文那段 `--from-dir/--dir` 是错的）

实测参数（月影华裳互动首帧注册时踩到）：
```bash
python x3_dk_register.py --repo <worktree根> --ns UI --objdir "Assets/Res/UI/Spirits/Skin" \
  --add   "DK_xxx=<源png绝对路径>" \
  --anchor "DK_xxx=<已存在的邻近DK名>"        # ★新增必须给 anchor，否则直接 assert 失败
```
- **没有 `--from-dir` / `--dir` 这两个参数**，正文写的目录批量模式不存在；一张图一组 `--add`+`--anchor`。
- **`--anchor` 是硬要求**：脚本报 `新增 DK_xxx 必须给 --anchor（Path 是有序字典，不能末尾追加）`
  ⇒ 与正文「追加末尾即可」矛盾，**以脚本为准**。锚点用同族现役件（如新皮的互动首帧锚 `DK_img_heroclub_frost_104303_interact_drink_locked_firstframe`）。
- 脚本会自己把 png 拷进 `--objdir`、生成 .meta、两处 asset 都写；PNG 走 LFS 自动生效。
- 其它可用参数：`--repoint DK=png`（改指向）、`--verify-only`（只体检）。

### ☠ 脚本跑完只是「文件层」，DK 还显示不出来 —— 差两步硬闸门（脚本自己会打印，别忽略）
> ⚠️ 2026-09-23 已修正：`Save And Generate Code` **不是必做硬闸门**——默认手工编辑 Display+Path 两处写齐即可，不轻易点；Save 以 Display 为唯一真源重建 Path、会清孤儿，点前必跑 `--pre-save`（孤儿 + `check_display_guid.py`）；Editor 开着时 pull/手工写盘过的 DK 不许 Save；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + workflow_x3_dk_registration 09-07/09-18 段；详见 skill `x3-dk-register` references/conflicts.md #1
1. **Unity DisplayKey 面板：先 `LoadFromDisk` → 再 `Save And Generate Code`**（顺序反了会用旧内存覆盖磁盘、把新 DK 清掉）
   原因＝`ToDisplayKeyAssetPath` 开头有编辑器白名单闸门（`DisplayKeyExtension.cs:239`），没导出到代码的 DK 一律返回空串。
2. **`copy_numeric_files.py` 把导表产的 `tableResInfo.txt`（DK 白名单）搬进客户端**
   `CLIENT_PATH=<client> python <gdconfig>/Tools/table_exporter/copy_numeric_files.py`（jolt 导表自动做，本地 `--only_gen` 不做）
- ☠ **症状不是白图，是显示成别的活动的图**（DK 查不到 → 组件沿用上一次的 sprite），极易误判成「DK 映射错位」而去死磕排序/下标。
- 定性手法：`client.py invoke --type "TFW.DisplayKeyExtension" --member "ToDisplayKeyAssetPath" --kind call --args "DK_xxx" --arg-types "System.String"` —— 新 DK 返 `""` 而老 DK 正常 ＝ 闸门问题。
- ⚠️ **worktree 里注册的 DK 做不了这两步**（Editor 挂在主仓、基线不同），只能等合过去或人工在 Editor 跑。

## 🔍 「DK 解析返空串」三层排障（2026-09-09 月影华裳实测，按序排除，别跳）

定性入口（先做这一步，它把问题域缩到 1/3）：
```bash
cd /c/x3-project/client
python "../.claude/skills/DebugUtils/scripts/client.py" invoke --type "TFW.DisplayKeyExtension" \
  --member "ToDisplayKeyAssetPath" --kind call --args "DK_xxx" --arg-types "System.String"
```
**新 DK 返 `""`、同族老 DK 返正常路径** ⇒ 是下面三层之一，与排序/下标无关（这条对照能一次排除"DK 映射错位"的怀疑）。

| 层 | 现象 / 判据 | 修法 |
|---|---|---|
| **①目标客户端根本没有** | `grep -c <dk> <client>/Assets/Res/Config/DisplayKey/Path_UI.asset` ＝ **0** | 在 worktree 注册的 DK **不会自动到主仓**。要把 ⑴三张图 ⑵**图的 `.meta`**（必须一起拷，否则 GUID 变、引用断链）⑶`Path_<ns>.asset` ⑷`Display_<ns>.asset` 都拷过去 |
| **②白名单没搬** | `grep -c <dk> <client>/Assets/Editor/Config/tableResInfo.txt` ＝ 0，而 `Tools/table_exporter/tableResInfo.txt` **有** | ☠导表只在**自己目录**生成白名单，**必须** `CLIENT_PATH=<client> python copy_numeric_files.py` 搬进客户端。闸门报的原话是「displayKey 'X' **未被配置表使用或导出到代码!**」（`DisplayKeyExtension.cs` 的 `sValidDisplayKeys` 判定） |
| **③运行中字典是旧缓存** | 前两层都齐了还是空串 | `invoke --type "TFW.DisplayKeyExtension" --member "Clear" --kind call` 触发 `sDisplayKeyAsset` 重载。⚠️**重载后第一次查可能仍返空，多查一次就出来了**（实测 whisper/intimate 立刻好、drink 第二次才好）；`Clear` 偶尔报 fail 也不影响它已生效 |

**编辑器专用旁路（只用于验证，不是修法）**：
`invoke --member "MarkDisplayKeyAsValid" --args "DK_xxx"` 把单个 DK 临时加进 `sValidDisplayKeys`，可跳过②那层白名单直接验 ①③。
（`sValidDisplayKeys == null` 时闸门整个不生效 ⇒ `CloseDisplayKeyValidation()` 能全关，但会失去校验，别在正常流程用。）

**注册结构自查**：`Path_<ns>.asset` 里每个 DK 应出现 **3 处** —— `paths.keys` 段一条纯 key、`values:` 段一条 `- key:`、紧随一条 `objPath:`。少了 keys 段那条就是"漏一段不显示"。

**顺带**：Play 模式下 `Logic.G.PlayerID / ServerID == 0` ＝ 没登录（本地服没起），但 **DK 解析不需要登录**就能验 —— 别为了验 DK 去起服。


## ☠ 第四·第五个坑：`x3_dk_register.py` 自己制造的两处死链（2026-09-09 月影华裳实证）

> ⚠️ 本节坑四/坑五已作废（2026-09-23 清理）：旧说法「`x3_dk_register.py` 不生成 png 的 `.meta`」「不传 `--objdir` 会往 `ItemIcons/` 再甩一份同 guid 副本」（09-09 月影华裳）→ 现行：现版 `ensure_meta` 抄同目录同扩展名模板造 `.meta`（已存在不覆盖），只往 `--objdir` 落一份（默认 ItemIcons，必须显式传）；跑完仍 `git status` 看目录；手抄 meta 时仍要换 guid + 清空继承的 `spriteID`；详见 skill x3-dk-register references/conflicts.md #9

**附带用法坑**：新 key **必须传 `--anchor DK_新key=DK_锚key`**（Path 是有序字典，不能裸追加），
否则直接 `AssertionError`。锚点挑同类现役件即可（活动图标锚 `DK_img_Activity_circus_hud_icon`，
活动背景锚 `DK_img_Activity_anniv_checkin_bg`）。

**收工三连自查**（缺一条就可能是随机复现的断链）：
1. `Display_*.asset` 有 key + guid  2. `Path_*.asset` keys 段与 values 段都有  3. png 旁 `.meta` 存在且 guid 一致
4. `git status` 无 `ItemIcons/` 残留

## 🔴🔴 client 侧资产同步 qa 是**独立一步**，别以为「同一个仓」就跟着配置走（2026-09-09 漏了，被用户 catch）

`Display_*.asset` / `Path_*.asset` **和图片资源本身**都是**按分支各自一份**——
在 `dev_festival` 注册了，**`qa` 上根本没有**。本次实测（提 df 的 MR 之后查 qa）：
```
qa: img_Activity_anniv_fund_bg_marble.png     ❌ 不存在
qa: DK_..._marble    Display=❌无  Path=❌无
```
⇒ 若**只合 qa 的配置 MR**（ActvImg 指新 DK），qa 上那个 DK 压根不存在 ⇒
**banner 直接显示不出来，比改之前的「画错道具」更糟**。

**所以一次「加图 + 改配置」的需求，两个分支要各提两个 MR，共四个**：
| 顺序 | 仓 | 内容 |
|---|---|---|
| 1 | x3-project → dev_festival | 图 + DK 注册 |
| 2 | gdconfig → dev_festival | 引用该 DK 的配置 |
| 3 | x3-project → **qa** | 图 + DK 注册（**最容易漏这个**） |
| 4 | gdconfig → **qa** | 配置 |
**每边都必须「先资产后配置」**，反了会有一段时间配置指向不存在的 DK。

- ✅ **client 仓的 df↔qa 分叉比 gdconfig 小，资产提交能直接服务端 cherry-pick 过去**
  （本次一次成功；对比 gdconfig 的配置 cherry-pick 必 `error_code: conflict` 得在目标基线重做）。
- **cherry-pick 后必复验四要素 + keys/values 平行**（qa 的 Path 内容与 df 不同，条数也不同：
  本次 df=1661 / qa=1675，各自平行即可）。
- 自查一句话：**提完 df 的 MR 就问自己「qa 上这个 DK 存在吗」**，
  `git cat-file -e origin/qa:<png路径>` + `git show origin/qa:<Path_*.asset> | grep <DK>` 两条命令 10 秒出结果。

## ☠ `Display_*.asset` / `Path_*.asset` 是全项目共用单文件 —— `git add <整文件>` 会捎带别人在途的 DK（2026-09-09 差点替人推上主线）

这两个文件**所有人所有模块共用**，多会话并行时**几乎必然混改**。本次实况：
我改完自己的两条准备提交，`git diff --cached` 一看——里面**还有另一个会话注册的月影华裳两条**
（`img_Activity_moonveil_icon` / `moonveil_bg`，图是当天 12:47 落的、从未提交）。
按整文件 add 就会**替别人把没验完的 DK 推上主线**。

**判据**：`git add` 之后**必看** `git diff --cached <Display/Path>`，
数一下 `+ - key:` 的条数是不是**正好等于你自己新增的 DK 数**（本次我的是 2 条 → Display +10 行 / Path +6 行）。
多出来的就是别人的。

**隔离做法（本次实操，可照抄）**：
1. 备份工作区版本（含双方改动）到 scratchpad
2. `git checkout HEAD -- <两个 asset>` 回到干净版
3. 脚本**只写入自己的条目**（Display 末尾追加；Path 在锚点后插 keys+values 两段）
4. `git add` + `git commit` —— 复验 `git diff --cached | grep -c <别人的关键词>` 必须为 **0**
5. **立刻**把备份还原回工作区 ⇒ 别人的改动完好如初、仍是未提交状态

⚠️ 别用 `git stash`（会把别人的一起卷走）；也别用 `git add -p`（Bash 工具跑不了交互）。

## ☠ 坑六：挪了资源路径只改 guid、没改 objPath ⇒「guid 对、路径错」，编辑器看不出但 Unity 刷错误日志（2026-09-09 月影华裳实证）

**现象**：同事反馈「资源改了路径后没有更新 displaykey，unity 里面也会输出错误日志」。
但我在 Unity 里看图显示完全正常 —— 因为**加载走 guid，guid 是对的**。

**根因**：`x3_dk_register.py` 注册时会**把图额外复制一份到 `Res/UI/Spirits/ItemIcons/`**
（identical guid 的重复副本，见坑四），并**按 ItemIcons/ 那个位置写 `Path_*.asset` 的 objPath**。
后来清理重复副本、把图归到正确目录（`Activity/`、`ActivityImg_Download/`）时，
**只更新了 Display 侧的 guid，Path 侧的 objPath 没同步** ⇒ objPath 悬空。

**为什么本地发现不了**：guid 决定运行时能否加载（对 ⇒ 图正常显示）；
objPath 是给编辑器/打包/资源校验用的（错 ⇒ 错误日志 + 打包环节命中）。**两套是分开的，改一半不报错。**

**✅ 体检脚本（动过 DK 资源路径就跑，全仓 1 万条 3 秒出结果）**：
```python
import os,glob,re
bad=[]
for f in glob.glob('client/Assets/Res/Config/DisplayKey/Path_*.asset'):
    key=None
    for line in open(f,encoding='utf-8',errors='replace'):
        s=line.strip()
        m=re.match(r'^- key:\s*(\S+)',s)
        if m: key=m.group(1); continue
        m=re.match(r'^objPath:\s*(\S.*)$',s)
        if m and key:
            if not os.path.exists(os.path.join('client',m.group(1).strip())):
                bad.append((key,m.group(1).strip()))
            key=None
print(len(bad), bad)
```
本案实测：qa 10979 条里悬空 3 条（我的 2 条 + 他人存量 `DK_img_Activity_underwear_icon33` 路径缺扩展名）。

**⚠️ 多分支要各修一遍**：qa 修了不等于 dev_festival 修了（DK 资产按分支各一份）。本案 qa 由他人先修，
dev_festival 我另推一笔（`0cb05f0129f`）。**修完两边 objPath 应逐字一致**，可用 diff 对拍验收。

---

## ☠☠ 实测：Editor 开着时 pull/手工写盘的 DK，跑一次 Save 会被**成批删掉**（2026-09-18 实测并回滚）

### 现象
`C:\x3-project` 更新到 `fefc90461b3` 后，跑
`ExecuteMenuItem "Tools/X3/DisplayKey/Save Runtime Path Assets"`
（前置闸 `scan_path_orphans.py` 报 **orphans: 0**、编译已完成、已退 Play 模式），
日志 `[DisplayKeySaveRunner] Save 完成，groups=2`（groups=2 正常＝主组+iOS组），
**结果 29 个文件被改，且净删行**：

| 文件 | +/- |
|---|---|
| `Display_Activity.asset` | +7 / **-41** |
| `Display_Item.asset` | +9 / **-75** |
| `Display_UI.asset` | +17 / **-30** |
| `Path_Item.asset` | +1535 / **-1574** |
| `Path_Activity.asset` | +225 / **-247** |

被删的是**最近手工登记的那批**，实测名单：
`img_Activity_digkey_hud_icon`（本次要生效的）、`img_Activity_sirentitle_radiant/gold/silver`（头衔三件）、
`img_Activity_anniv_fund_bg_undersea`、`img_Activity_anniv_fund_bg_marble`、`img_Activity_anniv_fund_bg_treasure`。

### 判据（怎么确认不是资源坏了）
磁盘侧**全健康**，别被误导去补图：
- 7 张 PNG 都在，`.meta` guid 与 `Display_*.asset` 登记的 guid **逐个一致**；
- Unity 侧 `AssetPathToGUID` 和 `GUIDToAssetPath` **双向都解得出**
  ⇒ `CheckAssetValid()`（只做 `guid → GUIDToAssetPath` 非空判断，`H1DisplayType.cs:66`）本该返回 true；
- 主组还有守卫 `if (Name != MAIN_GROUP)` 才走那条 `remove it` 删除循环（`DisplayKeyGroup.cs:357`），主组压根不走。

⇒ 删除**不是** `CheckAssetValid` 失败导致的，是 **Unity 内存里那份 `Display_*.asset` 还是旧的**
（这些 key 是 git pull / 脚本在 Editor 开着时写进磁盘的，Editor 没重新反序列化），
`Save()` 拿旧内存覆盖磁盘 ⇒ 表现成"成批删除新登记条目"。

### ☠ 探针陷阱：`ok:true, result:null` 不等于"Unity 说空"
`client.py invoke --member GUIDToAssetPath` 不带 `--arg-types` 时撞**重载歧义**
（`GUIDToAssetPath(string)` vs `GUIDToAssetPath(GUID)`），脚本把 `AmbiguousMatchException` 吞成 `result: null`。
我因此一度误判成"Unity 解不出路径 → 资源丢了"。
✅ 正确写法：`--args "<guid>" --arg-types System.String`。
同理 `TFW.Feval.EvaluationService.Evaluate` 当前**不回传返回值**（连 `1+1` 都返回 null），不能当探针用。

### 结论：这类 DK **根本不需要跑 Save**（补强 §239 的"分情况"）
运行时链路只有：`PathAssetList` → `Path_<ns>.asset` → 按 `DK_xxx` 取 `objPath`
（`DisplayKeyExtension.cs:185-215`，只校验 `objPath` 非空 + `AssetPathToGUID` 非空）。
**磁盘登记就是最终真源**，手工登记写齐 Display+Path+`tableResInfo.txt` 三门即已生效。
Save 唯一额外产物是 `DisplayKeyConfig.cs` 常量，而 Activity 这批 DK 全是 `exportCode: 0`
（实测 `img_Activity_anniv_fund_bg` / `_sirentitle_gold` / `_DOTD_bg_1` 在 `DisplayKeyConfig.cs` 里计数全 0）
⇒ 不参与代码生成。**这次 Save = 零收益 + 破坏性删除。**

### 操作铁律
1. **Editor 开着时 pull 过 DK 资源 → 当次会话禁跑 Save**。要跑必须先**完全关掉 Editor 重开**，
   让它重新反序列化磁盘上的 `Display_*.asset`，再 Save。
2. `orphans: 0` **不是安全许可**。孤儿扫描查的是"Path 有 / Display 没有"，
   查不出"内存旧 / 磁盘新"这一类，两者是不同故障。
3. Save 后**必须 `git diff --numstat` 逐文件看增删**，出现净删行立刻
   `git checkout -- client/Assets/Editor/Config/DisplayKey/ client/Assets/Res/Config/DisplayKey/` 回滚，
   再按 key 名 grep 复核回来了没。别只看 `git status` ——
   Unity 落盘有延迟，Save 刚返回时 `git status` 可能还是空的（本次实测踩到）。
4. `PathAssetList.displayKeyTotal` 长期偏小（实测声明 10332 / 实际 11096），
   它只用于 `Dictionary` 预分配容量，**不影响正确性**，不要为了"修它"去跑 Save。

相关：[[reference_x3_client_resources]] · [[feedback_borrowed_asset_swap_check_existing_first]]

---

## ★2026-09-20 纪念卡 92（提亚马特）纯 CLI 注册 7 个 DK：**插入位置**与**官方工具为什么要绕开**

7 个 DK：Memory×4（face1/face2/memory1/memory2）+ Video×2（双动态卡面）+ Item×1（道具图标）。
全程没开 Unity，靠脚本改 4 类文件；`verify_dk.py` 从**配置表**反向推导 DK 清单来验（不是从注册脚本推），四层全绿。

### ① 插在哪：**不是追加到末尾**，是插到「同族上一张卡」块的后面

我第一版图省事把 7 条全 append 到 `Path_*.asset` 末尾。看卡 91 的邻域时发现不对——
`Path_Item.asset` 里卡 91 附近是**按字母序**的。于是先量了全局有序性（三个文件都 `False`），
再打印邻域，看清真相：**文件整体无序，但每张卡的条目是连续成块的**（Unity 自己写出来的批次顺序）。

⇒ 判据：**插到「最近一批能正常工作的同类条目」所在的那一段里**，不是文件末尾、也不是强行排字典序。
本次 = 卡 91 最后一条的下一个 index，`keys:` 和 `values:` **两段用同一个 index**。

```python
anchors = [i for i, k in enumerate(keys) if k.startswith(anchor_prefix)]
pos = anchors[-1] + 1                 # 两个 list 共用的插入 index
k_at = kline[pos] if pos < len(kline) else vi
v_at = vline[pos] if pos < len(vline) else len(L)
out = L[:v_at] + new_v + L[v_at:]     # 先切「后面那段」(values)，前面的行号才不漂
out = out[:k_at] + new_k + out[k_at:]
```

写前写后都断言 `keys == vals`（两段**按下标配对**，不是按 `key:` 字段配对——这点本文前面已有）。

### ② 判「有没有引入新逆序」：数**前后逆序条数**，别看「有没有逆序」

- 逆序判定**必须 `.lower()`**：裸 `<` 在 `Path_Item` 上报 51 个假阳性（大小写混排）。
- 「第一个逆序之后全失效」是**错的结论**：`Path_Activity` 有 6 个逆序，第一个之后还有 1400 个正常工作的 DK。
- 正确姿势 = 插入前后各数一次：本次 Memory 2→2 / Video 8→8 / Item 13→13（index 只是按插入宽度平移）⇒ 没引入新逆序。
- 别被存量红灯脱敏：先分清**存量逆序**和**我引入的逆序**，再决定要不要管。

### ③ ☠ 官方工具 `x3_dk_register.py` 本次**故意没用**：它会重命名落地文件

读了全文才发现它把文件改名成 `dk[len("DK_"):] + ext`，即
`tiamat_t2_face1.png` → `img_memorial_card_92_face1.png`。
但卡 91 用的是 `marina_t2_face1.png` 这套**按角色命名**的约定 ⇒ 用工具就把约定破了。
本次改成**手工复用它编码的规则**（Display 无序追加 / guid 不复用 / 两文件都写）。

**纪律：用现成工具前先读它对文件系统干什么**，尤其是重命名/移动类副作用；
命名约定属于「工具不知道的本地上下文」，这种时候手工执行它的规则比调它更对。
（这条是 [[feedback_reuse_kb_tools_before_writing]] 的反面补充：优先复用 ≠ 无条件调用。）

### ④ 新资源**必须自带 `.meta`**，guid 要查重后随机生成

7 个新资源落地时**一个 `.meta` 都没有**（拿 Marina 目录 `ls` 对照才发现）。
`.meta` 从**同扩展名**的卡 91 兄弟文件复制，然后：

```python
g = uuid.uuid4().hex
while g in USED: g = uuid.uuid4().hex          # USED = 全仓 41647 个 guid 的索引
out = GUID_RE.sub("guid: " + g, tpl, count=1)
if "spriteID:" in out:                         # png 模板有 spriteID，也要换
    out = re.sub(r"spriteID: [0-9a-f]{32}", "spriteID: " + s, out, count=1)
```

☠ **绝不复用现成 guid**——会把引用原资源的每个 prefab 一起改掉。全仓建 guid 索引（`os.walk` 41k 个 meta，
**超 120s Bash 超时，要后台跑**）是唯一可靠的查重方式。

### ⑤ 验收要**独立于执行**：从配置表反推 DK 清单

`verify_dk.py` 的 DK 清单不来自注册脚本，而是从
`MemorialCard` 列 4/5/13→Memory、列 14/15→Video、`Dialogue` 列 10 `DK_Background`→Memory、`Item` 列 20→Item
反推。这样两类错都能露头：**注册了但没人引用**、**引用了但漏注册**。
四层逐个判（Display 有 key / Path 有 key / objPath 文件真在 / guid 能解到真 meta），
结果 7 个全 `Display=1 Path=1 guid=OK objPath=OK`，三个 namespace 计数相等（Item 988/988、Memory 301/301、Video 194/194）。

### ⑥ 顺带验对了仓：DK 校验器**要显式指定 client 仓**

跑 `ExportTable.py` 时显式传 `X3_CLIENT_ROOT` 指向 `C:/x3-project/client`，并到日志里确认
`[MemorialCard] DisplayKey 引用源:` 那行就是它——默认解析顺序可能静默命中某个旧 worktree 报假失败。

相关：[[reference_x3_client_resources]] · [[feedback_reuse_kb_tools_before_writing]] · [[reference_x3_repo_lfs_and_pipeline_pitfalls]]

## ★「界面图不对/显示成别的图」五层排查序（2026-09-21 紫夜迷航纪念卡实操，逐层命令给全）

症状：Unity 里弹窗打开了、文案属性都对，**就图是别的**（本案显示成另一张圣诞立绘）＝ DK 解析失败回落到"上一张图"。
别猜，按这五层依次验，**前四层都在命令行能查，只有第五层要进 Editor**：

| # | 查什么 | 怎么查 |
|---|---|---|
| 1 | **配置里配的 DK 名** | 读业务表（本案 `MemorialCard__MemorialCard.tsv` 的 `DK_ImageSmall/Big`） |
| 2 | **DK 注册（编辑器侧）** | `grep -l "<dk名去掉DK_前缀>" client/Assets/Editor/Config/DisplayKey/Display_*.asset`，拿到 `guid:` |
| 3 | **运行时 DK 表** | `client/Assets/Res/Config/DisplayKey/Path_<类别>.asset`：`keys` 里有这个键、`values` 里有对应 `objPath` |
| 4 | **资源文件 + meta guid** | `ls -la <objPath>` 看是不是**真文件**（LFS 未拉会是 130 字节指针）；`git grep -l "<guid>" -- 'client/**/*.meta'` 反查 guid 指向的文件与 objPath 是否同一个 |
| 5 | **Unity 侧（只能进 Editor）** | ①Project 面板能否看到缩略图（看不到＝AssetDatabase 没导入，右键 Reimport 文件夹）②DK 面板 **LoadFromDisk → Save（顺序不能反）** ③跑一次 UI 代码生成 ④**退出 Play 再进**（DK/配置都是 Play 启动预载，Refresh 不重载） |

☠ **五层里最容易误判的是第 4 层**：`Path_*.asset` 里同一个 DK 名会出现**两次**——一次在 `keys` 数组
（只是键名列表），一次在 `values` 里带 `objPath`。只 grep 到第一处就以为"注册了"，实际 `values` 里可能没有。
本案两处都有、且 objPath 指向的 PNG 是 1MB 真文件、guid 与 meta 对得上 ⇒ **五层里前四层全绿，锁定问题在第 5 层**。

### 补 1：一张纪念卡有**三条互不相干的图链**，查错链＝白查（2026-09-21）

| 界面位置 | 读哪个字段 | DK 注册表 | 运行时 Path 表 | 资源目录 |
|---|---|---|---|---|
| 背包/奖励预览的**小图标** | `Item.DK_Icon` | `Display_Item.asset` | `Path_Item.asset` | `Res/UI/Spirits/ItemIcons/icon_card_image_<n>.png` |
| 纪念卡弹窗的**立绘** | `MemorialCard.DK_ImageSmall/Big` | `Display_Memory.asset` | `Path_Memory.asset` | `Resources/MemorialCardUpgrade/<角色>/<角色>_t2_face1.png` |
| 弹窗的**动态面（视频）** | `MemorialCard.DK_Dynamic1/2` + `PreviewDynamic2AssetPath` | `Display_Video.asset` | `Path_Video.asset` | `Res/Video/Memory/<角色>_t2_face2_dynamic.mp4` |

☠ 「图不对」先分清是哪一条：本案第一次查的是立绘链、用户第二张图问的是**图标链**，两条完全独立。

### 补 2：五层全绿还是不显示 ⇒ **Unity AssetDatabase 没导入**（不是配置问题）
2026-09-21 实证：卡 92 的三条链**逐层与能正常显示的卡 91 格式一致**
（Item.DK_Icon → Display_Item 有 guid → Path_Item 有 objPath → guid 反查命中 meta → PNG 73KB 真文件），
但 Editor 里显示成另一张卡。**Editor.log 给出铁证**：实际播的是 `liuliu_t2_face2_dynamic.mp4`（别人卡的视频）
⇒ DK 解析不到就回落成"别的卡"。根因＝那批资源是 09-20 直接拷进 `Assets/` 的，Unity 当时没在前台、没导入。
**修法**：对三个目录右键 Reimport（ItemIcons / MemorialCardUpgrade/<角色> / Res/Video/Memory）
→ DK 面板 **LoadFromDisk → Save（顺序不能反）** → **退出 Play 再进**。
**判据**：Project 面板点那张 PNG，Inspector 的 Texture Type 必须是 **Sprite (2D and UI)**；是 Default 就是没按图标导入。
⇒ 通用：**「配置链全绿 + 显示成别的资源」= 优先怀疑 Unity 没导入，别再回头翻配置。**

### 补 3（订正补 2）：`Has=True 但 Path=空` ＝ 键在、路径没解析 —— **不是 Unity 没导入**

2026-09-21 用 EditorDebugMCP 桥（见 [[reference_x3_unity_mcp]]）问**正在跑的** Editor，结果推翻了补 2 的判断：

| DK | HasDisplayKeyAsset | ToDisplayKeyAssetPath |
|---|---|---|
| `DK_icon_card_image_91`（能显示） | True | `Assets/Res/UI/Spirits/ItemIcons/icon_card_image_91.png` |
| `DK_icon_card_image_92` | True | **空** |
| `DK_img_memorial_card_92_face1` | True | **空** |
| `DK_video_memorial_card_92_face2` | True | **空** |

而且**资源早就导入好了**：reimport 之前 `LoadAssetAtPath(...,Sprite)` 就已经返回 Sprite 实例
（icon instanceID 69000 / face1 52566），`AssetPathToGUID` 与 DK 里的 guid 一致；
我照样跑了 `ImportAsset(recursive)+Refresh`，instanceID 没变 ⇒ **确认不是导入问题**。

⇒ **`Has=True / Path=空` 这个签名指向两件事**：
1. **磁盘上的 `Path_*.asset` 有 objPath，但运行时加载的那份没有** —— 对应老坑「**DK 面板
   `LoadFromDisk` → `Save` 顺序不能反**」：反了会把 objPath 刷空、`keys` 还留着。
2. Play 会话是在 Path 资产被改之前起的（DK 表 Play 启动预载）⇒ 先**退 Play 再进**，再用桥复查一次。

☠ **排查顺序修正**：五层全绿后，**下一步是用桥问运行时的 `ToDisplayKeyAssetPath`**，
而不是先去猜"Unity 没导入"。空路径才是真信号，`Has=True` 会骗人。

### 补 4：五层全绿 + DK 也解析对了，还是显示别的图 ⇒ **第六层：客户端代码取错了数据源**

2026-09-21 紫夜迷航（卡 92）最终定位：**不是资源、不是 DK、不是配置，是 UI 把两张卡拼在一起了**。

判据（一眼分清"资源错"还是"取值错"）：**看界面上同时显示的其它字段属于谁**。
| 界面元素 | 实际属于 |
|---|---|
| 属性「斗士攻击 +5.00%」 | **卡 92**（PropertyGroup 1024 / PropType 220003 / L1=500） |
| 立绘 + 播的 `liuliu_t2_face2_dynamic.mp4` | **卡 87 周年私誓**（Group 1019 猎人攻击） |

⇒ 属性走的是正确 cardId、图走了另一条路径拿到别的卡 ⇒ **代码 BUG，不是资源链问题**。
`liuliu` 全仓只出现在**卡 87 那一行配置**里（`git grep -ln "liuliu_t2_face2_dynamic" -- 'client/**'`
只命中 `Path_Video.asset` 与 `MemorialCard.bytes`），卡 92 那行四个预览字段逐字正确。

**所以排查序的最后一步应该是**：`git grep` 那个**错误资源名**，看它配在**哪张卡/哪一行**上——
命中的行不是你在测的那张 ⇒ 立刻结案为"代码取值串了"，别再翻 DK 和资源。
伴生信号：Editor.log 里有 `UIVideoPlayer.FallbackDirectPlay`（走了兜底直播放分支）。

---

## 补 5（2026-09-22 实证）：跑一次「Save Runtime Path Assets」会**静默清掉 30 个只写了 Path 的键**

> 🔑 **先看这条再往下读**：工程自带官方 skill `C:\x3-project\.claude\skills\displaykey\`
> 已经把这套机制、事故史和**可执行门禁**全写好了 —— 点 Save 前的正解是
> `python .claude/skills/displaykey/scripts/displaykey_gate.py --pre-save`
> （孤儿扫描 + Display 侧 guid 悬空/分叉，exit 0 才准 Save）。
> ☠ **命令行 `make dk` 会强制跑这道闸，但「桥/菜单直接调 `SaveRuntimePathAssets`」不跑**
> （`DisplayKeySaveRunner` 自己的注释写明"本方法不做孤儿预检"）⇒ **从桥上点 Save 必须自己先跑 gate**。
> 下面这段是我没跑闸直接 Save 之后的实战复原记录，机制部分以官方 skill 为准。

### 触发与现象
预览界面 LevelFlow 的几个格子显示灰色占位；桥查出卡 92 四个 Memory DK 全是
`Has=True / Path=''`（补 3 的签名）⇒ 运行时 DK 表旧。正确的重建入口是
`client/Assets/GameMainLogicEditor/Tools/DisplayKey/DisplayKeySaveRunner.cs:22`
`[MenuItem("Tools/X3/DisplayKey/Save Runtime Path Assets")]`，桥上直接
`call TFW.DisplayKeySaveRunner.SaveRuntimePathAssets` 即可（它内部走面板
`GetWindow → OnEnable(group.Load) → Save`，比自己 new group 安全）。

☠ **代价**：`DisplayKeyGroup.Save()` **以编辑器登记表为唯一真源**，
凡是「只存在于运行时 `Assets/Res/Config/DisplayKey/Path_*.asset`、没登记进
`Assets/Editor/Config/DisplayKey/Display_*.asset`」的键，**Save 一律删掉**。
本次一把清掉 **30 个**，全是历史上被脚本直接塞进 Path 的裸键，横跨 4 个组：
`Path_Item` 14（含**我自己的 `DK_icon_card_image_92`**）/ `Path_Activity` 7
（含 `DK_img_Activity_digkey_hud_icon`）/ `Path_UI` 5（女仆互动首帧）/ `Path_Effect` 4。
⇒ 这就是老坑「只写 Path 会被 Unity 重导出清掉」的**确切机制与量级**。

### 开跑前必做：拿 key 集合对账（不是看行数）
行数 diff 会被 Save 的重排淹掉（同一个键 `-` 完又 `+` 回来）。判据是**键集合差**：
对每个改动过的 `Path_*.asset`，比 `git show HEAD:<path>` 与工作区的
`re.findall(r'key:\s*(DK_[A-Za-z0-9_]+)')` 集合，只看 **丢/增**。
（本次脚本 `scratchpad/keyset.py`；☠ 它靠 `git status` 取文件列表，**必须在
`C:\x3-project\client` 下跑**，在别处跑会"零丢失"假绿。）

### 补救 = 把裸键补登记进编辑器表，再 Save 一次
`scratchpad/dk_reregister.py` 的做法（30/30 全恢复）：
从 `HEAD` 版 Path 文件取回丢失键的 `objPath` → 读 `<objPath>.meta` 拿 guid →
追加进同 `type` 的 `Display_*.asset` 的 `values` 末尾（`values` 是文件最后一个字段，可直接 append）：
```yaml
  - key: icon_card_image_92      # ← 去掉 DK_ 前缀
    type: Item                   # ← 与 Path_Item.asset 里的 type: 一致
    desc: ...
    guid: <从 .meta 读>
    exportCode: 0                # 1 = 额外生成 DisplayKeyConfig.cs 常量（代码里直接引用的键才要）
```
`exportCode` 判据：该键名在 `Assets/Scripts` / `Assets/GameMainLogic` 的 .cs 里
`git grep` 得到 ⇒ 1，否则 0（本次 4 个 Fx 键命中 =1，其余 =0）。
☠ 键的归属组由**资源所在目录**决定，不一定是你填的那个：`icon_jiaju_fishing_deco`
填 `Display_Item` 后被面板改判进 `Display_FurnitureIcon` / `Path_FurnitureIcon`，
**这不是丢失**，键集合对账会报"Path_Item 丢 1"，去别的 Path 文件 grep 一下就能澄清。

### 「配置需要重新保存 / 详情见Console界面报错信息」弹窗 = 在催你 Save
出处 `DisplayKeyGroup.cs:540`（`Load()` 里的校验）：编辑器登记表里有、运行时 Path 里没有
⇒ `not found display key path for key: X` 并置 `needFix` ⇒ 弹这个框。
所以**补登记之后第一次 Load 必然弹它**，点确定再 Save 就对了，不是新故障。

### ☠ 这个弹窗会把 Unity 桥（EditorDebugMCP）一起冻住
桥在 `EditorDebugMCP.OnEditorUpdate → ProcessMessageQueue` 里处理请求，
**模态框把主线程的 update 顶住 ⇒ 桥对任何请求超时**（本次卡了 20 分钟，
`Get-Process Unity` 还是 `Responding=True`，Editor.log 只剩后台 timer 在打日志，极易误判成"Unity 卡死"）。
判定 + 解除（纯 Win32，不用鼠标）：
```powershell
# 1) 列出 Unity 进程的可见顶层窗口：模态框是 Class=#32770 那一行
[V2]::EnumWindows(...)  # 过滤 GetWindowThreadProcessId == Unity pid
# 2) 点掉它（IDOK=1）
$ok = [C2]::GetDlgItem($h, 1); [C2]::PostMessage($h, 0x0111, [IntPtr]1, $ok)
```
☠ `FindWindow($null,"配置需要重新保存")` 返回 0 不代表没弹框，**用 EnumWindows 枚举**。
☠ PowerShell 里 `$pid` 是只读内置变量，`[ref]$pid` 会整段报错——改名 `$procId`。
☠ 另一条容易误判：**退出 Play 后 Unity 若不在前台，编辑器 update 本身也会几乎停摆** ⇒
桥同样超时。先排模态框，再考虑把窗口 `ShowWindow(9)+SetForegroundWindow` 唤起。

---

## 「图显示成灰块 / 显示成上一张图」的诊断序（2026-09-22 纪念卡92 实证）

症状：预览页 LV.2 一整块灰 + 锁图标，同页 LV.1 的立绘却正常。

☠ **别先怀疑资源和 DK 注册**，这两层几乎都是好的。真正的卡点在
**`client/Assets/Editor/Config/tableResInfo.txt` 白名单**——
`ToDisplayKeyAssetPath` 在白名单挡掉时**早 return 空**，代码里
`if (!string.IsNullOrEmpty(dk)) SetImageWithDisplayKey(...)` 这种写法会**静默跳过赋图**，
于是停在 prefab 的占位色块，**不报错、日志也没有**。

### 四步诊断（从便宜到贵）

```bash
# ① 白名单有没有它 —— 90% 的问题在这一步就定位了
grep -c "DK_xxx" client/Assets/Editor/Config/tableResInfo.txt

# ② 找对照组：同类功能正常的那个，比一下白名单
#    本次：92_face1/face2 在、92_memory1/memory2 不在；85 的四个全在 -> 因果立刻清楚

# ③ 资源在不在、是不是 LFS 指针（<500 字节基本就是指针）
stat -c%s client/Assets/Resources/.../xxx.png

# ④ DK 注册完整性
python .claude/skills/displaykey/scripts/check_dk_integrity.py
```

### 根因判据：导表收录 DK 的条件是**两个都要成立**

`gdconfig/Tools/table_exporter/export_types/RowObjTransform.py` L70：

```python
if fieldDef.isRes and outputData:
    register_depend_res(outputData)      # 写进 tableResInfo
```

- `fieldDef.isRes` = 字段 **cn_name（xlsx 0-indexed row4）含 `DK_`**（`FieldDef.py:60`）
- `outputData` = **该行该字段的实际值**

⇒ ☠ **字段标了 DK_、DK 也注册好了，但配置表那一格是空的 → 照样进不了白名单**。
本次就是：`Dialogue[920101].DKBackground` 一直空，所以 `DK_img_memorial_card_92_memory1`
从来没被 register 过。补上配置那一格，导表才会收。

### ⇒ 补完配置必须重新导表，否则白名单不会变

`tableResInfo.txt` 是**导表产物**，不是手工维护的。改完配置 push 之后要跑
`jolt_verify.py <分支>` 触发导表，白名单更新了界面才正常。
**只合配置 MR 不跑导表 = 现象一模一样，会让人以为"改了没用"。**

本地想立刻验证：`tableResInfo.txt` 就是纯文本一行一个 key，手工加一行重启 Editor 即可，
但**只能用于本地验证**，下次导表会按配置重新生成。

☠ 数表头行时注意 **tsv 只有 4 行表头，xlsx 有 6 行**。cn_name 是 xlsx 才有的行，
在 tsv 里根本不存在——本次我在 tsv 上数第 5 行去找 cn_name，得出"cn_name 为空、导表会 fail"
的错误结论。想验该字段 isRes 是否成立，**最快的办法是看同字段有值的行有没有进白名单**
（85 的 DKBackground 有值且在白名单 ⇒ isRes 必为 True）。


## 2026-09-23：DK 检查优先用仓内 `displaykey_gate.py`
x3-project 仓内 skill `displaykey`（`.claude/skills/displaykey/scripts/displaykey_gate.py`，09-20 更新）把 DK 闸门分四档 `--pre-save / --pre-commit / --pre-build / --feature-done`，
比我们的 `x3_dk_audit.py / x3_dk_registry_check.py / x3_dk_register.py` **多了 objPath 存活 + guid 悬空**两项——正是本文前面记过的两类坑。在 `C:\x3-project` 起 cc 时优先跑它，我们三个脚本退成家目录下的备用。

## ☠ 2026-10-12：`x3_dk_register.py --add` 可能**只写 Display、不写 Path**，且不报错
远航赛同一会话连跑两次：第一次（banner，锚 `DK_img_Activity_turtle_week_bg`）Display+Path 都写了；第二次（icon，锚 `DK_icon_actv_turtle_week`）**两个仓都只写了 Display**，Path 一行没有，输出照常「落仓 …」。
症状 = 运行时 `ToDisplayKeyAssetPath` 返 `""` → HUD 图标沿用上一张图（显示成别的活动的立绘）。
**防线**：每次 `--add` 后立刻 `grep -c <DK名> Path_<ns>.asset` 应 = 2（keys 段 + values 段），再跑 keys[i]==values[i].key 平行校验；缺了就手插（紧跟同批上一条 DK 的两处，保证同下标）。根因未查（疑锚点 DK 在 Path 里的写法/位置与 Display 不同）。
另：同一 png 分别对 worktree 和主仓各跑一次工具 ⇒ **两边 guid 不同**；主仓只做本地验证时，把 worktree 的 `.meta` 拷过去并改 Display 里的 guid 对齐。

## df → dev 同步 DK / 图集的三个坑（10-14 门头礼包同步 dev，MR !3693）
- `Path_*.asset` 里 key 列表和值列表**必须同序**；并集合并时只追加 key 不追加对应值块（或顺序不一致）会整体错位（这次错位 591 个位置），pre-commit 的 `check_dk_integrity` 能抓到。sparse worktree 缺脚本时钩子会静默跳过，要手跑。
- dev 上道具图标图集已拆成 P0-P5 + `New/`（提交 5ee04d46260），没有 `AtlasItmeIcons.spriteatlas`；`CheckSplitAtlasFolders` 不许 ItemIcons 根目录有散图。df 根目录的新道具图标同步到 dev 要放进 `ItemIcons/New/`，并把 Path_Item 的 objPath 改成 New/ 路径（先例 sirentitle / WCtitle / abyss_coin）。
- tsv3way 合并驱动会把 Text__Text.tsv 里「对侧刚加的重复 key 行」吃掉（这次吞了 dev 新加的 104409-104432 共 24 行）。Text 表合并后要对比行数 / key 集合，丢了就以对侧最新为底重放自己的 key。

## 2026-10-15：从稀疏 worktree 直推 client 时 PNG 被 pre-receive 拒
- 现象：`remote rejected (pre-receive hook declined)`，前一行是 `Scanning repository for blobs stored in LFS ... (cancelled)`。原因是稀疏 worktree 的 pre-push 没把 LFS 对象传上去。
- 修法：先 `git lfs push origin HEAD`，再 `git push`，一次就过。
- 同一张图同步到另一分支时：先把 df 上的 .meta 原样 `git show` 到目标 worktree，再放图，然后跑 `x3_dk_register.py --add`。工具保留已有的 meta，guid 两分支一致。10-15 已修工具：源和目标是同一个文件时跳过复制，不会再报 SameFileError。

## 2026-11-10 阿米娜钓鱼大师落库补记（3 条）
- 稀疏 WT 新建子目录（如 `MemorialCardUpgrade/Amina/`）时，sparse 规则 `/…/Amina/` **不覆盖同级的 `Amina.meta`**，`git add` 只打 hint 静默漏提；要单独加 `/…/Amina.meta` 规则，提交前数 `git diff --cached --name-only | wc -l`。
- client 仓 pre-commit hook（`.githooks/video_policy.json`）对超码率（>6000kbps）mp4 会**就地自动转码并重新暂存**，提交进去的不是 KB 源文件；提交后 ffprobe 复核分辨率/帧率/音轨，并告知 KB 源仍是超标版。
- 导表 `[HeroSkin-Club]` 会所素材校验按 marker 目录找 client，稀疏 WT 没检出 `Club/images/mask`、`HeroClubVideo` 全目录时会**回落主工作区 `C:\x3-project\client`**（日志「会所素材校验源」那行可见）；只报 WARN 不阻断。HeroSkin 的 `DK_Interact*` 列导表不校验存在性，只进白名单。纪念卡 `[MemorialCard] DisplayKey 校验源` 则正确用 X3_CLIENT_ROOT。
- 纪念卡道具图标现成工具 `KB\方法论\tools\x3_card_item_icon_derive.py --job <卡号>=<face1> --ref <现役icon>`，几何与 110/111 完全一致（alpha bbox 51,21,213,241）。`art_spec_check.py` 对透明图按 alpha bbox 比例判，256 方图标/头像同族现役件也报 🔴，不作阻断依据。

## 2026-11-30 本地验新DK：定向导表时 tableResInfo 要手动回填（钓鱼头像框实踩）
- 现象：配置+图+Path_Item.asset 都对，Editor Play 里图标显示成别的图（珊瑚）。`ToDisplayKeyAssetPath` 返回空串。
- 根因：Editor 进 Play 时 `DisplayKeyChecker` 只把 `client/Assets/Editor/Config/tableResInfo.txt` 里的 DK 标为有效；WT 定向导表（`Const.OUTPUT_DEPEND_RES_FILE_PATH` 指到导表目录）不会更新 client 那份。
- 修：`diff` 导表目录的 tableResInfo.txt 与 client 那份（应只差自己的新 DK）→ 备份后覆盖；当前 Play 里不想重进就 `TFW.DisplayKeyExtension.MarkDisplayKeyAsValid("<DK>")` 再重开界面。
