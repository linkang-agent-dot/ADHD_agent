# -*- coding: utf-8 -*-
"""生成 _产出说明.md（规格自查数据从实际文件读，不手写）。"""
import os, io
from PIL import Image

OUT = r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\美术_W4海盗巡航"
SLOTS = [
    ("start", "起始岛", "船长领航亭：暗红帆布顶 + 中央船舵 + 底座黄铜罗盘纹地面 + 盘绳与小铁锚"),
    ("diamond", "钻石岛", "黄铜肋拱穹顶展台 + 中央一颗巨大切面宝石发白光 + 散落金币 + 两盏黄铜吊灯"),
    ("lucky", "幸运岛", "码头酒馆热闹小摊：暗红条纹雨棚 + 成排三角彩旗与油灯 + 酒桶 + 暗红桌布宴席台"),
    ("treasure", "宝藏岛", "敞开的铁包木大宝箱，金币/宝石/珍珠溢出淌到底座 + 旁边小钱箱与币堆"),
    ("mystery", "神秘岛", "迷雾笼罩的占卜祭坛：破损暗红顶篷 + 黄铜三脚架水晶球 + 旧海图/六分仪/蜡烛 + 骷髅浮雕"),
]
BG = "img_Activity_voyage_anniversary_bg_pirate.png"
UPSCALED = os.path.join(OUT, "_raw", "raw_bg_pirate_alt1_2x.png")

_bg_note = ([
 "1. **背景中间源分辨率曾低于要求，已补超分解决**：任务要求「先出 1080×1920 再缩」，但 gpt 在 9:16 竖版下"
 "最大只给到 **720×1280**。已补跑 GRFal `upscale_image`（`image_upscale_seedvr`）2× 到 **1440×2560**，"
 "再 LANCZOS 缩到 540×960，满足「高分再缩」。",
 "   - 已验证是**真超分不是重画**：把 2× 图和原图都缩到 360×640 比对，平均像素差 **2.86/255**（构图完全一致）。",
 "   - 顺带一个反直觉实测：`720→540` 的拉普拉斯方差(1091) 反而比 `1440→540`(786) 高，但**放大对比后是前者噪点多**，"
 "后者的金色椭圆描边更顺、椭圆内部更干净。椭圆内部是棋盘绘制区、必须干净不抢棋子，所以**采用超分那条**。"
 "⚠️ 这类场景别只看锐度数字，锐度会把噪点算成细节。",
] if os.path.exists(UPSCALED) else [
 "1. ⚠️ **背景中间源分辨率低于要求（未达标项，但成品可用）**：任务要求「先出 1080×1920 再缩到 540×960」，"
 "   实际 gpt 在 9:16 竖版下最大只给到 **720×1280**。已补派 GRFal `upscale_image` 2× 任务，但截稿时未回；"
 "   当前成品是 **720×1280 直接 LANCZOS 缩到 540×960**。",
 "   - 影响判断：**仍是降采样**（720 → 540，0.75×），不存在「按小尺寸直出导致糊」的问题，肉眼检查边缘锐利、"
 "     金线描边清晰，可直接用。",
 "   - 如果要更保险：`_raw\\raw_bg_pirate_alt1.png` 是原图，超分 2× 后再缩一次即可替换，构图不变。",
])


def spec(fn):
    p = os.path.join(OUT, fn)
    if not os.path.exists(p):
        return "**缺失**", ""
    im = Image.open(p)
    a = im.split()[-1].getextrema() if im.mode == "RGBA" else None
    kb = os.path.getsize(p) / 1024.0
    s = "%dx%d / %s" % (im.size[0], im.size[1], im.mode)
    if a:
        s += " / alpha %s" % (a,)
    return s, "%.1f KB" % kb


