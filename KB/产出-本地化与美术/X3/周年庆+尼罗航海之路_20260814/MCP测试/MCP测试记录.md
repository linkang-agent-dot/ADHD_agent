# 周年庆 + 尼罗航海之路 MCP 测试记录

测试日期：2026-08-14；补测与尼罗扩展：2026-08-17

## 节日主分支与导表

- 配置仓 `dev_festival`：`3791a5e87eb6ff6c874b8b68426b3d578fbf6e56`（尼罗航海配套最终 merge；父提交 `c80e30b1` + `356c66d6`）
- 客户端仓 `dev_festival`：`107782c44688197c3abd3d48a2705d9b5c149cd7`（含尼罗配套 Jolt 回写与周年庆/尼罗运行时 DisplayKey 补丁）
- 两仓均采用 `--no-ff` 合并；配置仓双向丢行审计、严格单元格审计和完整导表均通过。
- Jenkins Jolt：基础航海版本 `#2731` SUCCESS；尼罗航海配套最终配置 `X3导配置 #2737` SUCCESS。

## Unity MCP 实测

MCP 在 Unity Play Mode 内读取节日主分支最终导出的 protobuf 与客户端资源，并使用项目生成的配置类完成解析。

### 配置链

| 活动 | Content | 背景 | 岛组 | 纪念卡 |
|---|---:|---|---:|---:|
| 周年·赛米拉 | 2805 | `DK_img_Activity_voyage_anniversary_bg_samira` | 5 | 85 |
| 周年·凌霜 | 2806 | `DK_img_Activity_voyage_anniversary_bg_frost` | 5 | 84 |
| 周年·柳柳 | 2807 | `DK_img_Activity_voyage_anniversary_bg_liuliu` | 5 | 87 |
| 尼罗 | 2808 | `DK_img_Activity_voyage_nile_bg` | 6 | 0（入口隐藏） |

- 岛配置：周年 `24/24`、尼罗 `24/24`。
- 事件配置：周年 `48/48`、尼罗 `48/48`。
- 主题 DisplayKey：`5/5` 均可解析。
- 14 张最终 PNG 均由 Unity 解码成功；4 张背景均为 `540×960`。
- 10 张岛图均为 `184×224` 且透明通道有效。
- 资源映射 `14/14`，GUID 唯一性 `14/14`。

### 卡片预览实际拉起

- 赛米拉 85：`UI.MemorialCardPreviewUI.Show()` 成功，窗口 `active=True / focus=True`。
- 凌霜 84：实际预览成功，读取 `frost_t2_face1` 与对应动态视频。
- 柳柳 87：实际预览成功，读取 `liuliu_t2_face1` 与对应动态视频。
- 尼罗：`MemorialCardPreviewID=0`，验证入口保持隐藏。

截图：

- [赛米拉预览](memorial_preview_85_samira.png)
- [凌霜预览](memorial_preview_84_frost.png)
- [柳柳预览](memorial_preview_87_liuliu.png)

## 测试边界

当前已登录的 Unity 主实例不是节日主分支，不能安全切换并覆盖用户在途工作。因此本轮没有在该实例里实际打开四个 `UIActvVoyage` 活动面板；测试采用“在 Unity 运行时读取节日主分支最终 bytes/资源 + 实际拉起三张纪念卡预览”的方式完成。

四套背景、两套岛与配置引用链已在 Unity 进程内通过，三张周年卡预览已真实显示；尚未覆盖的仅是四个活动面板的整屏实机截图。测试结束后已 Reload 主实例原配置并关闭预览窗口，没有把节日配置写入当前工程。

## 2026-08-17 尼罗活动扩展

### 活动组与排期纠正

2026-08-17 用户确认：原活动组 `132` 的商店 `101334`、拼图 `101825`、BP `102234` 属于尼罗转盘链路，不是航海大富翁配套。此前“无需新建”的结论作废，三条旧配置保持原样。

新建的尼罗航海四件套：

