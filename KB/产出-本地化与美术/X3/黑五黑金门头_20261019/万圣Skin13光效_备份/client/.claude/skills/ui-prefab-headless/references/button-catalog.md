# 契约：按钮与文案复用

## 价格系按钮（同族同规格 296×100）

| Prefab | 用途 | 说明 |
|---|---|---|
| `UIBtnPurchase` | 橙付费按钮 | 主付费入口 |
| `UIBtnPriceGreen` | 绿免费按钮 | 根自带 `EventTriggerListener` + `ButtonScale`；`Root/Txt` 设 languageKey（先例 `Auto_UIStarFish.cs` 里绑 `.../UIBtnPriceGreen/Root/Txt` 与 `.../UIBtnPriceBlue/Root/Txt` 那两条）|

## 名字带 Free 的另两个（勿按名字误选）

⚠️ **2026-08-27 实测修正：旧版把这两个写成「小图标按钮 50×50 / 100×70」，两个尺寸都是错的，且「小图标」这个前提本身不成立。**

| Prefab | 根节点实测规格 | 说明 |
|---|---|---|
| `UIBtnFree` | **296×100** | 与上面价格系**完全同规格**（旧版写 50×50）。所以它不是"小图标"，按名字选到它不会尺寸突兀，但**用途不同** —— 要按用途区分，不能靠尺寸区分 |
| `UIBtnFreeBuy` | **215.4×95.2** | 非整数尺寸（旧版写 100×70） |

复核（根节点 `m_AnchorMin == m_AnchorMax`，为点锚定，故 `m_SizeDelta` 即实际尺寸）：解析对应 prefab 中 `m_Father: {fileID: 0}` 的 RectTransform，读 `m_SizeDelta`。价格系三个（`UIBtnPurchase` / `UIBtnPriceGreen` / `UIBtnPriceBlue`）同法实测**均为 296×100，同族同规格属实**。

## 危险操作按钮

| Prefab | 规格 | 说明 |
|---|---|---|
| `UIBtnDelete` | 296×100 | 红底 `img_cm_anniu3_red`，子节点 `bg` / `title`(languageKey=`Text_btn_delete`) / `icon`(64×64，默认关，图标 `img_cm_anniu_delete`)。8+ prefab 在用 |

⚠️ **`UIBtnDelete` 的 `bg` 是 `m_Type=0`(Simple) 不是 Sliced** —— 横向改宽会整图拉伸变形，塞不下 296 宽时**别缩它**，改用其 `icon` 素材 `img_cm_anniu_delete` 自建小图标按钮（2026-08-26 UIShipSkillStrengthen 实证：`Bottom` 已占满 39~1027，最终仿同界面 `Return`(104×104) 做镜像图标按钮）。

**判 Simple/Sliced 的复核**：`m_Type: 0`=Simple / `1`=Sliced，在 prefab YAML 的 `!u!114` Image 块里；别按"九宫格底图都能拉伸"想当然。

## 文案 key 优先复用（查过再新增）

| 场景 | 现有 key | 覆盖 |
|---|---|---|
| "免费领取" | `Text_WS_BtnFreeClaim` | 16 语 |
| 通用"免费" | `Text_Btn_Free` | 通用 |

查法：`grep gdconfig/tsv/i18n/Text__Text.tsv`

## 通用素材

- 通用图标框：`img_cm_bg_iconkuang`
- 绿勾（"已领取"标准表现）：`img_cm_icon_gou`
- 折扣角标底：`img_gift_bg_Discount`