RESULT_NOTES = _bg_note + [
 "",
 "2. **未按 skill 默认走 grfal `remove_background`，改用本地色键** —— 理由见第四节；结果已过"
 "   `verify_transparency` + `audit_transparency_batch` 双闸门（边框透明 100%、假透明 0），"
 "   质量上无妥协。若后续发现某件边缘有绿边残留，用 `remove_background` 对 `_raw\\raw_island_<slot>*.png` 重抠即可。",
 "",
 "3. **待你拍板：候选二选一**。每张都有第 2 个候选留在 `_raw\\`（见第七节），本次选定理由：",
 "   - `bg` 取 **alt1**：椭圆内是偏冷的暗青灰，和暖棕/金/暗红的岛屿件分得更开（alt0 椭圆偏暖褐，"
 "     与岛屿件同色系、对比度略弱）；且 alt1 底部栏杆更完整，更接近 frost/samira。",
 "   - `diamond` 取 **alt1**：alt0 是镂空黄铜肋拱笼，细肋在 157px 下会糊成一团；alt1 实心暗红穹顶辨识度高。",
 "   - `lucky` 取 **alt1**：彩旗/吊灯串更多、更「热闹」，且带绳柱围栏，与尼罗 `start` 的做法一致。",
 "   - `start` / `mystery` / `treasure` 取 **alt0**：罗盘纹地面 / 顶篷与桌面道具 / 宝箱溢金的表达都更完整。",
 "",
 "4. **无内容安全拦截、无 fallback**：6 个任务全部 GRFal 一次过，未触发 art-skills 兜底，未被平台降级 prompt。",
 "",
 "5. **文字**：全批 prompt 都带了禁烤字约束，实测 6 张成品**无任何英文/数字烤字**（旗帜、船帆、招牌均空白），"
 "   i18n 无隐患。",
]

L = []
w = L.append
w("# W4 海盗巡航（航海之路大富翁）美术产出说明")
w("")
w("- 主题：X3 周年庆 W4 · 海盗 / 宝藏航船")
w("- 样式基准：棋盘背景照抄 `bg_frost` / `bg_samira` 构图；岛屿件格式基准 = **尼罗那 5 张**（薄方形斜角底座 / 45° 等轴测 / 手绘游戏美术）")
w("- 配色：深棕做旧船木 + 做旧黄铜金 + 暗红布幔 + 暖橙灯光（**刻意排除**周年那套的宝蓝/尼罗的砂黄）")
w("- 生成链路：x3-media skill → `media-worker` → GRFal `generate_image`（模型 gpt）→ 高分出图 → 缩放；岛屿件另走去绿幕 + `verify_transparency` 闸门")
w("- 每张都出了 2 个候选，下表是**已选定**的那张；候选原图全部留在 `_raw\\`（见第七节）")
w("")
w("## 一、文件清单与规格自查")
w("")
w("| 文件名 | 规格自查（PIL 实测） | 体积 | DK 名建议 |")
w("|---|---|---|---|")
s, kb = spec(BG)
w("| `%s` | %s | %s | `DK_img_Activity_voyage_anniversary_bg_pirate` |" % (BG, s, kb))
for slot, cn, _ in SLOTS:
    fn = "img_Activity_voyage_anniversary_island_pirate_%s.png" % slot
    s, kb = spec(fn)
    w("| `%s` | %s | %s | `DK_img_Activity_voyage_anniversary_island_pirate_%s` |" % (fn, s, kb, slot))
w("")
w("附预览（仅本地看对比度用，**不注册 DK、不进客户端**）：")
w("")
for fn in ["_岛屿件拼图预览.png", "_背景叠岛屿预览.png"]:
    s, kb = spec(fn)
    w("- `%s` — %s / %s" % (fn, s, kb))
w("")
w("## 二、岛屿件主体对照")
w("")
w("| 槽位 | 中文名 | 主体物件 |")
w("|---|---|---|")
for slot, cn, desc in SLOTS:
    w("| `%s` | %s | %s |" % (slot, cn, desc))
