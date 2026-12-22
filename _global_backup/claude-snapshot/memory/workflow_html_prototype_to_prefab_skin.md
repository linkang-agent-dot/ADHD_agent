---
name: workflow-html-prototype-to-prefab-skin
description: HTML 原型 → UGUI prefab 换皮落地的标准姿势（九宫格补 spriteBorder / 改公共件的回归论证 / 哪些 CSS 效果注定做不了）
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0213ed64-c73a-4cb3-b21e-bc2c661dfd3d
  modified: 2026-08-05T10:06:05.749Z
---

把 HTML 交互原型的皮落到 prefab 上的完整姿势。范式 = 2026-08-05 挖孔案力总那笔提交（`x3-project` `dev_digkeys` `67944c9be8e`，14 个 prefab / 87 处重指），报告在仓内 `AIDocs/dig-keys/_report-notes.html`。

## 1. 映射真源 = 原型里的声明字典，不是反查
见 [[feedback_prototype_is_the_asset_mapping_source]]。落地前把字典每条路径过一遍存在性校验（稀疏 worktree 用 `git ls-tree`），命中率写进报告。

## 2. 换皮换的是「皮的代际」，别只盯单张图
原型迭代过程中整套皮可能被换代（本案：第一批**通用皮** `x3_*`→CommonNew/Pack/Activity ⇒ 后来 UX 整体改**科技皮** `x3t_*`→MechaMain/ActvMecha/ActvKvk）。**prefab 若是照旧代拼的，要按代整体重指**，并在提交信息里按用途分类报数（弹窗内板 13 / 列表行底 11 / 大标题板 10 / 图标槽 10 / 胶囊标签 9 / …）——这个分类数才让人看得出改了什么。同时明确**哪些按 UX 保留不动**（本案：金钮 / 主 CTA 绿钮 / 金绶带 / P2 玩法图素）。

## 3. 九宫格：官方件的 `spriteBorder` 常是 0，要按 CSS slice 补写
科技件 `.meta` 里 `spriteBorder` 基本为 0，而原型是按九宫格用的。不补 border，`426×255` 的底板拉到 `900×1172` 会整图变形。
- 换算：CSS `border-image-slice: 上 右 下 左` → Unity `spriteBorder{x=左, y=下, z=右, w=上}`（**顺序不同，别抄错**）。单值 `slice:30` = 四边同值；`slice:0 60 0 60` = 只切左右。
- Sliced 装饰环要按原型的 `border-image-width` 调 `pixelsPerUnitMultiplier`（本案源 border 212 → 想渲染 72px → ppuM=2.95）。
- Tiled 平铺件要确认贴图 `wrapMode = Repeat`。

## 4. 改公共件 `.meta` 前必须做回归论证（可复制的论证链）
公共件被别的模块引用，改 `.meta` 属跨模块动作。正确论证 = **列出全仓引用方 → 实证它们的 `m_Type`**：`spriteBorder` 只影响 `Sliced`/`Tiled` 渲染，若既有引用全是 `m_Type: 0`(Simple) 则**零影响**；顺手报出"某张图全仓 0 引用"。把这段写进提交信息/报告，别只说"应该没影响"。

## 5. 纯 CSS 效果注定落不了地——提前列清单，别硬套
原型里这几类在 UGUI 没有对位手段，**列进"已知未做项"交给美术/下一轮**，硬套只会变脏：
- **`filter: hue-rotate()`**（本案 UX 把黄绿钮拧成青绿）—— UGUI 无 hue filter，硬用 color tint 会脏 ⇒ 保留原色。
- **多层渐变遮罩**（中部通透 + 上下极暗 + 径向光）—— prefab 只能上单色近似，要完全对位得**新出一张竖向渐变件**（注意工程里现成的遮罩可能方向相反不能用）。
- **进度条改色**：原型把带图进度条换成了 CSS 渐变 = 「去图上色」，不是换图 ⇒ 要对位得在嵌套实例的 `m_Modifications` 里 override fill 的 `m_Color`。
- **分界光带 / 辉光 / 内描边 / 下沉井 / 星图格线** 这类 `::before/::after` 装饰 —— 没有对位 sprite。
- **状态态素材**（未收集槽 / 选中角标 / 选中框 / 档位节点开关）是运行时切换，**要等代码侧配合才建节点**，别先塞进 prefab。

## 6. 收口三件
① 出**截图 + 节点树 + i18n 键**的 UI 报告（本案 14 屏 / 352 行 / 69 键）；② 报告末节**列全"已知近似与未做项"并排优先级**；③ 临时脚本与大产物（本案 3.8MB `guidmap.json`）**别带进仓**，在报告里说明可由脚本重生成。

关联 [[project_x3_digkeys_porting]] · [[reference_x3_aidocs_index]] · [[feedback_gui_split_code_vs_prefab]]
