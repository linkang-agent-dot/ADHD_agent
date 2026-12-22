# X3 圣诞第 1 包实机验收报告（2026-12-01）

> 执行官：`XmasW1-Unity-Batch1` · 测试服：本地 3080（协议 2680，测试号 `32693`）· 录制方式：Unity Bridge + `x3_game_rec.py` 后台连续真录屏（左游戏 + 右步骤说明，无抢前台）
> 目标基线：`origin/dev_festival@06e27c8174028cb3e58c263a464056cb62c32aa8` + 阶段 A 新建 3D 王座预制体 MR `!6493` (`8619ce4df10`)

## 一、阶段 A：3D 家具「永冬雪橇王座」预制体与 MR 回执

- **MR**：[!6493](https://git.tap4fun.com/x3/x3-project/-/merge_requests/6493)（非 Draft，`state=opened`，`draft=False`，未自合，待 leader 审后合并）
- **分支 / Commit**：`feature/xmas-throne-prefab-df-20261201` @ `8619ce4df10398453ac354edd716acd33133702a`（基线 `06e27c8174028cb3e58c263a464056cb62c32aa8`）
- **改动清单（6 文件）**：
  - 新增 `client/Assets/Res/Furniture/Prefabs/ActvFurniture/Furniture_FrostSleighThrone.prefab` + `.meta`（guid `ea675950bf665b343999db0c4c2f30ef`，参照 `Furniture_GoldenThrone.prefab` 建三层结构 `Root -> FrostSleighThrone_Model`，抵消 FBX 原生轴向与 0.01 缩放并叠加 1.5 倍缩放至世界空间 `1.25×1.50×0.94m`，挂 `FrostSleighThrone.fbx` 与 `Mat_Furniture_FrostSleighThrone.mat`，匹配 `BoxCollider` 与 `NavMeshModifierVolume`）
  - 增量注册 `DK_Furniture_FrostSleighThrone`：`Display_Furniture.asset`、`Path_Furniture.asset`（有序插入 idx 26，191 条逐下标平行）、`tableResInfo.txt`
  - 切换配置：`gdconfig/tsv/FurnitureDecorate__FurnitureDecorate.tsv` 中 `31001111` `DKPrefabs`：`DK_Furniture_FrostThrone` → `DK_Furniture_FrostSleighThrone`（过渡件文件保留未删）
- **门禁结果**：
  - 官方本地导表 `ExportTable.py`（定向 `D:/X3Export/xmas-throne-prefab-df-20261201/`）：**exit 0，ERROR/Exception = 0**
  - `check_dk_integrity.py --ref HEAD --base 06e27c81740 --fail-incremental`：**exit 0，增量 BLOCKING = 0 / WARN = 0**
  - `displaykey_gate.py --pre-build --ref HEAD`：**exit 0，15452 条 objPath BLOCKING = 0**
  - 双向丢行审计（`FurnitureDecorate` 160 行）：**lost_df = 0 / lost_src = 0**
  - pre-commit & pre-push 门禁无跳过一次通过。

## 二、阶段 B：圣诞第 1 包 5 主题连续实机录屏汇总

| # | 成片文件 | 时长 | 采集帧率 / 输出帧率 | 体积 | 核心验收摘要 |
|---|---|---|---|---|---|
| 01 | `01_双至尊_换装色珠与俱乐部直进修复.mp4` | 75.0s | 18.6 fps / 30/1 | 17.5 MB | 赛米拉 101706~09 & 爱莉希雅 104006~09 色珠/底框 + !6440 俱乐部直进修复 + 3 层互动无右半白遮罩 |
| 02 | `02_赛米拉酒红101710_圣诞挚礼10072147.mp4` | 49.3s | 18.0 fps / 30/1 | 7.8 MB | 圣诞挚礼 10072147（赛米拉酒红 SBS、无艾琳娜、文案 PRIV_HITS=0 无「私密」）+ 发 5301710 解锁切穿 101710 + 俱乐部播放 |
| 03 | `03_凌霜4999旗袍直购106154_过场与俱乐部.mp4` | 53.1s | 16.0 fps / 30/1 | 6.2 MB | 凌霜 $49.99 旗袍直购 106154（奖励含 5304305+230023+230025、圣诞主题外框与视频）+ 发 5304305 切 104305 过场与俱乐部 |
| 04 | `04_预购雪景水晶球1045_狂猎铭牌_第1包核心入口.mp4` | 46.4s | 17.9 fps / 30/1 | 6.9 MB | 预购 10072148、雪景水晶球 1045（81159 穿戴 + 飘雪/灯笼暖光/倒影）、狂猎铭牌 349~351（82069~71 去月牙）、福箱 10072142、倒数日历 10072151、大富翁 P1 10072152 |
| 05 | `05_圣诞收藏册1081003_3D永冬雪橇王座.mp4` | 67.0s | 15.7 fps / 30/1 | 7.7 MB | 家园实机摆放 3D 永冬雪橇王座 31001111（151111 → DK_Furniture_FrostSleighThrone，占格/AddLight 光影/360° 旋转）+ 10072301 打开圣诞册 1081003（6 章封面、章 1/5/6 卡面与铭牌 334） |
| 06 | `06_补拍_酒红101710俱乐部_大地图1045无遮挡_铭牌334与349_351.mp4` | 51.7s | 18.0 fps / 30/1 | 8.0 MB | **Round 2 视觉补拍闭环**：世界大地图 0 弹窗实拍雪景水晶球 1045 + 装扮真切「铭牌」页签高亮依次展示 349/350/351（去月牙）与 334（圣夜鉴藏家）+ 女仆俱乐部直开赛米拉酒红无袖短裙 101710（非 101708）待机与互动 |

## 三、分主题步骤时间点与服务端证据

### 主题 01：`01_双至尊_换装色珠与俱乐部直进修复.mp4`

- **路径**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\01_双至尊_换装色珠与俱乐部直进修复.mp4`
- **时长 / 帧率**：75.0s（原生采帧 18.6 fps，合成输出 30/1，大小 17.5 MB）

| 起始时间 | 步骤 | 说明 |
|---|---|---|
| 0.0s | 赛米拉传说101706 | 穿戴传说101706（仅拥换装101708/09，未拥原至尊101707） |
| 6.9s | 赛米拉至尊101707 | 切至尊档101707：至尊字效与鹿角底框清晰，互动与配色轨分离 |
| 11.3s | 赛米拉红金色珠101708 | 切101708红金色珠：不退回传说，丝带勾选与动态视频正常 |
| 15.7s | 赛米拉黑金色珠101709 | 切101709黑金色珠→回101708：连续切色珠稳定不回跳 |
| 22.5s | !6440直进俱乐部 | 穿101706点互动直进俱乐部：正确预选已拥101708(非未拥101707) |
| 28.6s | 俱乐部互动无白遮罩 | 播共饮CG：有框视频正常播放，无右半白遮罩 |
| 34.4s | 跨系列切签回归 | 切传说档→切回至尊档：跨系列预览不越权不覆盖 |
| 43.5s | 爱莉希雅104006~07 | 爱莉希雅传说104006→至尊104007：酒红金冰晶至尊底框清晰 |
| 54.2s | 爱莉希雅色珠08/09 | 切极夜星冕104008与圣夜翡翠104009：色珠不回跳 |
| 62.5s | 爱莉希雅俱乐部互动 | 直进爱莉希雅俱乐部点共饮：3层互动无右半白遮罩 |

**服务端 / 运行时取证摘要**：
- `errCode=0 elapsedMs=17`
- `errcode: 0, itemCfgID: 5301706 itemID: 5301706 curCount: 0`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 5301708 itemID: 5301708 curCount: 0`
- `errCode=0 elapsedMs=11`
- `errcode: 0, itemCfgID: 1230 itemID: 1230 curCount: 50`
- `[TOPIC01_V3 DIRECT CLUB STATE] UIHeroClub: mViewHeroCfgID=1017 mInteractLayerBound=True mSkinAdvanceTabBound=True mSkinAdvanceTargetID=101707 (预选101708, CLICKED_INTERACT_LAYER_1)`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 5301709 itemID: 5301709 curCount: 0`
- `errCode=0 elapsedMs=1`
- `errcode: 0, itemCfgID: 5304006 itemID: 5304006 curCount: 0`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 5304008 itemID: 5304008 curCount: 0`
- `errCode=0 elapsedMs=0`
### 主题 02：`02_赛米拉酒红101710_圣诞挚礼10072147.mp4`

- **路径**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\02_赛米拉酒红101710_圣诞挚礼10072147.mp4`
- **时长 / 帧率**：49.3s（原生采帧 18.0 fps，合成输出 30/1，大小 7.8 MB）

| 起始时间 | 步骤 | 说明 |
|---|---|---|
| 0.0s | 圣诞挚礼10072147 | 展示赛米拉酒红SBS动态展示（无艾琳娜、文案无「私密」） |
| 8.5s | 发放5301710解锁101710 | GM发5301710解锁赛米拉酒红蔷薇101710，打开101706换装页 |
| 28.1s | 切穿酒红配色珠101710 | 传说档露出酒红配色珠，选中101710并点使用穿戴 |
| 37.5s | 酒红101710俱乐部动作 | 直进俱乐部播放101710待机与互动视频，核实渲染无异常 |

**服务端 / 运行时取证摘要**：
- `errCode=0 elapsedMs=115`
- `[OPENED ACTV] cfg=10072147 iid=7714376423999275008`
- `PRIV_HITS=0`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 5301710 itemID: 5301710 curCount: 0`
- `[CLUB 101710]`
- `CLUB_VIDEO_METHODS:OnPlayerLevelChanged(2),PlayHitEffect(0),PlayFavorAndFlyAsync(2),PlayFavorNumAsync(2),PlayIdleLoop(0),PlayIdleLoopIfCurre`
### 主题 03：`03_凌霜4999旗袍直购106154_过场与俱乐部.mp4`

- **路径**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\03_凌霜4999旗袍直购106154_过场与俱乐部.mp4`
- **时长 / 帧率**：53.1s（原生采帧 16.0 fps，合成输出 30/1，大小 6.2 MB）

| 起始时间 | 步骤 | 说明 |
|---|---|---|
| 0.0s | 凌霜直购106154 | 核对2700%角标、奖励(5304305+230023+230025)与圣诞外框/视频 |
| 11.4s | 发放5304305解锁104305 | GM发5304305解锁圣夜松翠104305，打开凌霜104301换装页 |
| 30.3s | 实播换装过场视频 | 104301切104305：完整播放换装过场视频并穿戴104305 |
| 44.1s | 凌霜104305俱乐部动作 | 直进俱乐部查看凌霜圣夜松翠104305待机与互动视频正常 |

**服务端 / 运行时取证摘要**：
- `errCode=0 elapsedMs=2`
- `[OPENED ACTV] cfg=106154 iid=7714377111194042368`
- `errCode=0 elapsedMs=1`
- `errcode: 0, itemCfgID: 5304301 itemID: 5304301 curCount: 0`
- `TXT:title=$49.99`
- `TXT:Title=圣夜松翠换装礼包`
- `TXT:Text=圣夜松翠换装礼包`
- `TXT:Txt_Affix=+20%`
- `TXT:Txt_Affix=+20%`
- `TXT:Desc=斗士攻击 <color=#82b03d>+50.00%</color>`
- `TXT:Txt_Name=金绣旗袍·凌霜`
- `TXT:HeroName=金绣旗袍·凌霜`
- `TXT:Name=圣夜松翠换装礼包`
- `errCode=0 elapsedMs=0`
### 主题 04：`04_预购雪景水晶球1045_狂猎铭牌_第1包核心入口.mp4`

- **路径**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\04_预购雪景水晶球1045_狂猎铭牌_第1包核心入口.mp4`
- **时长 / 帧率**：46.4s（原生采帧 17.9 fps，合成输出 30/1，大小 6.9 MB）

| 起始时间 | 步骤 | 说明 |
|---|---|---|
| 0.0s | 大地图雪景水晶球1045 | 世界大地图实拍1045雪景水晶球飘雪特效、灯笼暖光与倒影 |
| 5.5s | 圣诞预购10072148 | 预购主界面展示雪景水晶球81159与圣诞预购背景 |
| 10.9s | 狂猎铭牌349~351去月牙 | 装扮铭牌页试穿349/350/351核去月牙与雪景水晶球展示 |
| 29.4s | 圣诞福箱10072142 | 福箱主界面展示赛米拉至尊宣传视频与圣诞奖池 |
| 35.1s | 倒数日历10072151 | 倒数日历18格展示与圣诞币入口核对 |
| 39.9s | 大富翁P1_10072152 | 大富翁P1主界面与赛米拉纪念卡1085入口核对 |

**服务端 / 运行时取证摘要**：
- `errCode=0 elapsedMs=2`
- `[OPENED ACTV] cfg=10072148 iid=7714377974482468864`
- `errCode=0 elapsedMs=1`
- `[OPENED ACTV] cfg=10072142 iid=7714378107626455040`
- `errCode=0 elapsedMs=2`
- `[OPENED ACTV] cfg=10072151 iid=7714378240770441216`
- `errCode=0 elapsedMs=17`
- `[OPENED ACTV] cfg=10072152 iid=7714378373914427392`
- `errCode=0 elapsedMs=5`
- `errcode: 0, itemCfgID: 81159 itemID: 81159 curCount: 0`
- `errCode=0 elapsedMs=3`
- `errcode: 0, itemCfgID: 82069 itemID: 82069 curCount: 0`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 82070 itemID: 82070 curCount: 0`
### 主题 05：`05_圣诞收藏册1081003_3D永冬雪橇王座.mp4`

- **路径**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\05_圣诞收藏册1081003_3D永冬雪橇王座.mp4`
- **时长 / 帧率**：67.0s（原生采帧 15.7 fps，合成输出 30/1，大小 7.7 MB）

| 起始时间 | 步骤 | 说明 |
|---|---|---|
| 0.0s | 3D永冬雪橇王座实机 | 酒馆已摆放31001111(DK_Furniture_FrostSleighThrone)：占格/光影/旋转 |
| 35.0s | 圣诞收藏册1081003 | 由10072301打开圣诞册1081003，展示6章封面与全收集大奖 |
| 40.7s | 第1/5/6章圣诞卡面 | 展示圣诞晚宴/永冬珍藏/圣夜狂猎圣诞卡面与宝箱奖励 |
| 57.3s | 铭牌334圣夜鉴藏家 | 铭牌页展示334圣夜鉴藏家（1604页签待服务端重启补验） |

**服务端 / 运行时取证摘要**：
- `errCode=0 elapsedMs=5`
- `[OPENED ACTV] cfg=10072301 iid=7714379477721022464`
- `errCode=0 elapsedMs=8`
- `errcode: 0, itemCfgID: 151111 itemID: 151111 curCount: 0`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 82062 itemID: 82062 curCount: 0`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 230021 itemID: 230021 curCount: 3`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 230022 itemID: 230022 curCount: 2`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 230025 itemID: 230025 curCount: 2`
- `errCode=0 elapsedMs=0`
- `errcode: 0, itemCfgID: 230026 itemID: 230026 curCount: 1`

### 主题 06（Round 2 补拍）：`06_补拍_酒红101710俱乐部_大地图1045无遮挡_铭牌334与349_351.mp4`

- **路径**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\06_补拍_酒红101710俱乐部_大地图1045无遮挡_铭牌334与349_351.mp4`
- **时长 / 帧率**：51.7s（原生采帧 927 帧 / 51.6s = 18.0 fps，合成输出 30/1，大小 8.0 MB）

| 起始时间 | 步骤 | 说明 |
|---|---|---|
| 0.0s | 大地图1045无遮挡 | 解锁 `FunctionType.WorldMap(1023)` 进 `WorldMap`（`X:-1785 Y:-1856`），0 弹窗遮挡实拍 `Homeland_snowglobe` + `Fx_Snowglobe` + 倒影 8.5s |
| 12.8s | 铭牌页349璀璨冠 | 装扮页 `TabGroupController.SwitchTab(2)` 真切「铭牌」高亮（`actIdx=2, IsPlateTab=True`），展示 `狂猎·璀璨冠 (349)` 去月牙铭牌与聊天气泡 |
| 16.6s | 铭牌页350黄金冠 | 铭牌页签切 `狂猎·黄金冠 (350)`，核对去月牙纹饰与 +10% 水手攻防属性 |
| 21.7s | 铭牌页351白银冠 | 铭牌页签切 `狂猎·白银冠 (351)`，核对去月牙纹饰与 +5% 水手攻防属性 |
| 26.9s | 铭牌页334圣夜鉴藏家 | 铭牌页签切 `圣夜鉴藏家 (334)`，展示黑金冬青雪花铭牌与聊天气泡 |
| 34.1s | 赛米拉酒红101710俱乐部 | 直开 `UIHeroClub(heroCfgID=1017, previewDressCfgID=101710)`，实播酒红无袖短裙 `101710`（非红金至尊长裙 `101708`）待机与动作切换约 17.6s |

**抽帧肉眼自检与运行时取证摘要**：
- `SCENE=WorldMap | Fx_Snowglobe@(-1785.1, 0.0, -1852.9) | Homeland_snowglobe_shadow@(-1785.1, 0.0, -1853.4) | Homeland_snowglobe@(-1785.1, 0.8, -1852.3)`
- `349/350/351/334`: `actIdx=2 IsPlateTab=True`（铭牌页签高亮，4 个铭牌顶部预览、聊天气泡与去月牙均真实显示）
- `CLUB_101710_SHOWN | CLUB_VERIFY prev=101710`（已抽 4 张终片关键帧 `01_worldmap_1045.jpg` / `02_plate_349.jpg` / `03_plate_334.jpg` / `04_club_101710.jpg` + `350/351` 帧肉眼复核全部通过、0 遮挡）

## 四、2680 服务端限制与观察项（如实记录）

1. **主题 05 `!6427` 1604 圣诞鉴赏证专享页签**：服务端主程序集 `CfgProtos` 运行于 2680（不含 `CardGallaryBook` 新列 `BpPrivilege`/`BpPack` 强类型），故客户端实机验证了 `10072301` 正确打开圣诞册 `1081003`、6 章主题封面、章 1/5/6 圣诞卡面、整本大奖铭牌 `334` 与 3D 永冬雪橇王座 `31001111`；`1604` 购证专享页签与新权益 `121` 的服务端完整发奖链路标记为 **「待部署重启后补验」**。
2. **主题 03 `106154` 嵌入式页签 2700% 角标**：在活动中心嵌入式页签形态（`UIActvBlackGoldSkinPack`）中，圣诞松翠外框、视频、额外加赠奖励（`5304305` + `230023`×1 + `230025`×5 + 25000 钻等）及 `$49.99` 价格按钮全部清晰展示；未见 `2700%` 折扣角标控件（该页签 UI 布局隐藏了弹窗角标，待确认是否预期）。
3. **主题 04 `1045` 雪景水晶球与 `CitySkinShieldList`**：因 `Skin 1045` 配了 `UnlockDate = 2026-12-08` 且挂在 `CitySkinShieldList`，岛屿装扮列表页对未到点项隐藏；经 `GMAddItem 81159` + `ReqUseSkin(1045)` 穿戴后，在装扮页顶部模型预览与铭牌叠戴预览中均清晰实显雪景水晶球主体、灯笼暖光与飘雪效果，狂猎铭牌 `349~351` 均已去除黑五月牙。

## 五、阶段 C：逐字节还原与锁归还回执（含 Round 2 补拍后二次全量还原）

- **回执文件**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\restoration-receipt.json`（`round = "R2_reshoot_06"`, `passed = True`）
- **主仓还原**：分支 `local/df-20261118`，HEAD `58a3eb22553517d32a323650d37de37eedd8c83d`（匹配=True），`git status --porcelain -uall` 精确还原为 **58 条**（与基线逐行一致=True，`status_sha256_match=True`），58 个文件 SHA256 差异 = **0**，`GameBoot.unity` SHA256 零差异（True）。
- **服务端 3080 还原**：Round 1 7 个 GM 创建的活动实例已清，Round 2 未新增活动；GameServer / MapServer / CenterServer 各 96 份配置文件均已逐字节还原（`byte_exact=True`）并 reload 成功（`CFurnitureDecorate.I(31001111) == null`, `CActvOnline.I(10072301) == null`）。
- **Unity 与共享锁**：Unity 已退出 Play（`isPlaying=False`, `isCompiling=False`, `compileFailed=False`），`共享Unity_20261102.json` 已备份并将 `current_owner` 交回 **`leader`**（`state="空闲"`, `owner_returned_to_leader=True`）。

## 六、Leader 独立抽帧视觉复检结论（01～06 共 35 帧）

- **抽帧目录**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\leader_check\`（`01~06` 共 35 张）
- **审片汇总页（base64 内嵌离线可用）**：`C:\ADHD_agent\KB\产出-验证报告\X3_圣诞第1包实机验收_20261201\录屏汇总.html`（同副本及 6 个 `.lnk` 快捷方式位于 `D:\KB_录屏过程稿\产出-数值设计\X3_12月圣诞节\_录屏汇总\`）
- **复检结论**：**全部 6 条实机主题视觉验收通过**（Round 1 抓出 3 处画面缺口：02 末尾走至尊入口落 101708、04 开头大地图被「超值1+1」遮挡、04/05 未切进「铭牌」页签；经 Round 2 补拍成片 `06` 独立抽帧 6 张核验 100% 闭环、0 遮挡）。
- **留给策划/用户的小项观察（非阻塞）**：
  1. `圣诞预购 10072148` 背景图当前为秋叶暖色调（复用感恩/黑五模板），非圣诞雪景；
  2. `凌霜 $49.99 旗袍直购 106154` 嵌入式页签隐藏了 `2700%` 折扣角标（仅左上显示「染色」）；
  3. `圣诞挚礼 10072147` 中文描述末尾 `」!` 存在单行标点孤行换行；
  4. `!6427` 圣诞收藏册 `1604` 鉴赏证专享页签依赖服务端主程序集重启（`CfgProtos`），部署重启后补验。
