# 禁用布局组后仍不能添加第二个LayoutGroup

- 日期：2026-11-13
- 现象：图鉴奖励弹窗空白，原生奖励重叠，OnLoad在AddComponent GridLayoutGroup后空引用中断
- 根因：LayoutGroup有DisallowMultipleComponent，禁用HorizontalLayoutGroup不允许再添加GridLayoutGroup；ScrollRect viewport还可能指向自身
- 处理：复用原Content，禁用旧LayoutGroup和Fitter，按容器及单元尺寸一次性手动布置，viewport为自身时不改锚点
- 状态：已修正
