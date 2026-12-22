---
name: x3-dk
description: X3 client 仓里 .png/.prefab 实际位置，DK→GUID 注册的 asset 文件，tableResInfo.txt 名单陷阱，看图找 DK 的实操路径
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9fa379f1-8095-4bed-9a37-401c299ba495
  modified: 2026-09-23
---

## ⚠️ client 仓美术图是 Git LFS 指针（2026-06-14 实证，反复读不到图的根因）
`C:\x3-project\client` 的 .png 大多是 **LFS 管理**：工作区里常只是 ~130 字节的指针文本(`version https://git-lfs...`)，**真图没下载**。症状：Read 读不到图/报不存在、PIL 也拿不到真像素、看不了别人的美术。
- 判别：`file <png>` 显示 `ASCII text` 或 `head -c 60` 见 `version https://git-lfs` = 指针；真图是 PNG 二进制（几 KB~MB）。
- 拉真图：`git lfs pull --include="<相对路径>"`（单张几秒；命令可能 exit 1 但文件已下载，看 `stat -c%s` 大小 >2000 即成功）。
- 我们自己新落仓的 png（如 ActvWorldCup/WC_*）是新加的真文件、不受影响，能直接读。

## X3 活动入口图标(ActvIcon)真规格 = 124×136 透明底自由形状物件（2026-06-15 实证修正）
⚠️ **推翻 2026-06-14 旧说"1024 满幅带背景非透明"——那是错的，反复犯糊涂的根源。**
实测真相（`git lfs pull` 后 PIL 直读）：
- **入库的真资产 = 124×136、RGBA 含透明、自由形状的主题物件图**。证据：`Spirits/Activity/img_Activity_icon_5.png`(金色双箭头) 和 `Spirits/ActivityImg/img_Activity_VD_icon_10.png`(夏日恋语花藤拱门) 都是 124×136、alpha extrema=(0,255)、透明底自由轮廓——**不是**满幅带背景的长方形缩略图。
- **图里不画圆/不画框**：列表里图标外那圈圆是 UI 层通用底框(`UIActivityListItem.mIconBgImage`)自动套的，所有活动共用，不在图里。把圆烤进图=双重圆+形状错（世界杯返工根因）。
- **出图规格**：主体居中、四角透明、奇幻半厚涂、与现有 `img_Activity_*icon_*` 同风格；**生成走高分辨率(1024)再缩到 124×136**（直接按 124 出会糊——旧note唯一对的一点），用 x3-media `activity_icon` 类型(透明底硬规则)。
- ActvOnline 表入口图标列 = **col22**（DK_img_Activity_*_icon_*，1-indexed；=脚本0-indexed col21 ActvIcon）；col23=bg(ActvImg)；col34(0-idx col33)=TopResource 右上角资源栏显示道具(`a|b`竖线分隔)。
- ⚠️**DK 双命名空间(2026-06-16 世界杯实证)**：**HUD入口图标(ActvIcon)解析走 `Path_Activity.asset`，道具图标(Item.DK_Icon)走 `Path_Item.asset`，两套独立 namespace**。想拿"道具图当HUD用"(如累充HUD用券图)：直接把 ActvIcon 列填道具 DK **不显示**(跨namespace找不到)；解=把该活动现用的 Activity-namespace DK 的 objPath **重指**到那张 png(Path_Activity 里改一行 objPath，配置列不动)，或在 Path_Activity 另注册一个新 DK 指向该 png。
- 💡 **反射**：对"某配置/资产该长啥样"犯糊涂时，**别空想/别靠旧note**——直接 `git lfs pull` 一个现成能用的同类活动(如夏日恋语)资产 PIL 直读+Read 看图反推，眼见为实。本条就是空想了一整会话(圆形该不该渲染、要不要写 UICircleGraphic.cs)后，靠看 img_Activity_VD_icon_10 才拉回正轨。
- ⚠️ **x3-media activity_icon worker 不做透明化(2026-06-15 两次实证)**：worker 对 activity_icon **多半直接吐白底图**(四角 alpha=255)，`transparency_method`/双底差分指令它**不一定执行**。结论：**实体物件图标(奖杯/箱子等)别跟 worker 较劲重派，本地一步抠白更可靠** → 用 `C:\ADHD_agent\scripts\flood_remove_white_bg.py`(四边洪水填充抠纯色底+可选 `--fit 124x136` 居中，保物件内部白)。验收必查四角 alpha=0、偏白边缘≈0。
  - ⚠️⚠️ **洪水抠白的命门**：它移除**与边缘相连**的背景白。若主体本身有白色部分且**与背景连通**(如玻璃/高光材质的白色足球顶、贴边白元素)，会被一起抠成透明/破洞(2026-06-15 世界杯足球被吃穿，调 thr 也救不了——玻璃高光是纯 255 白、与白底同色，颜色上无法分离)。
  - ✅ **玻璃/白高光主体的根治法 = 洋红幕重出 + 色键扣图(2026-06-15 验证有效)**：白底扣不开时，**别本地硬抠、别指望 worker 透明化**，改派 x3-media `general` 图生图：以原图为参考，让模型把同一主体**原样搬到纯洋红 #FF00FF 背景**(洋红离金/白/绿都远)，再用 `C:\ADHD_agent\scripts\chroma_key_remove.py --key magenta --fit 124x136` 色键扣幕(含去紫边+羽化)。白高光得以完整保留。绿幕同理但主体含绿(草)时别用绿。
  - ⚠️ rembg 语义抠图：本机 2026-06-15 **import 卡死**(onnxruntime 首次加载不返回)，别依赖；要用先单独验证能跑通。

## ⚠️ 改 PNG/sprite 后"没生效"=客户端缓存（2026-06-16 荣耀金币缩放实证）
换了仓库里的 .png（如缩放图标），**运行中的客户端/已构建包不会自动刷新**——跟配置 .bytes(pull+重启即更新)不同，sprite 要：① Unity 编辑器里**右键该 png → Reimport**（重新导入 sprite），或 ② **重建客户端/重打图集**(sprite 多打进 atlas，build 时烘焙)。**只 git pull 仓库、看运行中的旧包/旧图集 = 还是旧图**。所以"图标改了但游戏里没变"先别怀疑没改对——`PIL` 量一下仓库里 png 的真实占比(见下条)确认文件已改，再让客户端 reimport/重建。

## ⚠️ reimport 后图标还显白框 ≠ 缓存问题 = 图本身白底没抠真透明（2026-06-23 世界杯荣耀兑换所实证）
"改了/reimport 了 HUD 图标还是白底方块" 别只往缓存/AB想——**先量 png 的 alpha 直方图**(`全透明% / semi% / opaque%`)。activity_icon 常见根因=**图本身带白色不透明背景**(x3-media activity_icon worker 多半吐白底不做透明化，见上「worker 不做透明化」)。实测 WC_Exchange_Icon：全透明仅 8.8%、全不透明 91.2%、中间行左右边缘采样 `(254,254,254,255)`=纯白不透明 → 奖杯/钱袋贴在白卡上，reimport 当然没用(png 内容问题非缓存)。
- **判别**：`px[x,y][3]` 直方图；中段边缘像素 alpha=255 且 RGB 近白 = 假透明白底。
- **修(实体物件图标·奖杯/箱子/币)**：本地 `C:\ADHD_agent\scripts\flood_remove_white_bg.py <png> --out <test>` 洪水抠白(KB 首选·比 GRFal worker 快可靠)→量结果(透明%↑·四角/边缘 alpha=0·残留近白≈1-2%=主体高光正常)→看图确认主体无破洞→覆盖原图。白高光主体被抠穿才上 GRFal remove_bg/洋红幕(见上)。124×136 尺寸保持。
- **坑**：该类 png 多是 **Git LFS** 管理(commit 显示 `2 insertions/2 deletions`=只改 LFS 指针·二进制 push 时上传)。不在 atlas(grep `.spriteatlas*` 确认)则 dev/Editor reimport 直读即生效·无需重建 AB。