| 模块 | AO / Content | 独立数值ID | 顶栏货币 | 开启方式 |
|---|---|---|---|---|
| 航海主活动 | `102808 / 2808` | 岛组 `6` | `1057|1202` | iGame 部署主活动 |
| 珍宝集市 | `101345 / 1345` | 12 行 SKU | `1057|1202` | Schedule `10009` 同窗拉起 |
| 秘境拼图 | `101831 / 1831` | 奖励组 `1102`，奖励包 `603705/603706` | `1057|1202` | Schedule `10010` 同窗拉起 |
| 航海通行证 | `102256 / 2255` | BP 组 `153`，Pack `130053/130054`，60 个 RewardID | `1057|1202` | Schedule `10011` 同窗拉起 |

- 四个活动统一归新 Hub `145`；旧转盘 Hub `132` 仍只承载 `1128|1129` 经济链。
- 三条 `ActvGroupSchedule` 均为 `MainActvID=102808 / StartTime=0 / DurationType=2`，继承主活动圈服和结束时间。
- 商店独立投放尼罗皮肤 `5303701` 与纪念卡 `180076`；没有残留马戏门票、马戏卡或深海卡。
- BP 门槛复制马戏巡游已重算的 20 级×3000 版本，奖励包全部克隆到 `40391xx/40392xx/40393xx`，没有引用共享 BP 奖励块。
- 本地专用反查：`VERIFY_OK ... store=12 puzzle=11 BP=20levels/60RewardIDs schedule=3 wheel_suite_untouched`。
- 16 语定向泄漏审计：`0 block`；完整 `ExportTable.py` exit 0，生成数据已包含 Hub `145`、四个 AO 与 Schedule `10009-10011`。

### 尼罗罗盘

- 新盘体：`316×370` RGBA，严格六分区；透明像素 49.5%。
- 新指针：`56×88` RGBA，金色 + 青金石；透明像素 60.9%。
- DisplayKey：`DK_img_Activity_voyage_nile_compass_body`、`DK_img_Activity_voyage_nile_compass_pointer`。
- 客户端仅在 `ContentID=2808` 时换成尼罗罗盘；切回其他航海内容时恢复预制体原盘体和指针。
- 预制体路径反查通过：`Root/Animation/Middle/Compass/1/Background`、`Root/Animation/Middle/Compass/1/Arrow/Arrow`。
- PNG 尺寸、Alpha、TextureImporter、GUID→DisplayKey 引用链均通过静态验收；GUID 各只有“自身 meta + DisplayKey”两处有效引用。
- 客户端 feature 提交：`127fac79c8e5cdfa4c45ec7a8b77424098c047ac`；`--no-ff` 合入并推送 `dev_festival`：`1c99f937fd99abf6cc66ed947c869eb678ca8511`，远端 SHA 已核对一致。

### 运行态补测边界

- 当前主 Unity（PID 116552）长期运行且已有 999+ 条与本改动无关的编译错误；Unity MCP 6400 和项目 EditorDebugMCP 21891 虽由该进程监听，但新连接均无法被 accept。
- 为避免切分支或覆盖用户在途工程，另建隔离 Editor；授权和图形环境启动成功，但干净 Library 在 UPM 冷启动阶段无法解析企业/本地包，报 `The "path" argument must be of type string. Received undefined`，因此未生成四个 `UIActvVoyage` 整屏截图。
- 本轮没有把静态资源检查冒充运行态开窗。已通过项仍是：节日最终 bytes/资源的 Unity MCP 解析、14/14 主题资源映射、三张纪念卡真实预览，以及本次尼罗罗盘的代码/资源引用链；未通过项仍仅为四套航海整屏开窗截图。
- 所有隔离工程与日志均保留，没有自行删除；其中约 2.3GB PackageCache/Library 位于 `E:\CodexTempKeep\`，便于后续环境恢复后继续补测。

## 2026-08-17 二次运行态补测（尼罗航海配套）

### 运行环境

- Unity `2022.3.61f1c1`，PID `211344`，EditorDebugMCP HTTP `21891`。
- Play Mode 登录成功，`Logic.G.PlayerID=28297`。
- 当前 Unity 工作区分支为 `codex/memorial-card-config-driven-20260813`，存在大量用户在途修改；未切分支、未覆盖本地 ProtoGen、未清理任何文件。

### Unity MCP 只读解析结果

MCP 在 Unity 进程中动态加载临时只读校验器，并使用当前项目已编译的 `GameCommon.Cfg` 与 `TFW.Google.Protobuf` 类型，直接解析 Jolt #2737 对应 `temp_dev/ProtoGen`。返回：

```text
VERIFY_OK;
NEW=102808(group=145,content=2808,top=1057|1202),
    101345(group=145,content=1345,top=1057|1202),
    101831(group=145,content=1831,top=1057|1202),
    102256(group=145,content=2255,top=1057|1202);
