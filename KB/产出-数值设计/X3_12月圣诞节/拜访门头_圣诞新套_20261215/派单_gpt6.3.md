# 派单：X3 26 圣诞拜访门头新套（出图）

## 目标和为什么
X3（航海题材 SLG）每个节日都有一期「拜访礼包」：玩家花 $99.99 买一套酒馆门头装扮（横梁/地板/墙纸），活动期间别的玩家拿邀请函来拜访有这套装扮的酒馆，双方都拿奖励。26 圣诞这期之前按复用 25 年旧门头「圣诞庆典」（Skin10）配的，用户改主意：**出一套全新的圣诞门头**。拜访奖励会发同期主活动「圣夜截击」的冰晶炮弹——那是个对着雪夜敌舰开炮的冰蓝/极光调活动，门头主题跟它呼应最好。

你只负责**出图**，入库、注册 DK、配表全部由我（Claude）做。

## 工作目录
`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\拜访门头_圣诞新套_20261215\`
- `ref/` 参考图（只读，别改）
- 产物全部写到 `out/`，过程稿放 `work/`

## 不要动的
- **不要改 `C:\x3-project` 下任何文件**，不要 git 操作，不要开 Unity。
- 不要动 `ref/` 里的文件。

## 门头的技术事实（必须遵守）
门头是 3D：门、墙、柱三个模型**复用 Skin06 的网格**，每套新门头只换贴图。所以门和墙柱这两张图**必须严格沿用 Skin06 贴图的 UV 排布**：每个色块的位置、大小和边界都不能动，只换材质、花纹和配色。
- 排布模板：`ref/Furniture_Door_Skin06.png`、`ref/Furniture_Wall_Column_Skin06.png`
- 已做过的范例：黑五套 `ref/Furniture_Door_Skin15.png` / `ref/Furniture_Wall_Column_Skin15.png`（黑大理石+金），也是同一排布换皮。先拿它和 Skin06 逐块对比，弄清哪块是门板、窗、横梁、柱身、旗帜。
- 旧圣诞套 `ref/Furniture_Door_Skin_10.png` / `ref/Furniture_Wall_Column_Skin10.png` 是 25 年的「圣诞庆典」（木屋+红绿暖色）。**新套必须一眼能和它区分开**。
- 地板和墙纸是平铺贴图，范例是 `ref/Furniture_Floor_14.png`、`ref/Furniture_wallpaper_Base_14.png`，四边要能无缝平铺。
- 风格：X3 偏写实手绘、高饱和、带体积光。参照 Skin15 的质感，别做成扁平卡通，也别做成照片写实。

## 主题方向（建议，可以提更好的）
冰雪圣夜：冰蓝 + 银白 + 极光青紫做主色，窗内用暖金色灯光提亮（冷暖对比，不能整套发灰）。可用的元素：冰晶雕花、雪顶、冰凌、银铃、星星挂饰、冬青只做点缀。旗帜块（Skin15 里的菱格三角旗那些块）换成冰晶或雪花纹。
先给 3 个中文名候选，每个 4~6 字，像「黑金名品大厦」「圣诞庆典」那样，在报告里推荐一个。

## 交付清单（out/ 下，文件名照写，尺寸必须精确）
| 文件 | 尺寸 | 说明 |
|---|---|---|
| Furniture_Door_Skin16.png | 1024×1024 | 门贴图，Skin06 Door 排布 |
| Furniture_Wall_Column_Skin16.png | 1024×1024 | 墙柱贴图，Skin06 Wall_Column 排布 |
| Furniture_Floor_15.png | 1024×1024 | 地板，可平铺 |
| Furniture_wallpaper_Base_15.png | 1024×1024 | 墙纸，可平铺 |
| icon_jiaju_xmas26_1.png | 256×256 透明底 | 地板图标，参照 icon_jiaju_bf26_1 的构图 |
| icon_jiaju_xmas26_2.png | 256×256 透明底 | 墙纸图标，参照 bf26_2 |
| icon_jiaju_xmas26_3.png | 256×256 透明底 | 横梁/门头图标，参照 bf26_3 |
| img_Activity_xmas26_visit_pack.png | 368×260 透明底 | 礼包陈列图：门头建筑立面加下方空白飘带，参照 img_Activity_bf_visit_pack / img_ui_visit_bg02 |
| img_Activity_xmas26_visit_bg.png | 540×960 不透明 | 活动背景：上方 40% 是门头建筑正立面（雪夜），下方渐暗留给 UI，参照 img_Activity_bf_visit_bg |
| icon_global_xmas26_invitation.png | 256×256 透明底 | 圣诞邀请函道具图标，参照 icon_global_bf_invitation |
| preview.png | 任意 | 拼图总览：上面每张产物，下面 Skin06 和新 Skin16 门/墙柱的并排对比（同排布逐块对齐） |

建筑立面（pack/bg/图标 3）要和门/墙柱贴图是同一栋楼：配色、窗形、挂饰一致。

## 出图工具
用你装的 `x3-media` 或 `grfal-api` skill 走 GRFal（gpt 图像模型）。门和墙柱建议以 Skin06 模板做参考图，走图生图或编辑，并在 prompt 里锁死排布；出图后**缩放到精确尺寸**，透明底的图用 remove_background 去底。

## 怎样算做完（自检，写进报告）
1. 11 个文件齐全，尺寸逐个用脚本打印核对，透明底的图四角 alpha=0。
2. 门和墙柱：用脚本把新图和 Skin06 模板做边缘图（Canny/Sobel）叠加对比，输出 `work/uv_overlay_door.png`、`work/uv_overlay_wall.png`，主要块边界要对齐。报告里写对齐情况，偏的块列出来。
3. 地板和墙纸：2×2 平铺拼图 `work/tile_floor.png`、`work/tile_wallpaper.png`，接缝不可见。
4. 和旧圣诞 Skin10 放一张对比图，说明怎么一眼区分。
5. 报告 `out/报告.md`：名字候选和推荐、每张图的 prompt、自检结果、你觉得还不满意的地方。
