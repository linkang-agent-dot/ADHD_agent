# UI 框 / 背景（uiframe）完整流程

游戏 UI 框 / 背景面板：**头像框 / 弹窗背景 / 标题装饰条 / 列表项背景**。透明底 PNG，**9-patch 兼容**（拉伸时四角不变形）。

---

## 何时匹配

用户说：UI 框、头像框、touxiangkuang、弹窗背景、tanchu、标题框、biaoti、列表背景、taizhangliebiao、9-patch 背景、装饰边等。

---

## 视觉规范

| 属性 | 要求 |
|------|------|
| **尺寸** | 头像框 256×256，弹窗背景 1024×768 或 512×384，标题条 768×128，列表项 512×96 |
| **背景** | 透明底（alpha = 0），框/背景外完全透明 |
| **风格** | 3D 卡通：warm parchment / medieval 色调，装饰边带金属高光，inner subtle gradient |
| **细节** | ornate border + 四角强化装饰（用于 9-patch 保 corner） |
| **文字** | **不出现文字**（标题 / 内容由前端 overlay） |
| **9-patch** | 中段单色可拉伸；四角细节须保留 |
| **禁止** | Pixar 风、厚涂、深色背景、文字水印、有内容图标 |

---

## 形状 / 用途变体

- **头像框（avatar frame）**：圆形或方形，外加品质边（金 = epic / 蓝 = rare / 灰 = common）
- **弹窗背景（popup bg）**：parchment 主体 + 角落卷轴装饰
- **列表项背景（list row bg）**：横向长条，左右收窄圆角
- **标题装饰条（title banner）**：横向 banner，两端羽化或卷轴尾
- **Tab 选中/未选**：tab 形状 + 选中状态高亮 vs 未选灰化
- **信息板（info panel）**：装饰边 + 内嵌分隔线

---

## 流程（必须按序执行）

1. **确认框类型**：与用户确认要做什么框（用途 + 尺寸 + 品质等级）
2. **模型**：未指定模型且 config 无偏好 → **必须先询问**（gpt / gemini）
3. **传入参考图**：从 `references/uiframe/` 中选 2-4 张作为 `reference_images`（X3 真实 UI 框：touxiangkuang 头像框 / tanchu 弹窗 / biaoti 标题 / taizhangliebiao 列表），用于风格锚定
4. **构造 prompt**：从 `default-styles.md` 的 `uiframe` 行复制 default_prompt + 英文逗号 + 用户描述（含用途 + 尺寸 + 品质等级）
5. **首次 prompt 三件套**（CLAUDE.md 硬要求）：
   - 宽高比：头像框 1:1，弹窗 4:3，列表项 16:3，标题条 6:1
   - 艺术风格：polished 3D cartoon render, warm parchment / medieval palette, decorative ornate border with golden metallic accents, subtle inner gradient
   - reject list：no Pixar, no painterly, no realistic photo, no anime CG, no flat minimal design, no text labels, no internal icons, no scene background, no neon, preserve corner detail for 9-patch
6. **GPT 空返回 → 自动 fallback `model=gemini` 重试同 prompt**
7. **调用 API**：见 `api-calling.md`，aspect_ratio 按上面变体表
8. **后处理**：
   - 调用 `remove_background` 抠掉框外区域 → 得到 RGBA 透明底（**保留框内的内部装饰**，只去框外）
   - 保留尺寸（让前端按 9-patch 拉伸）
9. **保存**：按命名规则

---

## 命名规则

`{Module}_frame_{purpose}_{quality_or_state}.png`（snake_case）

示例：
- `Common_frame_avatar_common.png`
- `Common_frame_avatar_epic.png`
- `Common_frame_popup_default.png`
- `Common_frame_list_row.png`
- `Common_frame_title_banner.png`
- `Common_frame_tab_selected.png` / `Common_frame_tab_unselected.png`

> 模块前缀按调用语境决定，用户未指定时默认 `Common`

---

## 参考图目录

`references/uiframe/` — X3 真实 UI 框（头像框 1-2 / 弹窗背景 / 标题框 / 列表背景），用于提炼视觉风格

---

## 风格模板大图

`references/uiframe_style_template.png` — 3×3 网格示范图，含 9 个 frame 变体（3 头像框品质 + 3 背景类型 + 3 装饰条/Tab）+ 调色板。生图前先 Read 这张图建立"该长什么样"的视觉锚。

---

## ★横向长条框（头衔框 / title plate）比例陷阱（2026-08-24 X3 周年庆头衔框实证）

X3 现役头衔框都是 **752×192 画布**，但**画面内容(art bbox)不是 752 宽**，而是居中的一块：

| 现役件 | art bbox | 宽高比 |
|---|---|---|
| `deepsea_icon_title.png` | 544×192 | **2.83:1** |
| `_马戏头衔框_752x192.png` | 543×192 | **2.83:1** |
| `nest_icon_title.png` | 632×178 | 3.55:1 |