OLD=101334(group=132,content=1334,top=1128|1129),
    101825(group=132,content=1825,top=1128|1129),
    102234(group=132,content=2234,top=1128|1129);
SCHEDULE=10009->102808/start=0/duration=2,
         10010->102808/start=0/duration=2,
         10011->102808/start=0/duration=2;
STORE=content1345/rows=12/needItem=1202;
PUZZLE=content1831/rewardGroup=1102/taskGroup=110;
BP=content2255/rewardGroup=153/packs=130053|130054
```

这证明最终导出字节能被 Unity 项目的真实运行时配置类完整解析，且新航海配套与旧转盘套件没有串组或串货币。

### 尚未通过的真实入口项

- 当前 Unity 内存仍是旧 ProtoGen：`CActvOnline.ContainsKey(102808)=false`，而旧转盘 `101334=true`。
- 当前玩家真实活动实例：`102808=0, 101345=0, 101831=0, 102256=0`。
- 因此本次不能实际调用 `OpenActivityPanel` 打开四个新界面；这项仍需在已部署 Jolt #2737 配置的测试服/客户端上补测。这里仅声明“Unity 运行时可解析最终 bytes”，不声明“真实活动入口已打开”。

### 数值验收备注

- 配置链、引用完整性、主题隔离与旧套件保护通过。
- BP `20×3000=60000`、两档 `$9.99/$19.99` 均沿用已校正参考；由于缺少本期活动时长和独立策划案，满级可达性、价位意图和最终大奖定位仍需人工确认。

## 2026-08-17 三次运行态补测（真实入口 + DK 缺陷修复）

### 服务端真实实例与 Schedule 联动

- 客户端与本地 GameServer 均以内存热载入方式读取节日主分支最终 bytes，没有覆盖当前用户脏工作区文件。
- `GMAddServerActivityByCfgId 102808 10080` 返回 `errCode=0`，主实例为 `7674932548159406080`。
- `ActvGroupSchedule 10009-10011` 自动生成三项配套实例；没有手动补开子活动：
  - 商店 `101345` → `7674932548159406081`
  - 拼图 `101831` → `7674932548159406082`
  - BP `102256` → `7674932548159406083`
- Unity MCP 回读：`RUNTIME_INSTANCES;102808=1,101345=1,101831=1,102256=1`。

### 四个真实活动入口

四个实例均通过 `UI.UIHelper.OpenActivityPanel(activityId, false)` 拉起：

- [尼罗主航海（DK 修复前缺陷取证）](nile_voyage_main_before_dk_path_fix.png)
- [航海商店](nile_voyage_store_runtime.png)
- [航海拼图](nile_voyage_puzzle_runtime.png)
- [航海 BP](nile_voyage_bp_runtime.png)

实机确认：四个底栏标签属于同一航海组；商店读取独立 12 行 SKU，拼图为 5×5 尼罗主题，BP 为三轨 20 级航海通行证。运行帧率为 30 FPS。

### Console 隔离与根因

清空 Unity Console 后逐个入口重开：

- 拼图：`0` 条日志。
- BP：`0` 条日志。
- 主航海、商店：各 `25` 条，最后一条稳定为 `displayKey 'DK_img_Activity_voyage_nile_island_lucky' 未被配置表使用或导出到代码`。

根因链路：PNG 与 `Assets/Editor/Config/DisplayKey/Display_Activity.asset` 已存在，但运行时 `Assets/Res/Config/DisplayKey/Path_Activity.asset` 未同步生成；尼罗罗盘又是代码字符串引用，`tableResInfo.txt` 同样缺少两条罗盘 DK。于是最终 bytes 能引用新 DK，客户端运行时却只能回退旧背景/旧岛/默认罗盘。

### 修复与推送证据

- 补齐 16 条运行时路径：周年三背景、周年五岛、尼罗背景、尼罗五岛、尼罗盘体与指针。
- 两条罗盘 DK 补入 `tableResInfo.txt`。
- 静态三层校验：`Display GUID == PNG meta GUID`、`Path key → objPath`、`tableResInfo` 引用，结果 `Validated=16 / Errors=0`。
- 提交并快进推送 `dev_festival`：`107782c44688197c3abd3d48a2705d9b5c149cd7`；`git ls-remote` 与 `origin/dev_festival` 均返回同一 SHA。

### 修复后 Unity MCP 资产验证

当前 Unity MCP 直接调用 `UnityEditorInternal.InternalEditorUtility.LoadSerializedFileAndForget`，反序列化节日分支补丁后的 `Path_Activity.asset`，得到真实 `TFW.H1DisplayPathAsset` 对象（InstanceID `938050`）。随后对 16 个 DK 逐一执行：

```text
paths:get → get_Item(DK) → objPath:get
```

全部 `ok=true`，并返回对应 `Assets/Res/UI/Spirits/ActvVoyage/*.png`，结果 `16/16`。这一步证明补丁后的运行时映射资产能被 Unity 本身反序列化并逐键读取，不是仅靠文本 grep 判定。

### 剩余边界

当前已登录 Editor 仍是用户在途脏分支，磁盘上没有最新节日分支的新 PNG；因此不能在不覆盖用户工作的前提下，把修复后的映射注入当前 `ResourceMgr` 后再截一张最终主盘图。隔离 Editor 又受企业 UPM 冷启动错误阻挡。本轮不把“补丁资产 Unity 解析通过”写成“修复后主盘已重新出图”；最终只剩在一个可启动的最新 `dev_festival` Editor 上补一张尼罗主盘终态截图。

本地服玩家 `28297` 的四个测试活动实例仍保留，未自行清理，便于下次直接续测。

## 2026-08-19 纪念卡入口与罗盘终态复验

- 用户运行态反馈：纪念卡入口需小幅上移；尼罗六分区罗盘视觉过厚、超出既有槽框，改为复用此前航海罗盘。
- `UIActvVoyage.prefab` 的 `BtnMemorialCardPreview` 整组位置从 `y=-480` 调到 `y=-470`，卡面、边框、感叹号与点击热区同步移动。
- `UIActvVoyage.cs` 撤回 `ContentID=2808` 的专属盘体/指针 DisplayKey 替换，尼罗与其他航海内容统一使用 Prefab 原罗盘。
- 首轮强制编译因机器仅余约 `3.39GB` 内存，`HotFixILPostProcessor` 抛 `OutOfMemoryException`；清理可自动重建的 Roslyn/ILPP 子进程后，最新 `Tundra build success (9.80 seconds)` 并完成程序集重载，无本轮 C# 语法错误。
- Play Mode 自动登录 `PlayerID=28297`；当前主活动实例为 `7675358888088043520`。真实入口回读 `cfg=102808 / content=2808 / Active=true / Focus=true`。
- 终态截图：[纪念卡入口上移 + 复用原罗盘](nile_voyage_icon_compass_fix_runtime_20260819.png)。
- 尼罗专属罗盘图片、meta 与 DK 记录暂保留追溯但不再运行时引用；未自动删除。
- 代码提交：`73c5f42c75d86143c0439479f5d11c9218bd140d`（`X3NEW-优化尼罗航海纪念卡入口与罗盘表现`）。
- MR：`x3/x3-project!1388`，目标分支 `dev`：https://git.tap4fun.com/x3/x3-project/-/merge_requests/1388
