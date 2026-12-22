---
name: x3-pack-tab-icon-source
description: X3 装饰阶梯礼包底部商城页签 tab 图来自 PackTypeInfo.Icon 而非 ChainPack.Icon，节日换皮要分两处改
metadata: 
  node_type: memory
  type: reference
  originSessionId: b1d54617-ced7-46ea-8de4-1270c217b1a4
---

## 装饰阶梯礼包的 3 处 Icon 字段

X3 装饰阶梯礼包（ChainPack 形态，1 个父 + 3 档子 Pack）涉及 3 个独立的 Icon 字段，节日换皮容易只改 1-2 个：

| 表 / 字段 | 控制的 UI 元素 | 例（26 尼罗装饰） |
|---------|--------------|-----------------|
| `Pack.xlsx` → `Pack` sheet → `Icon` 列（每档子 pack）| 礼包卡片本体 icon（弹窗内大图）| 210630/631/632 各自的 Icon |
| `Pack.xlsx` → `ChainPack` sheet → `Icon` 列（父 ChainPack ID） | 礼包面板内部头像（弹窗顶部的总图）| ChainPack 648 Icon |
| **`Pack.xlsx` → `PackTypeInfo` sheet → `Icon` 列** | **底部商城页签 tab 按钮图**（用户最先看到的入口图）| PackTypeInfo row 126 (ID=210630) Icon |

PackTypeInfo 表注释明确写"控制商城页签按钮上显示的图片icon"，是 tab 唯一来源。

## 关联记录与坑

- 26 尼罗 + 26 夏日装饰礼包多次"修复"都失败，原因：commit `e034a3a` 只改了 ChainPack.Icon，**没动 PackTypeInfo.Icon**，客户端 tab 仍显示旧值（猫咪 / 玫瑰手）
- 修复 commit：`fix/festival-pack-tab-icons` 分支
  - PackTypeInfo 210630 尼罗装饰特惠: `DK_img_Activity_Egypt_icon_10`(巴斯特猫) → `DK_img_Activity_Egypt_icon_12`(狮身人面像)
  - PackTypeInfo 210917 夏日装饰礼包: `DK_img_Activity_VD_icon_7`(玫瑰手) → `DK_img_Activity_VD_icon_10`(花拱门)

## 下次换皮 checklist（装饰阶梯礼包专用）

换 PackType=ChainPack 的装饰阶梯礼包时，节日图标必须同时确认 3 处都换：

1. ✅ `Pack` sheet 子 pack Icon × N 档
2. ✅ `ChainPack` sheet 父 pack Icon
3. ✅ **`PackTypeInfo` sheet 对应 ID 的 Icon**（最容易漏，因为这张表不在常规 Pack 关联检查里）

关联：[[reference_x3_pack_panel_rendering]] 弹窗背景由 Pack.MainBg 覆盖 ActvOnline.ActvImg；[[reference_reskin_workflow]] 节日换皮工作流；[[feedback_reskin_lessons]] 换皮第二轮踩坑（含其他类似遗漏）。

## ★ 阶梯礼包（ActvType=63 / ChainPack）完整配置链 + 美术件规格（2026-09-09 实查）

**现役锚＝AO 106105「26周年庆-装饰阶梯礼包」**（同族还有 106101/106103/106104/106106/106107）

### AO 字段（`ActvOnline__ActvOnline.tsv`）
| 列 | 字段 | 106105 的值 | 说明 |
|---|---|---|---|
| [4] | ContentID | 714 | **与 ChainPackID 同号** |
| [5] | ActvType | **63** | CHAIN_PACK |
| [7] | TimeController | 0 | 排期靠 iGame，不配 TimeCycle |
| [9] | PlayerLv | 6,99 | |
| [13] | ActvRule | 15007 | 规则文案 |
| [17] | MailID | 101109 | ⚠️**必填**，见 [[feedback_x3_actv_mailid_check]] |
| [21] | **ActvIcon** | `DK_img_Activity_anniv_icon_decor` | **美术件①** |
| [22] | **ActvImg** | `DK_img_Activity_anniv_decor_bg` | **美术件②** |
| [28] | CloseType | 1 | |
| [30] | CalendarBg | `DK_img_calendar_arrow_4` | **通用件，直接复用不用出图** |
| [31] | **ChainPackID** | 714 | 指向 ChainPack 表 |
| [35] | Priority | 991 | 活动列表排序，见 [[reference_x3_activity_list_order]] |
| [38] | GroupId | 148 | 节日归属 |
| [43] | ServerMergeShield | 1 | |

