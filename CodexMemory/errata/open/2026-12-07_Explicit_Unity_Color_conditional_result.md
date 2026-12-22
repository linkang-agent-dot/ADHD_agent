# Explicit Unity Color conditional result

- 日期：2026-12-07
- 现象：Tundra CS0172 at the BP highlight edge ternary.
- 根因：var ternary branches were Color and Color32, which have implicit conversions in both directions.
- 处理：Make both branches UnityEngine.Color and rerun fresh Tundra.
- 状态：已修正
