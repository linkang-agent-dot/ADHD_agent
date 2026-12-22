# 契约：文本属性

**扫描样本**：`UIRecharge` / `UIActvDailyRank` / `UIBtnPurchase` 三个 prefab 里的 `TFWText`，同构占绝大多数（2026-08-27 复核 **29/35**；旧版记 30/36，差 1 源于嵌套实例的 `m_Modifications` 算不算入）。要拿准确数就重新扫：解析这三个 prefab 的 `TFWText` 组件块，统计 `m_HorizontalOverflow=0`(Wrap) + `m_VerticalOverflow=0`(Truncate) + `m_BestFit=1` 的占比。

## 基线组合

```
horizontalOverflow   = Wrap
verticalOverflow     = Truncate
resizeTextForBestFit = true
  minSize ≈ 0 ~ 2
  maxSize = 设计字号   （正常按设计字号渲染，超框才缩）
```

**为什么**：Overflow+Overflow+BestFit off 组合零先例 —— 多语言长文案必溢出压邻居。

## TFWText BestFit 双路径

- **门闸**：[`TFWText.cs`](../../../../Assets/TFWCore/Script/UIExtensions/Component/TFWText.cs) 的 `NeedBestFit => resizeTextForBestFit && ... && LanguageIsContinuousWriting()`；紧随其后的 `LanguageIsContinuousWriting()` 返回 `LocalizationMgr.CurrentLanguage is "cn" or "zh"`。
- **`cn` / `zh`**：走同文件自研的 `BestFit()` —— **5 次线性步进**（`const int TRY_TIMES = 5`，`step = Mathf.Max(diff / TRY_TIMES, 1)`，`for` 循环递增；**不是二分算法**）。
- **其余语言**：`NeedBestFit=false`，`OnPopulateMesh` 不走自研分支，由 uGUI 基类按 `resizeTextForBestFit` 原生处理。
- prefab 只需开 `resizeTextForBestFit`；`minSize` / `maxSize` 决定线性步进的搜索范围。

## languageKey

- 是私有 `[SerializeField]`
- 写法：`SerializedObject.FindProperty("languageKey")`
- `m_Text` 保留中文做 Editor 预览
- 运行时按 key 解析（**inactive 节点激活时才解析**；静态 text 空非缺陷）
