# 礼包圣诞化 · 凌霜圣夜松翠换装礼包弹窗（UIBlackGoldSkinPack 主题件）

2026-11-30。件清单以客户端子代理的 `D:/X3Worktrees/blackgold-frame-evidence-20261130/theme_pieces.md` 为准（**按「显示尺寸」宽高比出图**，不照抄现役原图尺寸）。现役件从 df worktree `53b0cd35b12` 用 `git show | git lfs smudge` 取，放在 `_现役件/`（含 .meta）。DK 名先用临时文件名 `FrostXmasPine_*`，等客户端定了再改。

## 交付件（FINAL = `圣诞件/FrostXmasPine_*.png`）

| # | 件 / 节点 | 现役（原图 → 显示） | 圣诞件 | spriteBorder 建议 | 做法 |
|---|---|---|---|---|---|
| 0 | 弹窗外框 `Root/BG`（Pack.BottomBg） | HoneyBlackGold_PopupFrame 983×1600 → 720×1780（被拉伸） | `FrostXmasPine_PopupFrame_983x2430.png`（0.4045 = 720:1780） | 0（整张铺满，零变形） | 见下「外框」 |
| 1 | 视频框 `Root/VideoFrame` | hb_plate_black 300×420 → ≈671×1178 | `FrostXmasPine_VideoFrame_684x1200.png` | 0 | 现役件图生图改色（alpha 用现役的），等比放到宽 684，只把中段（直轨 + 被视频盖住的底）纵向补长 |
| 2 | 标题横幅 `Root/Top/TitleBg` | hb_title_banner_black 620×160 → 696×148 / 页签 1056×148 | `FrostXmasPine_TitleBanner_1392x296.png`；页签可选 `..._Tab_2112x296.png` | **L180 / R180**（两端卷轴 + 花饰） | 改色后等比缩到高 296，在两端饰件和中间王冠之间复制平铺段补宽（40px 一块，10px 交叉淡化），王冠和卷轴不拉伸 |
| 3 | 染色标签 `Root/DyeBg` | img_heros_card_skin_title7 160×64 → 180×60 | `FrostXmasPine_DyeTag_360x120.png` | 0 | 同上补宽，中间百合徽不动 |
| 4 | 加赠底板 `Root/Middle/EmbeddedBg` | festival_daily_blackgold_rect 1913×822 → 660×202 | `FrostXmasPine_BonusPanel_1320x404.png` | 0 | 同上，在左右 14%/86% 处补宽，中心光晕不复制 |
| 5 | 倒计时条 `Root/Top/Time/Bg` | img_gift_bg_4 104×56，Sliced L41/R43 → 671×56 | `FrostXmasPine_TimeBar_104x56.png` | **L41 / T0 / R43 / B0**（同现役） | 本地改色：近黑半透明 → 深红半透明，alpha 逐像素=现役 |
| 6 | 皇冠券 `Root/BonusItems/Certificate/Img_icon` | HoneyBlackGold_CertificateIcon 1254² → 99×99 | `FrostXmasPine_CertificateIcon_512.png` | 0 | 改色：黑面板 → 深红漆，皇冠月桂 → 金冬青花环 + 金星，券形/叠层/透视不变；2081008 未配 Privilege 120，当前不显示 |
| 7 | 页签底图 `Root/BackdropHolder/VideoBackdrop` | festival_fullscreen_bg 1080×1920（秋季长廊+枫叶） | `FrostXmasPine_TabBackdrop_1080x1920.png` | 0 | 同构图圣诞化：枫叶 → 松枝花环 + 红丝绒蝴蝶结 + 金球，柱脚小圣诞树，长廊尽头飘雪；主体在中间 1608 内 |

1~4、6 的透明边：先在现役原图尺度上做「配准 + 套现役 alpha」（`_work/tools/xmas_pieces.py final/hires`），轮廓和透明边与现役逐像素相同；1~4 再按显示比例补长，补出来的部分是同一张图的平铺段，四角/两端饰件都是等比，没有单向拉伸。中间件 `圣诞件/xmas_*.png` 是「现役原尺寸」版本（若客户端决定不改比例可直接用）。