w("")
w("## 三、Prompt 摘要")
w("")
w("### 棋盘背景")
w("")
w("竖版 9:16；**照抄参考图构图**——正中一块巨大竖椭圆空区（棋盘绘制区，内部必须干净平整、无任何主体/文字/装饰），")
w("椭圆外围细金色双线描边，所有场景装饰只放在椭圆**外围**四周。")
w("主题 = 黄昏/夜色下的旧海盗帆船甲板：做旧木板、盘绳与绳网、船舵、酒桶、敞开宝箱与散落金币、旧海图与黄铜罗盘、")
w("破损暗红骷髅旗与三角旗、黄铜油灯与桅灯、铁锚、板箱；顶部远景为夜海天际线 + 淡月 + 远处帆船剪影；底部为弧形雕花木栏杆。")
w("**关键约束**：椭圆内部必须是**中等偏暗**的木色/暗青褐调（明写 NOT light cream / beige / off-white，避免走成 liuliu 那张米白椭圆）；")
w("全图 `Absolutely NO text / letters / words / numbers`（旗帜与船帆一律留空白）。")
w("")
w("### 岛屿件（5 张共用同一套风格词，只换 Subject）")
w("")
w("统一风格段：`Isometric game asset ... ONE SINGLE small building/platform piece, classic 45-degree isometric")
w("three-quarter top-down view, object centered, standing on a thin flat square diamond-shaped tile base with a")
w("beveled stone/plank rim, stylized hand-painted 2D mobile game art, crisp clean outlines, warm key light from the")
w("upper left with soft rim light, soft contact shadow under the base`")
w("")
w("统一配色段：`dark weathered walnut ship timber and rough planks, aged antiqued brass and tarnished worn gold trim,")
w("deep crimson dark-red canvas and banners, hemp rope, warm orange lantern glow accents. STRICTLY NO royal blue,")
w("NO sapphire blue, NO turquoise, NO sandstone beige - do not copy the colors of the reference images.`")
w("")
w("参考图用法段（防止把尼罗的金蓝埃及风带过来）：`Use the reference images ONLY for camera angle, isometric")
w("perspective, the square tile base shape, the overall silhouette proportion, asset scale and the rendering style.")
w("COMPLETELY REPLACE the theme, all materials, all props and all colors with the pirate theme described.`")
w("")
w("透明化段：`plain solid pure bright green screen background (chroma green #00FF00) ... NOT transparent, NOT a")
w("checkerboard pattern` + `ONE SINGLE asset only, do NOT generate multiple items, do NOT generate a grid`")
w("+ `Absolutely NO text, NO letters, NO words, NO numbers anywhere`")
w("（按 x3-media 透明化硬规则：**不用** gpt 的 transparent 参数——会出假透明棋盘格；一律绿幕实底出图后再抠。）")
w("")
w("参考图注入：每张岛屿件传 2 张 ref = 同槽位尼罗件 + 尼罗 `start` 件（格式锚）。")
w("")
w("## 四、后处理（实际执行的链路）")
w("")
w("**背景**")
w("")
w("1. gpt 直出就是精确 9:16（720×1280），**没有裁切**，中央椭圆完整保留；")
w("2. GRFal `upscale_image` 2× → 1440×2560（已验证是真超分：与原图缩到同尺寸比对，平均像素差 2.86/255）；")
w("3. LANCZOS 缩到 540×960 → `convert('RGB')` 存 PNG；")
w("4. **未跑** `remove_background` / `verify_transparency` —— 实底图跑抠图会把背景抠坏。")
w("")
w("**岛屿件**")
w("")
w("1. 去绿幕用 x3-media 自带的**本地** `scripts/chroma_key.py` 同款算法（HSV 环形 hue 距离判绿 + anti-spill 压制溢绿），")
w("   **没走** GRFal `remove_background`。原因：底图是 prompt 指定的纯 #00FF00 实色绿幕，本地色键是确定性的、")
w("   一次到位且零 API 往返；源图 1024~2048px 缩到 157px 是 6~13 倍降采样，硬边 alpha 经 LANCZOS 自然获得抗锯齿。")
w("   （grfal `remove_background` 作为兜底保留，本次 5 张都没用上。）")
w("2. `verify_transparency.py` 闸门：5/5 exit 0，边框透明率 **100.0%**、假棋盘格 **0%**；")
w("3. 按 alpha `getbbox()` 裁到主体外框 → 等比缩放（不裁切/不变形）→ 贴进 184×224 全透明画布；")
w("4. 收尾再跑 `audit_transparency_batch.py`：**通过 5 / 假透明 0**。")
w("")
w("**★ 画面框定对齐尼罗基准（关键一步，别按直觉铺满）**")
w("")
w("实测参考图的主体并**不**铺满 184×224 画布：")
w("")
w("| 基准 | 主体 bbox 宽 | 高 | 底边 y |")
w("|---|---|---|---|")
w("| 尼罗 5 张 | 136~157 | 125~168 | **203**（底部留 21px） |")
w("| 周年 5 张 | 130~184 | 152~216 | 209~220（偏满） |")
w("")
w("本批**按尼罗基准**做框定：主体等比缩进 `157×168` 的框内、水平居中、底边统一落在 `y=203`。")
w("实测落地 bbox：start 146×168 / diamond 143×168 / lucky 157×164 / treasure 157×157 / mystery 152×168 —— 与尼罗同档。")
w("⚠️ 若后续补件，**必须沿用这三个数**（BOX 157×168、BASELINE_Y=203），否则新件会比现有 5 件明显偏大、在棋盘上不齐。")
w("")
w("## 五、待确认 / 未达标项")
w("")
for _l in RESULT_NOTES:
    w(_l)