## ⚠️ jolt 导表 ≠ 下发 DK 资源（两条独立管线，2026-06-16 世界杯应援表情诊断）
"配置有 / dkasset 也写了，但 DK 进不去客户端"——根因几乎都是**只跑了 jolt、没重建客户端**。X3 资源进客户端走**两条互不相干的管线**：
- **配置表**（如 Emoticons 行）→ `jolt 导表`(tsv→ProtoGen/*.bytes) → 配置热更，pull+重启即生效。jolt **只管这条**。
- **DK 注册（Path_*.asset）+ 它指向的二进制（.png/.gif.bytes/prefab）** → **客户端资源构建**（Unity 打 AssetBundle / 重出包），**jolt 完全不碰**。
- 后果：只跑 jolt → 客户端"知道"有第 N 行表情、Res=`DK_WC_xxx`，但解析 DK 时包里**根本没这批资源** → 空白。这≠配置错，是没出客户端资源。
- 排查顺序（确认源仓全对后别再翻配置）：表行✅→Path_*.asset 的 keys/values **逐下标平行**✅(见上文"索引平行铁律")→二进制文件+.meta 齐✅→已 commit/push✅ ⇒ **剩下就是没重建客户端**，归客户端/程序出资源包，不是你 jolt 能代替的。
- **编辑器自测让 DK 生效**：① `Assets>Refresh`(Ctrl+R) 让 Unity 发现 git 拉来的新文件 → ② 右键目标目录 Reimport → ③ **重启 Unity**(Path_*.asset 是加载进内存的 DK→路径字典，手改文本后旧字典还在内存里，Reimport 不一定够，重启最稳) → ④ 重进 Play。⚠️前提:看项目 AssetBundle 模式开关——模拟/直读模式上面就够;读真实 AB 模式则编辑器也得先打 AB。
- **★"DK 文件全对但运行时显示旧图/不显示" = 客户端读旧 AB 包，新 DK 没烘进去（2026-06-23 深海转盘背景实证）**：典型特征=**同一活动里老 DK 显示对、新加的 DK 不显示**（深海转盘"盘面深海皮对、背景 turntable_bg 错"——盘面 DK 同事早期入、已烘进 dev 时打的 AB；背景是后加的 feature 新 DK、没进 AB）。**判据**：Path+Display+png+guid 全对、`LoadFromDisk`→`Save And Generate Code` 也做了、重启 Play 还不显示 → 不是配置/DK 文件问题，是**客户端在读真实 AB 模式、新 DK 没在包里**。**解**：切 Editor 模拟/直读模式（绕 AB），或重打 AB 把新资源烘进去。别再翻配置/重注册 DK（文件层没问题）。
- **★为什么"有的 DK 不用打 AB、有的要"（2026-06-23 用户追问·接管 keypoint）**：不是 DK 特殊，是**在不在你用的那个 AB 包里**。**dev 分支的 DK** 早经过构建打过 AB → 拉下来包里就有、直接显示、不用动；**feature 分支新加、还没合 dev / 没走出包的 DK** 不在任何 AB 包里 → 本地自测必须手动打 AB（`Tools>Project Builder>AssetBundle>Build Asset Bundles`，先 Clear 再 Build）或切直读模式。**合 dev 走正式构建出包后，feature 新 DK 就和老 DK 一样进 AB 包，谁拉都能看**。X3 打 AB 菜单路径 = `Tools/Project Builder/AssetBundle/`（Build/Clear/Profile Asset Bundles）；开发自测的快速直读模式开关代码里没明搜到，问程序。

## ⚠️ 图标主体占比规范（道具/货币 icon，2026-06-16 荣耀金币实证）
AI 生的 icon 常**主体满画布(占比 90%+)**，游戏里显大、跟现有道具不协调。**标准占比≈70-75%**(参考同类：尼罗猫眼石币 `ItemIcons/icon_global_Egypt02.png` = 69%×75%)。规范化法(同[[project-x3-worldcup-activity]]头像框48队/avatarframe那套)：①`alpha.point(lambda x:255 if x>=30 else 0).getbbox()` 取**真实主体bbox**(先阈值化排抗锯齿淡像素,否则 getbbox 被噪点骗成满画布) ②裁出主体 ③等比缩到 max边≈73%×画布边(256→~188px) ④居中贴回原尺寸透明画布。验收四角 alpha=0。**纯资源改图(同文件名/DK/meta)不用改配置/导表,只 commit client png**。

## 实际资源（.png）位置

| 类别 | 路径 |
|------|------|
| **活动图（节日 bg/icon/btn/box）** | `C:\x3-project\client\Assets\Res\UI\Spirits\ActivityImg\` 和 `ActivityImg_Download\` |
| 礼包面板图 | `C:\x3-project\client\Assets\Res\UI\Spirits\Pack\` |
| 视频 | client 仓内 video 子目录 |

实际 .png 文件名 = DK 去掉 `DK_` 前缀。
- `DK_img_Activity_VD_bg_13` → `img_Activity_VD_bg_13.png`
- `DK_img_Activity_summer_bg_10` → `img_Activity_summer_bg_10.png`
- `DK_img_gift_bg_28` → `img_gift_bg_28.png`

## DK 注册位置（X3 项目实际用的新系统）

| 文件 | 内容 |
|------|------|
| **`C:\x3-project\client\Assets\Editor\Config\DisplayKey\Display_*.asset`** | **★真源/编辑源**（entry 格式：`key:`(无DK_前缀) `type:` `desc:` `guid:`(指资源.meta) `exportCode:0`）。Unity「生成dk」(Ctrl+T / Save And Generate) **以它为准重新生成 Path_*.asset**。**不是旧系统！**（推翻 2026-06-14 旧记录） |
| **`C:\x3-project\client\Assets\Res\Config\DisplayKey\Path_*.asset`** | **运行时映射**（`H1DisplayPathAsset`，`DK_`前缀→objPath，keys/values 平行）。**由 Display 生成**；runtime/dev 直接读它解析 DK。Path key = `DK_` + Display key |
| `C:\x3-project\client\Assets\Editor\Config\tableResInfo.txt` | DK 汇总名单（**过期**：实际硬盘 .png 数量 > 此文件列出的 DK 数量） |

### ⚠️⚠️ 只写 Path、不写 Display = 不稳，一次「生成dk」就被清（2026-06-22 世界杯 278 DK 全丢事故）
**事故**：commit `e255ed352f9`「生成dk」(zhangli) 是一次 Unity **全量重导出**——以各 `Display_*.asset` 为真源重生成所有 `Path_*.asset`，把**只手写进 Path、没登记 Display** 的 DK **全部静默清掉**（净删 278 个，横跨 Path_Activity/Emoticons/Item/Memory/MiscIcons/Personalise/Role/Video 8 个文件）。世界杯整套外显(队徽48/队伍板48/头像框48/应援表情96/开箱兑换基金通行证入口图/足球宝贝Hero40皮肤/各类道具图标 共259) + 其他节日连带(深海/情人节/夏日/埃及/纪念卡/视频 19)全中招。
- **根因**：世界杯及多个节日当初都用「直接手编辑 Path_*.asset」快捷做法注册 DK（见本文件末「DK 注册即用」段），**漏了 Display 这一步**。Display 里没有 → 重导出按 Display 为准就删了。对照：酒馆头像框(tavern01-03)做对了——`3ab88152c5a` 先登 Display + `f38dc404494` 补登 Path，两边都有 → 同次重导出**保住了**。
- **铁律**：新增 DK **必须同时写 Display(真源) + Path(运行时)**，缺 Display 早晚被「生成dk」清。或：重导出前先 `git pull` 同步最新 Display。
- **诊断**：`git show <生成dk提交> --numstat | grep Path_` 看哪些 Path 被大改；`git show <commit> -- <file> | grep '^-    - key:'` 列被删 key；净丢 = 父提交 keys - 当前 keys。
- **恢复法（2026-06-22 实证，脚本 `scratchpad/restore_e255_dk_v2.py`）**：① 从 `<提交>^:<file>` 父提交取回 key→objPath（objPath 可能含空格/括号，正则用 `(.+)` 不是 `(\S+)`）② **Path 用「父提交锚点法」纯插入**：把每个丢失 key 插到「它在父提交里的最近前驱-且当前仍在-的 key」之后（父提交本身是 Unity 排好序的，照此插即保持有序）③ **Display 末尾追加**（key 去 DK_ 前缀 + 从 `<client/objPath>.meta` 读 guid + type + exportCode:0；Display 是 list，顺序无所谓）④ **纯插入、绝不重写现有行**（整段重建会改坏历史损坏条目，如 underwear_icon33 的 objPath 被拆成两行 `...icon33`+`        1.png`，重建会丢续行）⑤ 每文件**自适应行尾**(LF/CRLF，别硬编码，否则混用)⑥ 校验：diff 纯增零删 + keys≡values 平行 + 每个 objPath 文件真实存在。
- **⚠️ Path 排序不是 Python `str.lower()`**：是 .NET 文化敏感排序，标点(`_`/`(`/`)`)collation 复杂（如 `goldbag(small)` 排在 `(small_1)` 前，`_`≠最低标点）。**别试图复刻比较器**——用上面的「父提交锚点法」绕开。
- **gdconfig 子模块脏时 x3-project 提交被 pre-commit 钩子拦**（`uncommitted gdconfig content changes block`）——子模块有在途改动时父仓提不了，别绕钩子，等在途状态清掉再提交。

### Path_*.asset 文件格式（YAML）

```yaml
MonoBehaviour:
  m_Name: Path_Activity
  type: Activity
  paths:
    keys:                              # DK 名列表（按字母序）
    - DK_img_Activity_summer_bg_11
    - DK_img_Activity_summer_bg_12     # ← 新加
    - DK_img_Activity_summer_bg_2
    ...
    values:                             # 对应 path 列表（按 keys 同序对应）
    - key: DK_img_Activity_summer_bg_11
      objPath: Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_summer_bg_11.png
    - key: DK_img_Activity_summer_bg_12   # ← 新加
      objPath: Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_summer_bg_12.png
    - key: DK_img_Activity_summer_bg_2
      objPath: Assets/Res/UI/Spirits/ActivityImg_Download/img_Activity_summer_bg_2.png
    ...
```

**`keys` 和 `values` 是两个并列列表，按索引对应**。手工编辑必须同时在两处插入对应内容，否则 DK→path 映射错位会导致整批 DK 加载错误图片。

### Unity 编辑器入口

菜单 `Config / Display Key`（快捷键 **Ctrl+T**），打开 `DisplayKeyPanel.cs` 编辑窗口。
- 入口源码：`Assets/GameMainLogicEditor/Tools/DisplayKey/DisplayKeyPanel.cs`
- 在面板里添加 DK 名 + 拖入 sprite → 自动写入对应 Path_*.asset
- 比手工编辑 yaml 更安全（不会错位）
- **★刷新「已 push 的新 DK」让运行时生效的正确按钮顺序 = 先 `LoadFromDisk` → 再 `Save And Generate Code`**（2026-06-23 转盘背景实证）：面板初始内存是旧状态，先 LoadFromDisk 把磁盘最新（含新 push 的 DK）灌进内存，再 Save 才不会倒退。**绝不能跳过 LoadFromDisk 直接 Save**——旧内存覆盖磁盘 = 清掉新 DK（同 e255 全量重导出机制）。症状：DK 文件/guid/Path/Display 全对但运行时 ActvImg 显示旧图 = 字典没刷新。

### 手工命令行编辑（无 Unity 时的应急方案）

如果只是加 1 个 DK（紧急修 BUG）可以直接编辑 Path_Activity.asset：
1. `keys:` 段按字母序找邻近位置，加 `    - DK_xxx`
2. `values:` 段找邻近 entry，加 `    - key: DK_xxx\n      objPath: Assets/...`
3. 两段顺序必须一致；2026-05-27 落 `DK_img_Activity_summer_bg_12` 实测可行（x3-project MR !224）

## 批量注册 DK（脚本化，2026-06-14 世界杯96个实证）

一次注册几十~上百个 DK（如 48 队×2）别手工，按 memory 的"两段末尾同序追加"写脚本：
1. 落仓：图拷进 `Spirits/<目录>/`，每张配 .meta（抄同目录现成 sprite meta，正则换 `guid`+`spriteID` 为 `uuid4().hex`）。
2. 注册 `Path_Activity.asset`（活动类资源都进这个）：定位 `    values:` 行索引 vi → keys 段在 `lines[:vi]` 末尾插 N 个 `    - DK_xxx` → values 段在 EOF 前追加 N 组 `    - key: DK_xxx`/`      objPath: Assets/Res/UI/Spirits/<目录>/xxx.png`，两段同序。先备份 .asset.bak。
3. **必校验**：keys 列表 == values 的 key 列表（平行一致），且 `git diff --numstat` 应纯增不减（删=动了别人的行）。
   - ⚠️⚠️**索引平行铁律(2026-06-16 荣耀金币血泪)**：`Path_*.asset` 是 Unity SerializedDictionary，**keys[i] 与 values[i] 按下标配对，不是靠 values 里的 `key:` 字段**。所以新 DK 必须在 keys 段和 values 段**插在同一个锚 key 之后(同位置)**；若两段用不同锚(如 keys 在 EmoteChest 后、values 在 AvatarFrameChest 后)→ 插入点错位 → 新 DK 按下标指到隔壁条目的图。**症状**：`item.DK_Icon=DK_WC_GloryCoin` 却显示成宝箱(=被错位指到了 EmoteChest 的 png)，keys/values 条目数还相等(566==566)、objPath 字面也对、骗过粗检。**单个插入务必同锚；批量末尾追加天然同序所以安全**。校验要逐 index 比对 `keys[i]==values[i].key`，不能只比条目数。修法=把 values 段错位的两对调换顺序对齐 keys 段。
4. DK 命名 = `DK_` + 文件名去 .png（如 `DK_WC_Badge_BRA`）。
- 实战 commit f46cd774b2e：96 DK 一次入表，1103→1199 平行一致，diff 288 增 0 减。client 直接 push dev_festival（无 Unity 也可，命令行追加比 Ctrl+T 更可控、且不会像全量重导出那样删别人的）。

### ⚠️⚠️ 末尾追加"安全"有前提：keys 必须在排序里单调，否则 Unity 编辑器反序列化静默丢弃（2026-06-16 世界杯应援表情血泪，推翻"末尾追加天然安全"）
> ⚠️ 2026-09-23 已修正：仓内权威判定 Path 反序列化**只按下标 zip**，末尾对齐追加不会让编辑器丢条目（下次 Save 自动重排）；真不变式只有 `keys[i]==values[i].key`（`check_dk_integrity.py` 维度 B 验）。落手仍用工具 `--anchor` 插同族区段（diff 好审、工具强制要求），但「末尾追加会丢」不再是理由；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md`；详见 skill `x3-dk-register` references/conflicts.md #2
`Path_*.asset` 的 `paths` 是 **`SerializableSortedDictionary`（有序字典）**。runtime(built client)按平行数组建 dict、顺序无所谓；**但 Unity 编辑器侧反序列化要求 keys 按它的排序递增，遇到第一个"比前一个 key 小"的乱序条目就从那里开始把后面全丢掉**（不报错、Library 也正常重导）。
- **触发条件**：末尾整块追加的 DK 里有**两个交替的命名家族**——本次 `DK_WC_xxx`(动图) 和 `DK_icon_global_WC_xxx`(icon) 逐队交替 → 排序键在 `w`/`i` 之间来回跳 → 非单调 → 编辑器丢掉整批 WC（文件里有、`Inspector` 里没有、运行时 `displayKey X not found`）。**Path_Activity 那 96 队徽没事，是因为 `DK_WC_TeamPanel_*`/`DK_WC_Badge_*` 同 `dk_wc_` 前缀、单调不跳**——所以"末尾追加"只对单调 key 安全。
- **症状链**：配置✅+Path_*.asset 文件里 keys/values 平行✅+png 已导入 GUID 有效✅+已 commit✅，但运行时 `not found` 且重启无效 → **点 asset 看 Inspector：缺的 key 不在列表 = 中招**。
- **Unity 的排序 = OrdinalIgnoreCase**（实证：`sorted(keys, key=str.lower)` 能复现现有条目顺序；`sorted()` 纯码点 ordinal 不匹配，**别用 Python 默认排序**）。
- **修法（不删数据，只重排位置）**：解析 keys + values(key,objPath) → `sorted(pairs, key=lambda kv: kv[0].lower())` → 重写两段同序 → 校验 `keys==values` 平行 + `keys==sorted(keys,key=str.lower)` + 数量不变 + git diff 纯重排。reimport+**重启 Unity**(清静态 DK 字典缓存)→ Inspector 验缺失 key 回来。⚠️中招后**别点 Ctrl+T 重新导出**(此时 Unity 内存已丢该批，一存就把它们永久删出文件)。
- **预防**：批量末尾追加后，最后统一对**整个 keys/values 按 lower() 排一次序**再落仓（= Unity 自己 Ctrl+T 导出的顺序），一劳永逸。

## tableResInfo.txt 不是 ground truth

2026-05-26 排查夏日恋语图时：tableResInfo 只列 5 张 summer_bg（1/2/8/9/10），实际硬盘 11 张（bg_1 到 bg_11 全有）。**不要把 tableResInfo 当作"美术出过几张图"的判据**，直接 `find / Glob` .png 文件最可靠。

## X3 节日 DK 命名约定

| 节日 | DK 前缀 | 例 |
|------|--------|----|
| 情人节 | `VD_` (Valentine's Day) | `DK_img_Activity_VD_bg_13` |
| 夏日恋语 | `summer_`（**不是 `summer_love_song_`**） | `DK_img_Activity_summer_bg_10` |
| 圣诞 | `Christmas_` / `xmas_` | |
| 万圣节 | `halloween_` | `DK_img_Activity_halloween_bg_16` |
| 尼罗（埃及节）| `Egypt_` / `MF_`（Mermaid Fest？）| `DK_img_Activity_Egypt_bg_15` / `DK_img_Activity_MF_bg_13` |
| 新春 | `spring_` / `springfestival_` | `DK_img_Activity_spring_bg_3` |

## 看图 / 找 DK 操作

```bash
# 看具体图（在对话里用 Read 直接读 .png 会内联显示）
find C:/x3-project/client/Assets -iname "*Activity_summer_bg*.png" 2>/dev/null

# Explorer 打开浏览
explorer.exe "C:\x3-project\client\Assets\Res\UI\Spirits\ActivityImg_Download"

# 查某 DK 是否已注册（在 tableResInfo / 任何 Display_*.asset 出现即注册）
grep -rn "DK_img_Activity_summer_bg_1" C:/x3-project/client/Assets/Editor/Config/
```

## 实战经验

- **配置写新 DK 前先看 client 仓有没有 .png**：硬盘上有就能用，不在硬盘上得让美术先出图 + 走 [[workflow_x3_dk_registration]]
- **tableResInfo.txt 看起来缺图时**：去 ActivityImg/ActivityImg_Download 目录用 `find -iname` 真实搜，名单可能是过期版本
- **跨节日复用 DK 是 BUG 信号**：节日活动用了别节日前缀的 DK（如夏日活动用 `VD_*`），90% 是没换图，需要确认美术

## ★「DK not found」标准诊断法 = 按分支拉四格矩阵（2026-07-07 深海schedule_icon实证）
报 `DK_xxx not found` 别先怀疑缓存/AB，**先对 dev 与 dev_festival 各查四格**：①配置引用（gdconfig `git grep <DK> origin/<br> -- tsv/`，读远端别读工作树）②Path_Activity 注册 ③Display_Activity 注册 ④png 是否在树上（`git ls-tree`）。四格矩阵一摆，脱节在哪层秒见。
- **新病型：上线期配置同步 dev、client 资源没跟**——gdconfig 上线期规矩是改 dev+qa，但 client 仓的 DK 注册+png 常只在 dev_festival（各自独立提交，没人管同步）→ dev 基底客户端读到线上活动配置就报 not found。修=把入库 commit cherry-pick 到 dev（client dev 受保护走 MR）。实证：深海每日礼包102993 的 `DK_img_Activity_deepsea_schedule_icon`（入库 47fe47b0124 仅在 dev_festival；深海其余 HUD 图标都合到了 dev，唯独这笔漏了）。
- 推论：**gdconfig 跨线同步配置时，凡带 DK_ 新引用的行，必须连带核对 client 仓该 DK 在目标线的注册+png**（换线自查点+1）。

## ⚠️ 踩坑：Unity 全量重导出 Path_*.asset 静默删掉别人手工注册的 DK（2026-06-05）

**现象**：合并/上传美术后，一批节日资源「掉了」——背景/ICON/HUD 入口图标空白，且**跨多个节日**（夏日 + 尼罗同时掉）。

**根因**：有人在 Unity 里 Ctrl+T 重导出 DisplayKey 后整文件提交 `Path_Activity.asset`（commit msg 常见「XXX美术上传」「重新导出displaykey配置」），但他的本地 Unity 工作区 DisplayKey 状态是**过期的**（早于别人后来手工/单独提交追加的节日 DK）。这份全量重导出会**覆盖整个 keys/values 段、静默删掉**那些较新的注册行。`png 文件还在硬盘上，只是 .asset 里的 key+objPath 两行没了` → 加载失败表现为资源空白。

实战：`046c519e874 海妖美术上传`(龚亮) 一次删了 7 个 DK（`VD_icon_9/10`、`Egypt_icon_11/12`、`summer_bg_12`、`VD_bg_18`、`ActvNewQueue_Hud`），全是 linkang `b29dc46f5cb`+team 早先单独提交注册的。

**「掉了」的资源 → 配置字段定位**（先确认 DK 名，再查谁引用它）：
- 礼包 ICON → `Pack.Icon`(col27) / `ChainPack.Icon`(col3) / `PackTypeInfo.Icon`(col4)；装饰阶梯礼包三处都要查（见 [[reference_x3_pack_tab_icon]]）
- 礼包背景 → `Pack.MainBg`(col30) / `BottomBg`(col31)；`Pack.Head`(col25)=主界面入口图标
- **拜访礼包面板小图** → `ActvVisitPack.DK_PackIcon`(col8)
- **「HUD」=活动主界面入口图标** → 多在 `ActvOnline` 表（用户口中拜访礼包「HUD 掉了」常指这个，不是 Pack.Head）

**诊断方法（git pickaxe 定位删除提交）**：
```bash
# 1. DK 当前是否还注册（key=0 即丢了）
grep -c "key: DK_xxx$" client/Assets/Res/Config/DisplayKey/Path_Activity.asset
# 2. 谁删的（-S 列出改变该字符串出现次数的提交，最新一条+当前缺失=删除者）
git log --oneline -S "DK_xxx" -- client/Assets/Res/Config/DisplayKey/Path_Activity.asset
# 3. 该提交一次删了哪些（看全貌，别只修用户报的那几个）
git show <commit> -- .../Path_Activity.asset | grep -E '^-    - DK_'
# 4. png 还在不在（在=只需补注册行，不用重新出图）
git show <commit>^:.../Path_Activity.asset | grep -A1 "key: DK_xxx$"   # 取回 objPath
```

**修复（2026-06-05 实测安全手法，覆盖"按字母序插"的旧说法）**：
- 真正的运行期不变式是 **`keys[i] == values[i].key` 按 index 平行对应**（验证：提 keys 列表 + values 的 `- key:` 列表，两者完全相等）。runtime 把两个平行数组建成 dict 查，**顺序不影响功能**。
- ⚠️ 文件**不是 Python ordinal 排序**（`keys==sorted(keys)` 为 False）——Unity 用的是大小写不敏感/.NET 式排序，**别试图复刻字母序插入**（bisect 会算错位、还可能打乱已有行）。
- ✅ 安全做法：**把 N 个 `key` 追加到 keys 段末尾（`values:` 行之前）+ N 个 `key/objPath` 追加到 values 段末尾（EOF 前），两段同序**。这样既保住 index 对应（老条目 0..n-1 不动、新条目 n..n+N-1 在两段同位），diff 又小又好审。下次谁 Unity 重导出会自动重排，无副作用。
- 取 objPath：`git show <删除提交>^:.../Path_Activity.asset | grep -A1 "key: DK_xxx$"`。png 在仓库就只补注册行，不动美术。
- 坑：文件里可能有**历史损坏条目**（如 `DK_img_Activity_underwear_icon33` 的 objPath 被拆成两行 `...icon33` + `        1.png`），解析 values 时按"只匹配 `- key:` 行定位"绕过它，**别去修**（不是你的活）。
- client 仓 protected dev → feature branch + MR（[[workflow_x3_protected_branch_mr]]，MR 中文 title 可用=UTF-8 bytes body+charset头，编码没把握时 ASCII 保底）。提交只 `git add` 目标 .asset，别带进工作区里别人的 prefab WIP。

**预防**：禁止「XX美术上传」式整文件全量重导出 Path_*.asset；新增 DK 应只追加自己那几条 key+value，或重导出前先 `git pull` 同步最新注册。关联 [[workflow_x3_config_merge_truth]] 同属「整文件覆盖丢别人改动」家族。

## ★多agent共享client仓·DK注册改完立即commit(2026-06-23深海HUD实证)
- **坑**:并发的另一个agent对同分支做 `git pull` 快进 / `git add -A` commit → **pull FF 把我未提交的 Path/Display 编辑整段冲掉**(working tree+index都没了);幸运的是他 `git add -A` 把我 **untracked 的 png/meta 扫进了他的提交**(反而幸存·meta guid保留)。
- **教训**:共享client仓多agent时,**DK注册(Path+Display)改完马上 commit**,别留working tree过夜;被冲掉后=pngs在盘上(untracked幸存),只需**复用现存meta guid重注册Path/Display**(脚本`scratchpad/rereg_hud.py`:读meta guid+排序插Path跳已存在+追加Display跳已存在)再立即commit。
- **★双补扛Ctrl+T实证**:我9 HUD+拼图封面+深海框+纪念卡 全 Display+Path 双补 → 用户Ctrl+T Save全量重导出后**一个没掉**(Display是真源·重生成Path含它们);**只Path不Display的早被清**(铁律再验证)。
## ★Ctrl+T Save「净删」判定:看key集合set diff·别只看numstat(2026-06-23)
- 全量重导出后 `git diff --numstat` 某Path文件显示如 19增/20删(净-1)≠丢了DK——多是**重排(删旧位+加新位)+空行/格式差**。**真丢判定** = `before_keys(git show HEAD:file) - after_keys(working) 的set差`;set差为空=纯重排没丢(本次Path_Personalise/Role/Emoticons numstat均-1但set差=0=没丢)。
- **Save重排要不要提交**:功能不需要(runtime读Path平行数组·顺序无关·DK已在各自commit);多agent并发时**别提交大范围重排**(动别人模块Path易冲突)·想锁Unity规范序才提交。丢弃=`git checkout --`回干净态·已commit的DK不受影响。

## ★DK 注册即用，dev 不过包（2026-06-22 世界杯铭牌实证）
- **X3 dev/Editor 走 LocalAsset 直读 AssetDatabase**：新图注册进 `Path_*.asset`(DK→objPath)+Unity 导入(GUID 解析正常)后，**Editor Play / 本地 dev 直接能加载**，**无需 AssetBundle 重建**。重建 bundle 只对「打出来的独立/移动客户端」才必要(运行时走 BundleManager 查 manifest，见 ResourceMgr/AssetMgrImpl.AB/BundleManager)。bundle 全量重建入口=`Tools/Project Builder/AssetBundle/Build Asset Bundles`(TFWEditor.X3Builder.BuildAssetBundles)。
- **验证 DK 是否生效(无需 Play)**：`scripts/client.py --port <Editor> invoke --type TFW.DisplayKeyExtension --member ToDisplayKeyAssetPath --kind call --args "DK_xxx"` → 返回正确 objPath 即注册成功(见 [[DebugUtils]])。
- **`sValidDisplayKeys` 不是运行时门**：`DisplayKeyExtension.ToDisplayKeyAssetPath` 里 `#if UNITY_EDITOR` 的 "未被配置表使用或导出到代码" 校验**仅当 `OpenDisplayKeyValidation()` 被调用(DK 审计工具)时才生效**；正常 Play/Editor 下 `sValidDisplayKeys==null`→跳过，DK 直接按 Path_*.asset 解析。
> ⚠️ 2026-09-23 已作废：`sValidDisplayKeys` 在 **Editor 进 Play 时由 `DisplayKeyChecker` 构建有效集、闸门是开的**（Edit 模式不开；真机无此校验但打包按有效集收资源），不是「默认 null = no-op」；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + workflow_x3_dk_registration 09-07「被实机推翻了一半」段；详见 skill `x3-dk-register` references/conflicts.md #4
- **直接手编辑 Path_*.asset 注册 DK（无 Unity Ctrl+T）即可**：按单锚平行插 keys[]/values[] 段(见 [[project-x3-worldcup-activity]] v0.37 注册脚本)，Unity 重导后 DisplayKey 系统读取生效。

## 🏗️ DisplayKey 系统三层结构 + 排查顺序（2026-07-28 全面摸底，排查"DK 全掉"必读）

**运行时读的不是 `Path_*.asset`，是汇总清单 `PathAssetList.asset`**——这点搞错会白查一圈。

| 层 | 文件 | 作用 |
|---|---|---|
| ① 运行时配置 | `Assets/Res/Config/DisplayKey/DisplayKeySetting.asset`（路径写死在 `TFW.DisplayKeySetting` 的 `[SerializedPath]`） | 定义 `runtime.configPath` + `manifestName`（=`PathAssetList`），拼出②的路径 |
| ② **运行时汇总清单** | `Assets/Res/Config/DisplayKey/PathAssetList.asset`（~3KB） | 列出全部 50 个 `Path_*.asset` 的路径 + **`displayKeyTotal`（DK 总数）**。**运行时实际加载的是它** |
| ③ 分组注册 | `Path_*.asset`（50个，运行时）/ `Display_*.asset`（Editor 侧） | 真正的 DK→路径映射 |

调用链：`DisplayKeyExtension.ToDisplayKeyAssetPath` → `EnsureLoaded` → `GetDisplayKeys` → `FetchDisplayKeys` → `DisplayKeySetting.GetRuntimePathAssetListPath`

### ✅ `displayKeyTotal` 是最好用的验证指标
改完 `Path_*.asset` 后看 `PathAssetList.asset` 的 `displayKeyTotal` 有没有涨——**涨了就说明 Unity 已认到新 DK**（本案实测 8597→8618，正好＝新增的 21 个）。
`git diff PathAssetList.asset` 通常只有这一行变化，一眼可判。**文件才 3KB 是正常的**（只存路径列表不存 DK 内容），别当成"被清空了"。

### 🪤 两个同名易混类，别搞错
| 类 | 位置 | 用途 |
|---|---|---|
| `TFW.DisplayKeySetting` | `Assets/Scripts/DisplayKey/` | **运行时真正用的**，配置在 `Res/Config/DisplayKey/DisplayKeySetting.asset`（有值） |
| `Displaykey.DisplayKeySettings` | `Packages/com.tfw.resources/` | **Export 工具**用的，配置在 `ProjectSettings/TFW Settings/`（**resPath 等全空，远端也空＝仓库常态**） |

→ **`Framework/Config/Export Display Key` 这个菜单在本项目用不了**：它第一步 `CheckSettingPath` 就因路径空抛异常（还会弹对话框+打开 Project Settings）。**团队不走这条路，DK 靠直接编辑 `Path_*.asset` 管理。别照 README 去点它。**

### 📋 "DK 全掉"排查顺序（按这个走，别乱猜）
1. **冲突标记**（最高频真凶）→ 见 [[reference_x3_project_repo]]「解决冲突后必须 grep 复查」。YAML 混入标记＝整个文件解析失败＝该文件所有 DK 失效
2. **注册文件结构** → 体检脚本 `~\AppData\...\scratchpad\check_all_dk.py` 的逻辑：冲突标记／YAML 头／`m_Script`／keys=values=objPath 条目数一致
3. **`displayKeyTotal` 有没有涨** → 没涨＝Unity 没认到改动，先 `AssetDatabase.Refresh` + Reimport 目录
4. **重启 Unity** → `Path_*.asset` 是**加载进内存的字典**，Refresh/Reimport 都不一定换得掉内存旧字典
5. 以上全过还不显示 → 才是 **AB 包问题**（新 DK 没烘进包，见上文「有的 DK 不用打 AB、有的要」）

> 🤖 **可用 DebugUtils 桥远程操作 Unity**（无需人工点）：
> `python "../.claude/skills/DebugUtils/scripts/client.py" invoke --type UnityEditor.AssetDatabase --member Refresh --kind call`
> Reimport 目录：`--member ImportAsset --args "<路径>" 1 --arg-types "System.String" "UnityEditor.ImportAssetOptions"`
> ⚠️ Play 模式中/编译中桥会「连接被拒(WinError 10061)」，等域重载完再试。

## ★DK 入库后需 Ctrl+T Save（2026-06-23 用户嘱·通用）
> ⚠️ 本节已作废（2026-09-23 清理）：旧说法「DK 入库后必须在 Unity Ctrl+T Save 才生效、Save 前先 git pull（e255 事故同源）」→ 现行：默认 Display+Path 两处手工写齐即可，不点 `Save And Generate Code`；真要 Save 先跑 `--pre-save`（孤儿 + `check_display_guid.py`），Editor 开着时 pull/手工写盘过的 DK 不许 Save，收口跑 `displaykey_gate --feature-done`；详见 skill x3-dk-register references/conflicts.md #1 / [[workflow_x3_dk_registration]]

## ★坑：DK 已注册但 `exportCode:0` → 代码用 `DisplayKeyConfig.DK_xxx` 编译报 CS0117（2026-06-23 队列礼包实证）
`Scripts/Config/DisplayKeyConfig.cs` 是**自动生成**的常量类(`public const string DK_xxx = "DK_xxx"`)，**只为 `exportCode: 1` 的 DK 生成常量**。DK 在 `Display_*.asset`/`Path_*.asset` 注册了、PNG 也在，但若 `exportCode: 0`(默认)，`DisplayKeyConfig` 里就**没有**对应常量 → 代码写 `DisplayKeyConfig.DK_xxx` 报 `CS0117: 'DisplayKeyConfig' does not contain a definition for 'DK_xxx'`。整个 CardCollectionV2 家族(195个)全是 exportCode:0=都不导出，靠 DK **字符串**用。
- **判别**：`grep -A4 "key: <dk名>" Display_*.asset` 看 exportCode；`grep -c "<dk名>" Scripts/Config/DisplayKeyConfig.cs`=0 即没生成常量。
- **修法（推荐·一行·零风险）**：DK 取图的 API(如 `ItemUnitView.SetIcon(string)`→`UIHelper.SetImageWithDisplayKey`)吃的就是 **DK 字符串**，且 `DisplayKeyConfig.DK_xxx` 常量值也只是 `"DK_xxx"`——直接传字符串字面量 `SetIcon("DK_img_card_v2_new_queue")` 等价，编译立即过，无需 Unity 重生成。
- **备选（要常量才用）**：Display 条目 `exportCode:0→1` + Unity Ctrl+T Save 重生成 DisplayKeyConfig.cs。⚠️Ctrl+T=全量重导出有 e255 删别人 DK 风险(见上「DK 入库后需 Ctrl+T Save」)，且为单个 DK 破例导出跟同族不一致——能用字符串就别走这条。

## ★坑：工作区 .meta 纯 guid 改动 = Unity 重导 churn·别提交（2026-06-23 深海节实证）
多 agent/分支来回切时，client 仓常冒出一批 `.meta` **只改 `guid:` 那一行**(别的没动)的未提交改动；同文件**每次切分支新 guid 都不一样**(随机重滚)=Unity 反复重导入触发，非有意改。**危险**：老 guid 多被 prefab/mat 引用→**一旦提交引用就断**(资产 missing 丢图/丢材质)。判别:`git diff <meta>` 只有 guid 一行变 + 资产是真文件(非LFS指针)。**处理:别 commit·别在 Ctrl+T Save 时连带提交→`git checkout -- <meta>` 还原基线 guid**。


## ★`PathAssetList.displayKeyTotal` 是真实计数，加/删 DK 必须同步（2026-07-28 实证）

`Assets/Res/Config/DisplayKey/PathAssetList.asset` 末尾的 `displayKeyTotal` **不是装饰字段**，
它等于全部 `Path_*.asset` 里 `- key: DK_` 条目的**总数**：
```python
sum(len(re.findall(r'^\s+- key: DK_', open(p).read(), re.M))
    for p in glob.glob('Assets/Res/Config/DisplayKey/Path_*.asset'))
```
**验证方法可信**：Unity 自己重算出 8618，用上式数工作区（含我新加的 1 条）得 8619，**严丝合缝**。

**实测发现的两个坑**：
1. **已提交状态长期漂移**：仓库里声明 `8597`，实际数出来 `8623`，**差 26**——
   说明历史上多次加 DK 没更新总数。Unity 打开工程会**自动重算并把文件改脏**，
   这就是 `PathAssetList.asset` 老是出现在 `git status` 里的原因。
2. **该字段是全局的，所以它把不相关的人的改动绑在了一起**：
   本次工作区里 `Path_Activity.asset` 比 HEAD **少 5 条**（他人未提交的在途删除）。
   此时如果我把重算后的 total 一起提交，就等于**替别人的删除拍了板**——
   提交后「声明值」会与「已提交内容的实际值」对不上。
   → **纪律：自己只加了 DK 就别顺手提交 `PathAssetList.asset`**，除非工作区里没有他人的 `Path_*` 在途改动。
   判断方法就是上式，分别对 `HEAD:` 版本和工作区版本数一遍做差。

**配套**：`C:/ADHD_agent/skills/x3-dk-tools/check_all_dk.py` 查的是「冲突标记 / YAML 头 / 条目数一致性」，
**它不查 displayKeyTotal 对不对**，两者互补，别以为它全过就没问题。

## 🔴🔴DK 注册是**三处**不是两处（2026-07-28 马戏节实证，一次踩穿）
> ⚠️ 本节已作废（2026-09-23 清理）：旧说法「`tableResInfo.txt` 是 master，Ctrl+T 拿它全量重生成 `Path_*.asset`」→ 现行：Save 以 `Display_*.asset` 为唯一真源重建 Path；`tableResInfo.txt` 是导表产物白名单（`Utils.py outputDependRes()` 整文件重写，别手改；缺了=运行时不显示，07-28 马戏节签到 icon/bg + BINGO 底图 + 扭蛋机 bg 四 DK 即漏此）；判注册仍三处都 grep（Display `key: <key>$` / Path `DK_<key>$` / tableResInfo `^DK_<key>$`）；详见 skill x3-dk-register references/conflicts.md #5 / [[workflow_x3_dk_registration]]

## 「图不显示」排查顺序（别一上来就重建 AB）
1. **文件在不在**磁盘上？——用 sparse worktree 推远端的资源，主工作区并没有（见 [[reference_x3_project_repo]]）。
2. **三处注册**齐不齐？（上表）
3. 配置指向对不对？（`ActvOnline.col21/col22`、`ActvPuzzle.col3`、`MemorialCard.col4/col5`、`Item.col20`）
4. 以上都对才轮到 Unity 导入 / AB：**白图空图＝DK 没生效；显示旧图＝AB 缓存**。
- **两种报错文案含义完全不同，别混着查（2026-07-28 实证）**：

| 日志 | 含义 | 处置 |
|---|---|---|
| `displayKey DK_xxx not found!` | **真·找不到**：文件缺 / 三处注册缺 | 按上面 1-2 步查 |
| `displayKey 'DK_xxx' 未被配置表使用或导出到代码!` | DK **注册好了**，但客户端认为**配置表没人引用它** | **先别改配置**——去验 bytes：`grep -ac "<关键词>" Assets/Res/Config/ProtoGen/<表>.bytes`；**grep 得到 ≥1 就说明配置是对的，问题是 Unity 缓存了旧配置** |

- 🔴**配置表 和 DK 字典都是进程内 static 缓存**（`DisplayKeyExtension.EnsureLoaded()`: `if (sDisplayKeyAsset != null) return;`）。**Ctrl+R / Ctrl+T / 退出 Play 重进都不保证清掉**（关了 Domain Reload 时静态变量根本不重置）→ **改完配置 bytes 或 DK 注册，最保险是重启 Unity Editor**。
  - 判据：**bytes 文件的修改时间 早于 Unity 启动时间＝一定读到了新的；晚于＝Unity 手里是旧的**。本次即 bytes 写于 22:34、报错发生在次日 10:12 而 Editor 从未重启，故一直用的旧配置。
- 💡`PathAssetList.asset` 的 `displayKeyTotal` **只是字典初始容量**（`new Dictionary<>(total)`），数值不准不影响功能，**别把它当校验去追**。

## 🔴 `tableResInfo.txt` 是 **ordinal 序**，不是 `lower()` 序——按 lower() 重排会重写整个文件（2026-08-10 实测）
> ⚠️ 2026-09-23 已修正：`tableResInfo.txt` 是**导表产物，别手改**（`Utils.py outputDependRes()` 整文件重写），手插只限本地临时验证；真要临时插就按 **ordinal** 插（2026-09-23 实测主工作区 9702 行 ordinal 有序、0 逆序，「无序集合、追加即可」不成立）；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + 当日实测；详见 skill `x3-dk-register` references/conflicts.md #6

本文上方讲 `Path_*.asset` 要按 **OrdinalIgnoreCase**(`str.lower()`) 排（Unity 编辑器反序列化要求），
**但第三处的 `tableResInfo.txt` 不是这个序**——它是**纯 ordinal**（码点序，大写全排在小写前）：
```
DK_2026 / DK_ActvNewQueue_Hud / DK_Actv_Fireworks ... DK_wine910 / DK_wood
实测: ls == sorted(ls) → True(ordinal 有序) ; ls == sorted(ls, key=str.lower) → False
```
- 🪤 **踩法**：给它按 `str.lower()` 重排后落盘 ⇒ `git diff --numstat` 报 **3738 增 / 3736 删**＝整个文件被洗一遍，
  等于动了所有人的行（合并冲突炸弹）。
- ✅ **正解＝按它自己的 ordinal 序纯插入**：`assert body == sorted(body)` 先确认序，再 `bisect.insort(body, dk)`，
  落盘后 diff 应为**纯增 N 行、零删除**（本次 2 增 0 删）。
- ⇒ **同一批 DK 注册里，两个文件用两种排序**：`Path_*.asset` 用 `key=str.lower`，`tableResInfo.txt` 用默认 ordinal。别混。

## ✅ 2 张 DK 一次落地的完整可复现姿势（2026-08-10 限时抢购实测 PASS）
脚本一把做完并自校验（拷图+meta → 三处注册 → 终检），要点：
1. **meta 抄同目录现成 sprite 的 .meta**（保住 Sprite(2D and UI)/压缩等导入设置），只把 `guid:` 和 `spriteID:` 换成新 `uuid4().hex`——**别抄 guid**（会与源文件撞）。
2. `Path_*.asset`：动前先断言现有 `keys[] == values[].key`（不平行就先修别动）；写后复验三条——平行、`==sorted(key=str.lower)`、条目数 = 原 + 新。本次 1357→1359。
3. `Display_*.asset` 是 list，**末尾追加**即可（`key`(无 DK_ 前缀)/`type`/`desc`/`guid`(指资源 meta)/`exportCode: 0`）。
4. `tableResInfo.txt` 按上一节 ordinal 插入。
5. **不提交 `PathAssetList.asset`**（`displayKeyTotal` 是全局字段，工作区有别人 Path_* 在途改动时提交＝替他拍板）。
6. 终检＝三处各 grep 一次，每个 DK 必须 `Display=1 Path=1 tableResInfo=1`。
7. 运行时验证（`ToDisplayKeyAssetPath`）要 Unity 在线；**桥报 `WinError 10061` 只是 Editor 没开/在重导入，不阻塞提交**——文件层三处注册过了就能提。

## `objPath` 可以是**目录**，拿它当文件判存在会假阳性（2026-08-24 周年庆实踩）

`Path_Role.asset` 这类走**目录式查找**：`objPath` 填的是目录（如 `Assets/Res/UI/Spirits/Role/Character`），
运行时再按 DK 名拼文件名。用 `os.path.exists(objPath)` 去判 = 报"文件缺失"的**假阳性**。
实例：`DK_Img_C_H_43_Skin02`（鎏金纪年·凌霜头像）被误报成缺件，
真图在 `Role/Character Portraits/Img_C_H_43_Skin02.png` —— **实际目录名带空格，跟 objPath 写的还不一样**。
⇒ 判目录型 objPath 时要**按 DK 名去该目录及其兄弟目录里找同名 png**，别直接判 objPath 本身。
工具已处理：`KB\方法论\tools\x3_item_resource_audit.py`。

## 头衔（PlayerTitle）是**两张图两个规格**，别只换一张

| 用途 | 表/列 | 规格 | 例 |
|---|---|---|---|
| 头衔**框本体** | `PlayerTitle` 表 col2 | **752×192** RGBA 透明底 | `Activity/circus_icon_title.png` / `deepsea_icon_title.png` / `nest_icon_title.png` |
| 头衔**道具图标** | `Item` 表 `DK_Icon`(col20)，UseEffect=18 那条 | **256×256** RGBA 透明底 | `ItemIcons/icon_global_circustitle.png` |
换皮时只出 256 那张 = 界面里头衔框还是源节日的（周年案差点漏）。
752×192 那张的构图固定：横向铭牌 + 两端鎏金卷叶对称外张 + **顶部正中主题徽饰**（略出上边界）
+ **底部正中菱形宝石** + 中间大片**平整干净内板**（要压头衔文字，内板中央不能有主体/强对比图案）。

## 换皮收口必须**人眼平铺看一遍小图标**，脚本全绿不代表图对

脚本能查"DK 注册没有 / 文件在不在 / 是不是 LFS 指针 / 路径里有没有源节日关键词"，
**查不出「图片内容错但规格和路径都正常」**。
实例（⚠️2026-09-09 更正：原先这条把因果写反了）：卡84 **就是**马戏「鎏金魅影」，
小图标 `icon_card_image_84.png`（86KB，紫发金衣魔术师）**一直是对的**；
错的是**大卡面** `img_card_image_84.png` —— 被周年 Frost 素材 `frost_t2_face1.png` 误拷覆盖成了
「月下定心」的月夜露台图（字节相同，见 [[reference_x3_cosmetic_attribute_chains]]，已由 MR !2101-!2104 回滚修复）。
教训不变且更强：**大图和小图是两套文件、两个 DK，"小图对"不能推出"大图对"，必须两边都开图看**。
⇒ 收口 SOP：把本节日所有道具小图标 **横向拼成一张图目视**（`x3_card_item_icon_derive.py` 会顺手输出对比预览）。

## ★★ 判 `Path_*.asset` 「key 乱序」必须**忽略大小写**（2026-08-25 血泪，差点报成事故）

上面「SerializableSortedDictionary 乱序会让编辑器丢弃后续条目」那条是真的，但**验证方式极易出假阳性**：
直接用 Python `<` 或 shell `sort` 做**大小写敏感**比较，会把纯大小写差异全报成乱序：

| 被误报的相邻对 | 为什么假 |
|---|---|
| `DK_anniversary_wine` > `DK_AstrologyGacha_icon_Star` | 小写 `n`(110) > 大写 `A`(65) |
| `DK_icon_flagship_2` > `DK_icon_Flagship_speed_up` | 小写 `f` > 大写 `F` |
| `DK_icon_global_anniversary_trophy` > `DK_icon_global_Armor_dragon_f` | 同上 |

`Path_Item.asset` 里这样的假阳性 **51 处**；**忽略大小写后真乱序只剩 3 处**（下标 290/523/589）。
⇒ 文件实际是**按不区分大小写排序**的。
🔴 我第一次就拿 51 这个数当"既存严重问题"报给了用户，下一条才纠正。**判据一律 `.lower()` 比较。**

**还要报的第二个数**：新插的 key 在**第一处真乱序之前**才安全（在之后 = 编辑器侧照样被丢弃）。
所以校验要同时输出「第一处真乱序的下标」和「新 key 的下标」两个数，只说"平行 ✅"是不够的。

### 已固化成工具，别再手写
`KB\方法论\tools\x3_dk_register.py` —— 图落仓 + 造 .meta + Display/Path 两处写 + 全部校验：
```
python x3_dk_register.py --ns Item --add DK_icon_card_image_90=<png> \
       --anchor DK_icon_card_image_90=DK_icon_card_image_89
python x3_dk_register.py --ns Item --repoint DK_icon_card_image_87=<png>
python x3_dk_register.py --ns Item --verify-only
```
四条铁律（Display 是真源 / 按排序位插不能末尾追加 / keys-values 同锚 / 判乱序忽略大小写）全部编码成断言。
> ⚠️ 2026-09-23 已修正：仓内权威判定 Path 反序列化**只按下标 zip**，末尾对齐追加不会让编辑器丢条目（下次 Save 自动重排）；真不变式只有 `keys[i]==values[i].key`（`check_dk_integrity.py` 维度 B 验）。落手仍用工具 `--anchor` 插同族区段（diff 好审、工具强制要求），但「末尾追加会丢」不再是理由；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md`；详见 skill `x3-dk-register` references/conflicts.md #2
查询侧仍用 `x3_dk_registry_check.py`（两者配对）。

### 小坑：`git commit -- <路径>` 对**未跟踪**文件无效
路径限定提交只认已跟踪或已 staged 的路径，新文件直接报
`error: pathspec '...' did not match any file(s) known to git`。
⇒ 新增的 png/.meta 要**先 `git add`**，再用路径限定 commit（这样既提上了新文件，又不会卷入别人的脏文件）。

## 🔴🔴 新 DK 不显示的**第一嫌疑不是 AB 包，是 `Save And Generate Code` 没跑**（2026-08-25 周年福箱实证，本文最贵一条）
> ⚠️ 2026-09-23 已修正：`Save And Generate Code` **不是必做硬闸门**——默认手工编辑 Display+Path 两处写齐即可，不轻易点；Save 以 Display 为唯一真源重建 Path、会清孤儿，点前必跑 `--pre-save`（孤儿 + `check_display_guid.py`）；Editor 开着时 pull/手工写盘过的 DK 不许 Save；裁定依据=`C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md` + workflow_x3_dk_registration 09-07/09-18 段；详见 skill `x3-dk-register` references/conflicts.md #1 #4（本节「白名单闸门」机制本身以仓内为准：Editor Play 时开）

上文「客户端读旧 AB 包」那条是真的，但**它不是第一嫌疑**。真正天天踩的是这个：

`DisplayKeyExtension.ToDisplayKeyAssetPath()` 开头有个**编辑器专用白名单闸门**
（`client/Assets/Scripts/DisplayKey/DisplayKeyExtension.cs:239`）：
```csharp
#if UNITY_EDITOR
if (sValidDisplayKeys != null && !sValidDisplayKeys.Contains(displayKey)) {
    D.I?.ErrorFormat("displayKey '{0}' 未被配置表使用或导出到代码!", displayKey);
    return string.Empty;
}
#endif
```
`sValidDisplayKeys` 由 `OpenDisplayKeyValidation()` 开、`CloseDisplayKeyValidation()` 关、`MarkDisplayKeyAsValid()` 填。
**没「导出到代码」的 DK 一律返回空串。**

### 🪤 症状极具迷惑性：不是白图，是**显示成别的活动的图**
查不到 → 返回 `""` → UI 组件**沿用上一次加载的 sprite**。
周年福箱实测：箱体显示成**异国美酒的木酒桶**、背景是**中式夜景**，
让人误判成「DK 映射错位」「keys/values 下标错乱」，往 `Path_*.asset` 的排序/平行性上死磕（我磕了两轮）。

### ✅ 三步定性（别猜，直接问运行中的客户端）
`DebugUtils` 桥 + `TFW.DisplayKeyExtension.ToDisplayKeyAssetPath` 是**静态扩展方法**，可直接 invoke：
```bash
cd /c/x3-project/client
python "../.claude/skills/DebugUtils/scripts/client.py" invoke \
  --type "TFW.DisplayKeyExtension" --member "ToDisplayKeyAssetPath" --kind call \
  --args "DK_xxx" --arg-types "System.String"
```
1. **新 DK 返回 `""`、老 DK 返回正常路径** ⇒ 闸门问题，不是文件问题
2. **测别人同批新增的 DK**（如块B 的 `anniv_hud_icon`）——若它插入位置与你不同却**一起返回 ""**，
   就排除了排序/下标一切嫌疑（这一步是决定性的，能省掉两轮无效排查）
3. `CloseDisplayKeyValidation()` 关闸后立刻重解析：路径正常 ⇒ 诊断闭环
   ⚠️ 这只是**诊断手段**，只在当前 Play 会话有效，退出即失效，**不能当交付**

### 正解
Unity DisplayKey 面板 **先 `LoadFromDisk` → 再 `Save And Generate Code`**。
⇒ `Save And Generate Code` **不是可选收尾，是硬闸门**，跟「写 Display 真源」并列必做。
附带好处：它以 `Display_*.asset` 为真源**重新生成** `Path_*.asset`，所以你手写时的排序问题会被 Unity 自己整平。

### 由此修正上文「有序字典截断」那条的定位
`Path_Activity.asset` 忽略大小写有 6 处既存乱序、第一处在下标 195，
而其后 1400 个 DK（含现役世界杯那批 1477+）**全部正常工作** ⇒
「一道乱序杀死后面全部」**不成立**。排序仍要守（手写时插到排序位、keys/values 同锚），
但**排查「新 DK 不显示」时它应排在闸门之后**。
🔴 我在这上面两次判错：先用**大小写敏感**比较得出 51 处乱序、当成事故上报；
纠正后又反过来轻视了这条机制。**判乱序一律 `.lower()`，且只报事实不下判决。**

## 🔴🔴🔴 排查「新 DK 不显示」的**第一步**：查 `tableResInfo.txt`（2026-08-25 周年福箱，绕了三轮才找到）

上面那条「`Save And Generate Code` 是硬闸门」**方向对但目标错了**。真正的白名单来源是：

**`client/Assets/Editor/Config/tableResInfo.txt`** —— **导表生成**的「配置表引用了哪些 DK」清单。
`DisplayKeyExtension.ToDisplayKeyAssetPath`（`DisplayKeyExtension.cs:239`）拿它当白名单，
**名单里没有的 DK 一律 `return string.Empty`**，并记 error「未被配置表使用或**导出到代码**」。

### ★根因：本地链路少跑一个搬运脚本
导表**早就把新名单生成好了** —— 在 `Tools/table_exporter/tableResInfo.txt`（gdconfig 仓内）。
但它**不会自动进客户端**：
```
python Tools/table_exporter/copy_numeric_files.py      # CLIENT_PATH 环境变量或 local.json 指客户端
```
这个脚本搬 8 个 C# 生成文件 + **`tableResInfo.txt`**（对应 `tableprotogen/Program.cs:CopyNumericFiles`；
本地链路走 `--only_gen` 不触发那条路径，所以必须手跑）。
**jolt/Jenkins 导表会自动做这一步，本地导表不会** ⇒ 只在本地验的人必踩。

### 🪤 三个迷惑点（我全踩了）
1. **症状不是白图，是「显示成别的活动的图」**：查不到 → 返回空 → UI 组件**沿用上一次加载的 sprite**。
   周年福箱显示成**异国美酒的木酒桶 + 中式夜景**，把人往「DK 映射错位 / keys-values 下标错乱」带。
2. **Edit 模式测是假绿灯**：Edit 下 `sValidDisplayKeys` 为 null、闸门不激活，DK 解析正常；
   **一进 Play 闸门激活立刻打回空**。⇒ **判据必须在 Play 模式下测**。
3. **别人的新 DK 能显示、你的不能**，不代表你插错位置 —— 而是对方跑过 jolt 导表（名单里有他的）。

### ✅ 三步定位（照顺序，别跳）
```bash
# ① 客户端名单里有没有你的 DK —— 没有就到此为止，别再翻 Path/Display/排序
grep -c "你的DK名去掉DK_前缀" client/Assets/Editor/Config/tableResInfo.txt
# ② gdconfig 侧新名单有没有生成（有=只是没搬）
grep -c "同上" <gdconfig>/Tools/table_exporter/tableResInfo.txt
# ③ 搬运
CLIENT_PATH=C:/x3-project/client python Tools/table_exporter/copy_numeric_files.py
```
搬完在 **Play 模式**下用桥复验：
```bash
python "../.claude/skills/DebugUtils/scripts/client.py" invoke \
  --type "TFW.DisplayKeyExtension" --member "ToDisplayKeyAssetPath" \
  --kind call --args "DK_xxx" --arg-types "System.String"
```

### 提交时的注意
`copy_numeric_files.py` 会同时触碰 8 个 C# 生成文件（`FunctionType.cs`/`TaskType.cs`/`NumericType.cs`…）。
实测它们**内容零差异、只是行尾变 CRLF**（`git status` 认脏但 `git diff` 无内容）。
⇒ **只提 `tableResInfo.txt`**，别把无意义的行尾变更推上去。
⚠️ 但若它们**真有内容差异**，说明你的配置分支与目标分支不同步 —— 那时别硬推，先对齐基线，
   否则会把别人的生成码倒退回去。

### 排查链最终顺序（推翻上面两条的排序）
1. **`tableResInfo.txt` 里有没有** ← 本条，最常见
2. `Display_*.asset`（真源）+ `Path_*.asset`（运行时）两处都写了没
3. png + .meta 在树上、objPath 指向的文件真实存在
4. 已 commit/push
5. 以上全对 → 才是「客户端读旧 AB 包，需重打 AB」

---

## ★ DK 三层体检：一条命令查完（2026-08-26 固化）

工具：`C:\ADHD_agent\KB\方法论\tools\x3_dk_audit.py`
```
python x3_dk_audit.py --grep anniv --only-bad      # 按关键词扫配置表里出现的 DK
python x3_dk_audit.py --keys DK_a DK_b            # 指定若干
```
一次输出「图 / 注册 / 白名单」三层状态。**「界面显示成别的活动的图」先跑它**，别逐个 grep。

### 三层各自住哪（X3）
| 层 | 位置 |
|---|---|
| 图文件 | `client/Assets/Res/UI/Spirits/**/*.png` |
| 注册 | `client/Assets/Editor/Config/DisplayKey/Display_*.asset` |
| 白名单 | `client/Assets/Editor/Config/tableResInfo.txt`（导表产物） |

### 🪤 两个把我坑过的前缀/路径陷阱（工具已固化，手查时当心）
1. **X3 的 DK 目录是 `Assets/Editor/Config/DisplayKey/`**，不是 X2 的 `Assets/P2/Editor/DisplayKey/`
   （X2 那条写在 CLAUDE.md 里，很容易顺手拿来用）。**用错路径 grep 全空 ⇒ 会得出「全部未注册」的假结论**——我真的报过一次。
2. **`Display_*.asset` 里的 key 不带 `DK_` 前缀**，而配置表里带。拿带前缀的串比对不带前缀的库 ⇒ 同样全 miss。

### ★ 填一个不存在的 DK **比留空更糟**
留空 ⇒ 客户端走内置默认图；填不存在的 DK ⇒ 解析成空 ⇒ **控件沿用上一次加载的贴图**（串成别的活动的图，不是白图）。
克隆配置时如果**克隆源那一列是空的，就保持空**，别自作主张编一个 DK 名。

### ★ `x3_dk_register.py` 的落地目录**默认写死 ItemIcons**，必须显式传 `--objdir`
它不看 `--ns`。一次没传 ⇒ 13 张（含 540×960 / 1080×1920 的大背景）全落进 `ItemIcons`。
objPath 自洽、不白图，但**目录有含义**：`ActivityImg_Download` 带 `_Download` = **按需下载包**，
大背景塞进 `ItemIcons` 会被算进**基础包**白撑首包。目标目录一律取「现役同类件住哪」。

### ★ Path_*.asset 的插入位置：跟「最近那批新增 DK 的区段」，不按全局排序位
`Path_Activity.asset` 的 1600+ 个 key **不是全局有序**：各批次是追加上去的
（例：WC 那批 1571-1585、周年那批 1586-1610，**区段内部有序**）。
按全局排序算会把新件塞到几十号位，和兄弟件分家。⇒ 锚点取**同区段内的邻居**。
例外：兄弟件本来就在有序区的（如 `icon_actv_star_rally`、`voyage_anniversary_bg_*`），就跟兄弟走。
链式锚点（后一个的锚是前一个新增件）必须**按 key 升序逐个调用**，工具每次只读一遍文件。

## 🔴 `tableResInfo.txt` 是**导表整文件重生成的产物**——手工插行白费（2026-09-18 复核确认）

`gdconfig/Tools/table_exporter/Utils.py: outputDependRes()` 用 `open(path,"w")` **整文件重写**，
内容 = 所有「第 4 行中文注释里含 `DK_`」的列的**全部取值**
（判据在 `export_types/FieldDef.py:60  self.isRes = comment.find("DK_") >= 0`）。
`Assets/Editor/X3RoleBuilder/X3RoleBuilder.cs:251-262` 也明写了这点。
2026-08-07 用 `DK_Role_Lampkeeper` 实证过：手插的行下一次导表就没了。

⇒ **正解 = 把 DK 填进某张配置表的 isRes 列，然后导表**，不要手改这个文件。
⇒ 推论：**纯代码引用、没有任何配置表列指向它的 DK，永远进不了白名单**
（症状=显示成上一张图）。这类 DK 必须找一列配置表挂上去。

## 🪤 命名空间别按「它是什么」猜，按「兄弟件住哪」查（2026-09-18 挖孔实证）

同一个活动的资源**会跨命名空间**：挖孔的**格子/铲子/币等界面内资源**在 **`Path_Other.asset`**
（`DK_img_Activity_digkey_icon_shovel` / `_icon_coin` / `_cell_normal` / `_cell_tip` /
`_cell_premium` / `_cell_block` → `Spirits/ActvDigKeys/`），
而**活动入口/HUD 图标**在 `Path_Activity.asset`。名字都以 `DK_img_Activity_digkey_` 开头，
**前缀完全骗不到命名空间**。我按名字猜成 Activity 查了一圈，`Path_Activity` 里 digkey 命中数 = 0。

⇒ 判法：**对所有 `Path_*.asset` 一起 grep 关键词并统计命中数**，别只查你以为的那个。
   `grep -c <关键词> Path_*.asset` 一把看出住哪。
⇒ 注册新件时同理：`--ns` 取**同族现役件实际所在的那个 ns**，不取名字看着像的。

## ★ 白名单不是导表跑完就有 —— 必须单独跑 `copy_numeric_files.py`（2026-08-26 实测）
`ExportTable.py` 跑完（`protoc 编译成功` / `localization bytes` / `MD5` 三标记齐）**新 DK 仍不在白名单**。
白名单是**导表目录里的产物**，要靠 `copy_numeric_files.py` 单独搬到客户端：
```
cd <gdconfig>/Tools/table_exporter
CLIENT_PATH="C:/x3-project/client" python copy_numeric_files.py
```
🪤 **不传 `CLIENT_PATH` 会静默什么都不做**，只打一行 `client_path 无效: ''` 然后正常退出。
（它优先读环境变量 `CLIENT_PATH`，其次同目录 `local.json`。）
搬完必须逐个 `grep -c "^DK_..." Assets/Editor/Config/tableResInfo.txt` 反查，别信"跑过了"。

## ★ 「HUD 上名字空白」= i18n 缺 key，不是配置没填
`ActvGroup.tsv` 的 c2 入口名称填了中文也没用 —— **运行时读 i18n bytes，不读 tsv 中文列**
（`CfgProtoTextEx.cs:150` 走 `TXT_ActvGroup_MainEntranceName_{ID}`）。
i18n 里没这条 key ⇒ HUD 图标下面就是空的。
排查一条命令：`grep TXT_ActvGroup_MainEntranceName_<组ID> tsv/i18n/Text__Text.tsv`。
（2026-08-26 实测：组 148 周年狂欢缺、组 146 尼罗航行也缺；147/144/145 都有。）

## 🪤 HUD 图标「串成别的活动的图」也可能只是 **HUD 挤爆**
主城 HUD 挂了 17+ 个活动时，后面的组会被挤出可视区，看着像"图不对/没显示"。
测试环境用 GM 同时开了多个节日就会这样 —— **先数一下 HUD 上有几个，再怀疑资源层**。
清理：`GMRemoveServerActivityByCfgId(cfgId)`（`ActivityMeta.Gm.cs:20`，**player-scope**，
`!gm @<playerId> ...`，要求该玩家**在线**；没有在线玩家时这条路走不通）。

## 🪤 `tableResInfo.txt` 里的 DK **带 `DK_` 前缀**（与 Display_*.asset 相反）
同一天连踩两次的前缀坑，两个文件的约定正好相反：
| 文件 | key 形态 |
|---|---|
| `Display_*.asset` / `Path_*.asset` 的 `- key:` | **不带** `DK_`（Path 的 `- DK_xxx` 列表带） |
| `tableResInfo.txt` | **带** `DK_` |
⇒ 写查询脚本时拿"去了前缀的名字"去查白名单会**全 miss**，得出「白名单全缺」的假报警。
`x3_dk_audit.py` 已处理好，**手写临时脚本前先想一下这条**，或者直接用那个工具。

## ☠ `ActvOnline.ActvImg`(DK_活动背景图) **不是每个活动界面都会用**（2026-08-31）
唯一应用点 = `UIHelper.Activity.cs:247` —— 只有调用方给 `SetActivityBaseInfo(..., bgImage: xxx)`
**显式传了 TFWImage** 才会 `SetImageWithDisplayKey`；`bgImage` 默认 `null`，不传就整段跳过。
⇒ **「这个活动界面的底图是哪张」不能只看表里 ActvImg**，要去看该界面自己的 `SetActivityBaseInfo` 调用有没有传 bgImage；
没传的话背景来自 prefab 里写死的 sprite（直接 GUID，不走 DK，prefab 里 grep `DK_` 是搜不到的）。
- 实例：弹珠 `UIActvMarble.cs:76` 只传了 `time/ruleInfo/goGiftEntry/shopBtn`，没传 bgImage
  ⇒ AO 101030 上挂着的 `DK_img_Activity_circus_monopoly_bg`（马戏残留）**根本不会显示**，是死配置。
  已清空（留空优于填错图，同 ChainPack 711/712/713 的处理）。
- ⇒ 换皮巡检时报「XX界面还是上个节日的底图」之前，先确认这列到底生不生效，否则会报出一条查不到现象的假问题。
  真要判界面上那张图，走实机截图或反查 prefab 的 sprite GUID。
- ★**「清空 DK 列会不会黑屏」的通用判法**（2026-08-31 用于驳 gdconfig MR!480 的 AI 审查误报）：
  ①查该列在客户端**有没有消费点**（`grep <字段名> --include=*.cs`，排除 CfgProtos 生成代码与注释；
  ActvImg 全仓只有 `UIHelper.Activity.cs:247` 一处）；
  ②看消费点的守卫 —— `!string.IsNullOrEmpty(...)` 意味着**空值 = 整段跳过 = 保持 prefab 原图**，
  所以**空永远不会黑屏，会出问题的是填了错的/不存在的 DK**。风险方向别搞反。
  ③再看该界面 `Auto_<UI名>.cs` 有没有导出对应控件——没导出就是连赋值目标都没有（弹珠 `Auto_UIActvMarble.cs`
  只有 `Root/Main/BgUi/NumberBtn`、`Launchers`，`BgUi` 是容器不是 Image）。
  ⚠️ AI 审查常犯的横比错误 = 拿「同列其它行都非空」当证据，但那些行是**传了 bgImage 的界面**，不同类不可横比。

## 福箱（开箱）= `ActvCrafting`，ActvType **15** —— 别去 CollectionPayGacha 找（2026-09-08 走错一次）
「福箱 / 开箱」直觉上像抽奖，`client/Assets/Scripts/UI/CollectionPayGacha/` 那一坨（UIPayGachaMain /
UIPayGachaMultiShow / ActvPayGacha 表）**是另一个玩法**（X2 搬来的盲盒藏品），跟福箱无关。

**配置链**：`ActvOnline(ActvType=15).ContentID` → `ActvCrafting__ActvCrafting`
（列：Consume 消耗币 / Product 产物 / RewardGroup 概率池 / OtherRewardGroup 阶段奖 / ServerRank 本服榜 /
DK_箱子开关图 / **DK_LegendVideo + DK_SupremeVideo + SupremeSkinID**）
→ `ActvCraftingReward`(概率池) + `ActvCraftingOtherReward`(阶段奖)。
周年实例：**1518 = 凌霜 W1-W2（AO 101031）／ 1519 = 柳柳 W3-W4（AO 101032）**。

**客户端**：`UI/Actv/UIActvCrafting.cs` + 三个 partial（FlyItem / LogItem / BoxSlotItem）
+ **`UIActvCraftingFrostPreview.cs`**（文件名叫 Frost 是因为凌霜先做，柳柳后来才加进同一个文件，别被名字骗）。

### 预览区有**两个**可点元素，代码路径完全不同（报 BUG 时必须先问清是哪个）
| 元素 | handler | 行为 |
|---|---|---|
| 传说/至尊 切换页签 `AdvanceTab` | `OnPreviewAdvanceTabClick` | 只换 `mEffectDisplayRole.VideoDisplayKey`，**不跳界面** |
| 右下圆形「Set Preview」入口 `SetEntry` | `OnBtnSetEntryTrigger` → `UIHeroSupremeSetPop.Open(SupremeSkinID)` | **跳至尊套装弹窗** |

至尊套装弹窗三件碎片＝`CHeroSkin.AdvanceCost`（**纯配置，不查背包**）：
柳柳 101402 = `5301411|5301412|82013`／凌霜 104303 = `5304311|5304312|82012`。
`IsPartOwned` 按各件的 `UseEffect` 分派到 皮肤/头像框/头衔 三个系统查，**全程 null-safe 不抛异常**
⇒ 「没拥有皮肤」本身不会让弹窗打不开，查这类问题别先入为主往「拥有态」上想。

### ☠ grep UI 事件绑定时**不能排除 `/Gen/` 目录**
`UIActvCrafting` 的按钮绑定在**生成文件** `UI/Gen/Auto_UIActvCrafting.cs`
（`UIHelper.AddListener(Click, GameObject, "Root/.../SetEntry", OnBtnSetEntryTrigger, out mBtnSetEntry)`）。
2026-09-08 我 grep 时习惯性 `grep -v "/Gen/"`，于是判成「handler 定义了但从没绑」——**错误结论**。
X3 的 UI 节点绑定和事件绑定大多在 Auto_ 生成文件里，手写 partial 只放业务逻辑。

### 📌 x3-project 的 DK 注册表在这两处（不是 X2 的 `Assets/P2/Editor/DisplayKey/`）
`client/Assets/Editor/Config/DisplayKey/Display_*.asset`（Display 侧）
+ `client/Assets/Res/Config/DisplayKey/Path_*.asset`（Path 侧），两处都要写（见 [[workflow_x3_dk_registration]]）。

## ★sprite 要出图必须**三处**注册，漏图集=零报错空白（2026-09-08 实证）

平时只记「①图片入库 ②DK 注册（tableResInfo.txt + Display_*.asset **两处都写**）」，
但还有**第三处**：`.spriteatlas` 图集注册。三处缺一都不出图，且**图集这处漏了零报错**——
`Ctrl+T` 搜得到、DK 校验绿、路径也对，界面上就是空白，极难定位。

一张 sprite 在 `.spriteatlas` 里要出现在 **3 个块**：

| 块 | 行形态 |
|---|---|
| guid→fileID 映射 | `    - <guid>: 21300000` |
| packedSprites | `  - {fileID: 21300000, guid: <guid>, type: 3}` |
| 名字列表 | `  - <spriteName>` |

工具：`KB\方法论\tools\x3_spriteatlas_insert.py`（锚点唯一 + 防重复注册双断言，不需要 Unity/工作区）。

☠ **跨分支注册前必查资源在不在那条分支上**：本次 `img_ui_turntable_bg7_focus` 只在 dev_festival
（随聚焦光效功能过来），qa 上没有；照抄注册进 qa 的图集就是**悬空 GUID 引用**。判据：
`git ls-tree -r --name-only origin/<分支> -- <Spirits目录> | grep <文件名>.png`

### 🐛 至尊套装「预览」跳不进皮肤页（2026-09-08 修，MR x3-project !2042→df / !2043→qa）
**现象**：福箱 → 至尊套装弹窗 → 底部绿色「预览」→ 弹窗关了但不进换装视图。**未拥有该英雄时必现，凌霜/柳柳都中**。
**根因**：`UIHeroInfo.cs:146` 的门 `Data.showSkinView && !mIsShare && GetHeroData() != null`；
`GetHeroData()` = `HeroMeta.GetHeroWithCfgID()` 取的是**玩家已拥有的英雄实例**，没拥有＝null。
**改法**：`(GetHeroData() != null || Data.previewSkinCfgID > 0)` —— 只放行显式预览，酒馆皮肤入口不变。

☠ **这类「界面开了但内容不出」的判据**：先看**被守的方法自己支不支持**，别默认门是对的。
本例 `ShowChooseSkinView`(`hero?.cfgID ?? mViewHeroCfgID`) / `RefreshChooseSkinView`(`if (heroData != null)`)
/ `IsHeroSkinVisibleInList`(只看皮肤+ShowReq、不看英雄拥有) **整条链都按"可能没英雄"写的**，
界面还有 `mHaveHeroData` 标志专门表达这个态 ⇒ 门比它守的东西更严 = 门写错了。

☠ **三个预览按钮别搞混**（用户报"预览跳不过去"必须先问是哪个）：
① 福箱页 传说/至尊页签(`OnPreviewAdvanceTabClick`)＝只换视频不跳界面
② 福箱页 右下圆形 SetEntry(`OnBtnSetEntryTrigger`)＝跳至尊套装弹窗
③ **至尊套装弹窗底部绿色「预览」(`UIHeroSupremeSetPop.OnBtnPreviewTrigger`)＝跳英雄详情皮肤页** ← 本次的

## ✅ 换完 png 让 Editor 真显示新图：用 DebugUtils 桥两步搞定，不用手点（2026-09-08 纪念卡91 实证）

上文「改 PNG 后没生效＝客户端缓存」讲了要 reimport／重打图集，但没讲**怎么让 agent 自己做**。
`DebugUtils/scripts/client.py` 桥（不依赖 MCP，Unity 开着且非 Play 即可）：

```bash
cd /c/x3-project/client
# 1) 强制重导入这张 png
python "../.claude/skills/DebugUtils/scripts/client.py" invoke   --type UnityEditor.AssetDatabase --member ImportAsset --kind call   --args "Assets/Res/UI/Spirits/ItemIcons/xxx.png" "1"   --arg-types "System.String" "UnityEditor.ImportAssetOptions"      # 1=ForceUpdate
# 2) 重打图集（19=StandaloneWindows64，取自 EditorUserBuildSettings.activeBuildTarget）
python "../.claude/skills/DebugUtils/scripts/client.py" invoke --timeout 550   --type UnityEditor.U2D.SpriteAtlasUtility --member PackAllAtlases --kind call   --args "19" "false" --arg-types "UnityEditor.BuildTarget" "System.Boolean"
```

- **第 2 步能不能省，看 `EditorSettings.spritePackerMode`**（eval 一行读）：
  `4 = AlwaysOnAtlas` ⇒ **Editor 里也走图集，只 reimport 看到的还是旧图，必须重打**；
  `3 = BuildTimeOnlyAtlas` 才是只在出包时打、Editor 直读原 sprite。X3 实测＝**4**。
- ☠ **桥返回 `TimeoutError` ≠ 打包失败**：PackAllAtlases 打 43 个图集会超过桥默认等待上限，
  但 Unity 主线程还在跑。判据＝之后 `eval Application.isPlaying` 能秒回（Editor 已空闲）＝已跑完；
  **该调用幂等，带 `--timeout 550` 重跑一次拿确切 `ok:true` 即可**（本例第二次 11.2s 返回）。
- **重打图集不产生仓库改动**（产物在 `Library/`），`.spriteatlas` 文件本身不变，不用提交；
  同 GUID 换图内容也不用动 Display/Path/图集注册。
- 排查显示异常时**顺手横比 `.meta`**（`textureType` / `spriteMode` / `spritePivot` /
  `spritePixelsToUnits` / `spriteBorder`）与同族现役件是否一致——一致就能把「导入设置」这条排掉，
  锁定是图内容本身的问题。

## ✅ 配置改动要不要客户端资源包/DLC —— **不要**，走「同步配置」通道（2026-09-10 客户端程序口径，**本条已二次纠正**）

> 🔴🔴 **2026-10-23 线上实读推翻（X3NEW-3886）**：对**线上 gold 客户端**，配置是打进 DLC 的。iOS DLC 3914 的 main 清单（`https://24f6c3103e1090x3.cdn.a3games.com/dlc/ios/manifest/main/3914`，zip 里的 BundleDatas）里有 `x3.config.ab`，包含 `Assets/Res/Config/ProtoGen/*.bytes`；客户端 `CfgHelper.GetFileStream` 也是走 `ResourceMgr` 从 AB 读。⇒ 线上玩家要看到配置改动，必须出新 DLC，并且入口要指向它（gateway2/entrance 的 bundle_source）。玩家停在旧 DLC 就还是旧配置。下面「只用同步配置」的说法只对服务端，以及测试环境的客户端成立，**别再拿来回答「线上玩家什么时候能看到」**。

**结论（以客户端程序的口径为准）**：只改配置（tsv → 导表）时
> 「**只用同步配置，配置打表在 qa 分支就行**」

即：**改 tsv → 在目标分支跑 jolt 导表 → 同步配置**，玩家/测试端就拿到了，
**不需要出客户端资源包，也不需要整包**。i18n 文本同样走这条（本次 43 个 LC key 的修复就是 i18n）。

```
① 改 tsv + 合 MR
② jolt 导表（产出 ProtoGen/*.bytes 并回流 client 仓，robot 自动 commit+push）
③ 同步配置              ← 就到这，没有第四步
```

### ☠☠ 我在这条上**错了两次，方向相反**，两次都要引以为戒
| 轮次 | 我的说法 | 结果 |
|---|---|---|
| 第 1 次 | 「改 tsv 只要导表热更、不用 DLC」 | **其实是对的** |
| 第 2 次 | 用户问「客户端上面不是有打表的数据嘛」→ 我查 AB 收集规则后"纠正"成「配置 bytes 也打进 AB ⇒ 必须重出资源包，只做①②玩家端零变化」 | **过度纠正、方向反了**，还把错的写进了本文 |
| 第 3 次 | 用户问了客户端程序 → 回到第 1 次的结论 | 现在这版 |

**错在哪**：我看到
```csharp
private const string CONFIG_PATH = "Assets/Res/Config";
context.AddBundledFolder(CONFIG_PATH);   // 配置目录确实打进 AssetBundle
```
就推出「必须靠资源包更新」。**`AddBundledFolder` 只证明"包里有一份"，不等于"只能靠包更新"** ——
配置有独立的同步/热更通道，我压根没去找那条通道就下了结论。
同理那段「i18n 标的是 `INSTALL` 组 ⇒ 可能必须整包」也是同一个误推，**不成立**。

**教训（比结论本身更重要）**：
1. **被用户质疑 ≠ 我原来是错的**。那次质疑只说明"你没考虑打表数据在客户端"这个事实，
   而事实成立并不推出我的结论错——我却直接把结论翻了面。指出一个我漏看的事实时，
   要先问「这个事实是否真的推翻结论」，而不是条件反射式反转。
2. **"某资源在包里"和"该资源的更新通道"是两个独立问题**，看打包脚本只能回答前者。
   问后者要么找到那条通道的代码/流水线，要么**直接问负责的程序**——
   这类"发布链路怎么走"的问题，问人比读代码快且权威。
3. 涉及**发布/部署链路**的结论，写进 memory 前先跟客户端/运维确认一句，别只靠读代码推。

> ☠ 2026-10-17 第 4 次又错：万圣私密皮 IsHide 修复时我答「随 DLC 热更」，用户追问「到底是 DLC 还是热更」才翻到本节改口。**回答「这个改动怎么发到玩家手里」之前，先 grep 本节，别凭印象把配置说成 DLC。**

### 判据速查（已修正）
| 改了什么 | 需要什么 |
|---|---|
| tsv 数值/文案/白名单/BuyCount | ①②③（**导表 + 同步配置，无资源包**） |
| tsv 里的 i18n 文本 | 同上，**也不需要整包** |
| client 资源（png/prefab/spine/视频/DK 指向的文件） | 提 client 仓 MR + **资源包**（jolt 完全不碰，见本文上文） |
| 只在本地服/Editor 自测 | 拷 bytes + `ReloadGameServer`，**不代表已发布** |

### ⚠️ 仍然成立的那半：**Unity 里看着对 ≠ 分支上是对的**（2026-09-10 同日实证）
Unity 只认 `client/Assets/Res/Config/ProtoGen/` 里的**文件**，不看它来自哪个分支。
本地在某个 worktree 跑 `ExportTable.py`，产物落 `<worktree>/temp_dev/ProtoGen/`，
拷进 client 仓后就**盖住了分支版本**，`git status` 显示成一片 `M`。
实证：43 个 LC key 在 qa/dev_festival 都丢了、330 实机显示 key 原文，
但用户 Unity 里显示正常 —— 因为他那份 `cn.bytes`（md5 `e7c8c304f0f97d5c`）
与 `C:/X3/gdcfg-master/temp_dev/ProtoGen/i18n/cn.bytes` **字节完全相同**，
是从 **master 分支**导出来的，而 master 从没丢过那些 key。
⇒ **拿 Unity 验配置前先 `git status` 看那批 bytes 是不是 `M`**；是就先确认"这是从哪个 worktree/分支导的"，
否则是假绿灯。要复现分支上的问题：`git checkout -- client/Assets/Res/Config/ProtoGen/`。
