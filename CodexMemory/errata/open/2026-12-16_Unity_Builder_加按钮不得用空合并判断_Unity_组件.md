# Unity Builder 加按钮不得用空合并判断 Unity 组件

- 日期：2026-12-16
- 现象：OutfitPicker 重建在 click.transition 报空引用，即使 GetComponent 使用了 ?? AddComponent
- 根因：Unity Editor 缺失组件返回可表现为假空的 UnityEngine.Object，?? 按 CLR 引用判断
- 处理：用 Unity 重载的 == null 显式判断再添加 Button，并重跑 Builder
- 状态：已修正