w("")
w("## 六、边界说明")
w("")
w("本次**只出图**：未改任何配置表、未动 `gdconfig`、未动 `C:\\x3-project` 客户端仓、未注册 DK。")
w("DK 注册与客户端落库由 linkang 执行。")
w("")
w("## 七、`_raw\\` 里有什么（可删）")
w("")
w("`_raw\\` 存的是 GRFal 原始产出（每个任务 2 个候选，绿幕未抠、未缩放），留着是为了**换候选不用重新烧一次生图**。")
w("确认成品后整个目录可直接删。")
w("")
w("| 文件 | 说明 |")
w("|---|---|")
for fn, note in [
    ("raw_bg_pirate.png", "背景候选 A（椭圆偏暖褐）— 未采用"),
    ("raw_bg_pirate_alt1.png", "背景候选 B（椭圆暗青灰）— **已采用**，超分前原图"),
    ("raw_bg_pirate_alt1_2x.png", "候选 B 的 2× 超分图（1440×2560）— **成品实际由它缩出**"),
    ("raw_island_start.png", "起始岛候选 A — **已采用**"),
    ("raw_island_start_alt1.png", "起始岛候选 B — 未采用"),
    ("raw_island_diamond.png", "钻石岛候选 A（镂空肋拱）— 未采用"),
    ("raw_island_diamond_alt1.png", "钻石岛候选 B（实心穹顶）— **已采用**"),
    ("raw_island_lucky.png", "幸运岛候选 A — 未采用"),
    ("raw_island_lucky_alt1.png", "幸运岛候选 B（彩旗更多）— **已采用**"),
    ("raw_island_treasure.png", "宝藏岛候选 A — **已采用**"),
    ("raw_island_treasure_alt1.png", "宝藏岛候选 B — 未采用"),
    ("raw_island_mystery.png", "神秘岛候选 A — **已采用**"),
    ("raw_island_mystery_alt1.png", "神秘岛候选 B — 未采用"),
]:
    p = os.path.join(OUT, "_raw", fn)
    if os.path.exists(p):
        im = Image.open(p)
        w("| `_raw\\%s` | %dx%d · %s |" % (fn, im.size[0], im.size[1], note))
w("")
w("换候选的做法：`python _tools/post_island.py <slot> <0|1>`（0=主候选 / 1=alt1；框定数已写死在脚本里，见第四节）。")
w("")
w("## 八、`_tools/` 里的脚本（可复用，别再现写）")
w("")
w("| 脚本 | 干什么 |")
w("|---|---|")
w("| `_tools/post_island.py` | 岛屿件全套后处理：去绿幕 → bbox 裁 → 按尼罗基准框定贴进 184×224 → 跑 verify_transparency 闸门。**换候选/补新件直接用这个**，别手写。 |")
w("| `_tools/make_previews.py` | 6 张成品规格自查 + 生成两张预览图（拼图 / 背景叠岛屿）。 |")
w("| `_tools/mk_notes.py` | 重新生成本文件（规格数字全部从实际文件现读，不手写）。 |")

import re
p = os.path.join(OUT, "_产出说明.md")
tmp = p + ".tmp"
body = "\n".join(L) + "\n"
# 修掉 python 隐式字符串拼接留下的行内多空格（列表项换行处）
body = re.sub(r"(?<=\S)[ \t]{2,}(?=\S)", " ", body)
with io.open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(body)
os.replace(tmp, p)
print("wrote", p)
