# 配色预览提示被父级VerticalLayoutGroup改成负宽度

- 日期：2026-11-27
- 现象：文本绑定且active但提示实机不可见，rect.width=-100，mesh0
- 根因：绝对定位新增文本未声明ignoreLayout，父布局重写anchors与尺寸
- 处理：新增LayoutElement.ignoreLayout后再设anchors，实机核正宽度与非零网格，并重录最终源码对应画面
- 状态：已修正