## 外框（0 号）
- 源：gpt 细边框稿（`_work/raw/popup_frame_thin_v1.png`，1360×2048，红漆带 + 金线 + 金卷草 + 小金雪花，四角和上下中饰是冬青），风格沿用上一版 983×1600。
- 抠图：内部品红软抠，外圈四角浅底洪泛抠掉（`_work/tools/build_frame.py`）。
- 等比缩到宽 983（×0.7228），高 1480；差的 950px 只在左右边带中段补：边带花纹周期实测 200px（自相关 0.78），插 5 个整周期，多出的 50px 由边带中段统一纵向压缩 2.73%，四角和上下中饰完全不动。
- **内口**（金线内沿）：983 尺度 左 38 / 右 38 / 上 44 / 下 46 → 720 尺度 **左 28 / 右 28 / 上 32 / 下 34**。弹窗内容区（现役底板内缩）是 左 22 / 右 22 / 上 34 / 下 37：上下对齐，左右边带比现役宽约 6px（720 尺度）。视频框宽 671（左右各留 24.5），会压在边带内沿上约 3.5px；外框是最底层（Root/BG），视频框盖在它上面，不会被遮住，只是金框和红边带贴得更紧。
- **内部填了圣诞长廊**：客户端 MR 配了外框后会隐藏 `OuterFrame` 和 `VideoBackdrop`，外框就是最底层，所以内口不能透明。内口用 7 号页签底图等比铺满后裁切（多铺 6px 压在边带下防缝），整张只有外圈圆角是透明的。
- 另留一张 `FrostXmasPine_PopupFrame_983x2430_镂空版.png`（内口透明），给「外框叠在底图之上」的方案备用。

## 随主题变的字色（给客户端主题表）

| 文字节点 | 现役 | 圣诞建议 |
|---|---|---|
| 标题 `Root/Top/Title` | 白 `#FFFFFF` + 棕描边 `(0.376,0.212,0.125)` | 暖白 `#FFF8E7` + 深酒红描边 `#4A0810`（=(0.290,0.031,0.063)） |
| 额外加赠 `Root/BonusTitle` | 白 + 棕描边 | 暖白 `#FFF8E7` + 深松绿描边 `#103422`（=(0.063,0.204,0.133)） |
| 倒计时 `Top/Time/text_time` | 金 `(0.937,0.827,0.463)` + 黑 50% 阴影 | 亮金 `#FFE28C`（=(1.0,0.886,0.549)），阴影保留 |
| 染色标签 `Root/DyeLabel` | 香槟金 `(0.98,0.86,0.55)` | 雪奶白 `#FFF3D6`（=(1.0,0.953,0.839)），底是深红漆 |

## 对照图（`_对照图/`）
- `整弹窗拼合预览_现役vs圣诞.jpg`：左=现役黑五（集卡册九宫格外框 + 秋季长廊），右=圣诞（外框整张铺 Root + 7 件按显示尺寸），坐标按 `BlackGoldSkinPackLayout.ApplyBonuses` 手算（720×1780，加赠 3 格，非 Unity 渲染，字是示意字体）。`整弹窗拼合预览_圣诞_720x1780.png` 是右图原尺寸。
- `逐件_现役vs圣诞_A_外框_视频框_页签底图.jpg`、`逐件_现役vs圣诞_B_横幅_标签_底板_倒计时_券.jpg`：每件现役 vs 圣诞（品红底看透明边）。

## 需要拍板 / 注意
1. 标题横幅页签版显示 1056×148，若用同一张 1392 图 + L180/R180 九宫格，中间王冠会横向拉宽约 1.6 倍；要零变形需代码在页签模式用 `FrostXmasPine_TitleBanner_Tab_2112x296.png`（已出）。
2. 加赠底板补宽段的小雪花是平铺复制，左右两侧能看出规律重复；底板上压着头像和 3 个道具格，实际大半被盖住。
3. 外框左右边带比现役内容区宽约 6px（720 尺度），没去压缩——压就会变形。
4. 头像框、品质框、购买按钮、关闭按钮是通用件，没换（同 theme_pieces.md 范围）。

## 过程稿（不进包，未删）
`_work/inputs/`、`_work/raw/`（gpt 两选一，未选的 v2 都在）、`_work/hires/`、`_work/tasks/`、`圣诞件/xmas_*`（现役原尺寸中间件）、`圣诞件/xmas_popup_frame_983x2430.png`（未填内口的构建中间件）、`_work/raw/popup_frame_v1/v2`（第一轮粗边框稿，边带太宽 + 内部有光晕，废弃）。