⚠️**别在 prompt 里写「4 倍宽高比」「spanning the full width edge to edge」**——那是按画布比例(752/192=3.92)算的，会让 GPT 出一个 **4.2:1 的扁长条**，框体薄、两端卷叶簇小，和现役件明显不同档（一眼看出不是一家的）。
正确写法：**「整体约 2.9:1 的紧凑粗壮铭牌，厚重金框，两端卷叶簇高及全高，NOT a thin elongated strip」**。反向也会过冲（实测第二轮出到 2.35:1 偏方）。

### 修比例别重画：`scripts/widen_content_aware.py`
```
python scripts/widen_content_aware.py <绿幕原图.png> <加宽后.png> 2.83
```
按**每列细节密度**分配拉伸量：细节列（冠饰/圆宝石/菱形宝石/两端卷叶簇）宽度锁 1:1 **不变形**，只拉平坦的内板与上下横杆列。实测 2.35:1→2.83:1（+373px）目视无变形痕迹，比重摇一轮稳（重画会把已通过的设计摇没）。

### 落 752×192 的收尾
抠图后 crop bbox → 等比 LANCZOS 装进 **736×186 安全框**（左右各留 8px、上下各留 3px，防装饰贴边被裁）→ 贴到 752×192 全透明画布正中。
缩放**必须走 premultiplied alpha**（RGB 各通道独立缩会把透明像素的黑色渗进边缘产生暗边光晕）。
验收：`size==(752,192)` + `mode==RGBA` + 四角 alpha 全 0 + `verify_transparency.py` exit 0。

### ★细装饰在 752 宽下的物理下限（2026-08-24 X3 周年庆凌霜头衔框 v3 细化实证）

**结论：2048 原图上的发丝级装饰（细链、细流苏、刻度细线）缩到 752 宽必然只剩约 1px、糊成噪点，这是分辨率物理限制，怎么摇 prompt 都无解。**
（实测：2048 上约 4px 宽的链条 → 752 上 1.5px；50%/33% 缩放后彻底消失。）

能改的只有三条路，按可行性排序：

| 改法 | 做法 | 实测效果 |
|---|---|---|
| **① 升格宽度**（首选） | 把细链换成**宽绸带/宽扁金带**，宽度 ≥ 框体金线宽 | 100%/50%/33% 三档全部读得出，是唯一让"垂坠"动作在 33% 下活下来的改法 |
| **② 加粗+减数** | 链环直径 ×3、链节减到 3 节、坠子放大成明确多角星 | 100% 下彻底可读；但**注意会让端部更瘦**（竖着一串占不满高度），端部填充率反而低于原版 |
| **③ 靠框体撑，装饰降级为点缀** | 端部卷叶托座本体加宽加厚向外张开到全高，细链只作点缀 | 剪影体量最强（可超 deepsea 基准），但**等于放弃该装饰在小尺寸的存在**——是绕开而非解决 |

**"两端偏轻"要用客观指标判，别靠目视**。可复现口径（端部 = 画面 bbox 左侧 16% 宽 × 全高）：

| 指标 | 算法 | deepsea 现役基准 |
|---|---|---|
| 端部填充率 | 端部区域 alpha 均值 | **60.6%** |
| 端部最大列高 | 端部内 `(alpha>0.5)` 单列最大高度 ÷ bbox 高 | **83.3%** |
| 33% 端部细节对比度 | 缩到 251×64 后端部 premultiplied 亮度 std | 59.1 |

达不到 fill≈60% / colh≈80% 就是"撑不住画面、和现役件不同族"。

**⚠️ 带垂坠件的头衔框，原生比例天生偏方，加宽是必经步骤。**
即使 prompt 里写死量化措辞（"画面占宽 90%/占高 55%、上下各留 22% 绿幕、画面本身 2.85:1、NOT a thin 4:1 strip, NOT a squarish 2.2:1 block"），
GPT 也只从 2.22 挪到 2.14~2.41——因为垂坠件本身把 bbox 撑高了。别再指望 prompt 解决，直接接 `widen_content_aware.py`。
垂得越低 → 原生比例越方 → 加宽量越大（实测：泪滴垂最低的那版 +606px/+32.4%，托座式最紧凑的那版只 +213px/+17.5%）。

### 内板"近黑中性"的双口径测法
单看一个平均值会误判。**两个窗口都要报**（口径写死才可比）：
- **全板口径** = 画面 bbox 的 20-80% 宽 × 30-80% 高（含部分金线边缘）→ 凌霜系列实测 (22~25, 19~23, 16~20) / 饱和度 9~10
- **中央压字区口径** = 38-62% 宽 × 40-72% 高（纯内板）→ 实测 (16~20, 16~20, 17~21) / 饱和度 1.8~3.8

两口径都取 `alpha>200 且亮度<110` 的像素。判"有没有被饱和宝蓝污染"看**饱和度(max-min)**，
中性黑曜 ≈ 2~10，deepsea 那种饱和宝蓝 ≈ 87~105，差一个数量级，不会误判。