### ChainPack 表（`Pack__ChainPack.tsv`）
列＝`ID / Name / IsOn / Icon / PackList / MainBtn / TimeCycle / CustomParameters / **Video** / 备注`
- `PackList` ＝ 各档 Pack ID（竖线分隔），**UI 只渲染 3 格**（超了看不见）
- ★ **`Video` 列可放主视觉视频 DK** —— 阶梯礼包支持视频主视觉，不是只能静态图
- 现有 225 行，ID 最大 858；`71x` 段已占到 714

### 两个美术件的规格（开单/出图照这个）
| 件 | 尺寸 | 底 | 版式规律（**开图看过才总结的，别凭名字猜**） |
|---|---|---|---|
| **ActvIcon** 活动图标 | **124×136** | **透明** | 金红纹章框 + 顶部小徽标 + 框内吉祥物/角色半身。走透明化硬规则（绿幕出图→remove_background→verify_transparency） |
| **ActvImg** 主视觉背景 | **540×960** | 实底 | **上 1/3 场景+主体，下 2/3 大片留白暖金区（留给礼包格子 UI），四周一圈装饰围边**。中间必须干净，放东西会被 UI 盖 |

⚠️ 别把 ActvImg 当"整幅立绘"画 —— 下 2/3 是 UI 区，画满了等于白画。

## ★ 阶梯礼包的「主视觉视频」位（2026-09-09 实做，装饰阶梯礼包同款）

**填哪**：`Pack__ChainPack.tsv` 的 **[8] `Video`** 列，填的是 **DK 名**（不是路径）。
现役只有 6 行有值，全是装饰礼包类：`DK_video_{summer_love_song, egypt_sphinx, circus_decoration, deepsea_decoration, circus_ticket, anniv_decoration}`。

**规格锚＝`deepsea_decoration.mp4`：810×1080 / h264 / 24fps / 5.04s / 279KB / 无音轨**
- 竖版 3:4，**不是** 9:16。9:16 的源片要转：`scale=810:-2` 后 `crop=810:1080:0:0`（**取上部**，因为主体通常在中上）
- 压缩：`-crf 30 -preset slow -an` ≈ 438KB（2026-09-09 用户拍板这档，够用不用再压；CRF 33 能到 319KB）
- 落库目录 `Res/Video/VideoRes/`，DK **ns=`Video`**（`Path_Video.asset` + `Display_Video.asset`）

☠ **`x3_dk_register.py` 的文件命名 = DK 名去掉 `DK_` 前缀**：`DK_video_moonveil_decoration` → 落成 `video_moonveil_decoration.mp4`，
与现役惯例（`DK_video_deepsea_decoration` → `deepsea_decoration.mp4`，去掉的是 `DK_video_`）**不一致**。功能无碍（objPath 指哪读哪），
但**别自己再手动 cp 一份"正确命名"的副本** —— 会多出一个没人引用的孤儿文件（本次踩过，已删）。

## ★ UIChainPack 弹窗真实布局（`x3_prefab_rect_dump.py` dump，2026-09-09）
`Assets/Res/UI/Prefab/Package/UIChainPack.prefab`
| 节点 | 尺寸 | 说明 |
|---|---|---|
| `Root` | 1000×1100 | 弹窗主体 |
| `Root/BG/bg_top` | **772×264** | **弹窗顶部头图（横）** |
| `Root/Title` | 1000×120 | 标题条（BtnClose 104×104 右上） |
| `.../ChainItem` | **920×280** | 每一档的格子（×3） |
| `ChainItem/Pack/Bg` | 476×264 | 档位内容底 |
| `ChainItem/Pack/MainItem` | 220×220 | 主奖励图标 |
| `ChainItem/Btn` | 204×84 | 购买按钮 |
| `ChainItem/Discount` | 145×144 | 折扣角标 |

☠☠ **`bg_top` 772×264（横） ≠ `ActvOnline.ActvImg` 540×960（竖）** —— 两个完全不同的位，
出图前先确认要的是哪个。把竖图裁进 772×264 会主体偏小、两侧被切（本次实拼验证过）。

**可复用做法：按 prefab 真实 RectTransform 拼 UI mock** —— `x3_prefab_rect_dump.py --prefab <p> --min-size 60`
拿到各节点 size/pos，再用 PIL 画框叠图，就能在出图前看清"美术图塞进 UI 后长什么样"，比事后返工便宜。
