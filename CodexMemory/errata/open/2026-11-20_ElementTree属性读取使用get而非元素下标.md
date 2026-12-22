# ElementTree属性读取使用get而非元素下标

- 日期：2026-11-20
- 现象：兼容弹窗看守脚本将ET.Element按钮的bounds按字典下标读取，TypeError，发送输入前中止
- 根因：UI XML节点是Element而非dict，属性需get，元素下标表示子元素序号
- 处理：bounds和text统一改Element.get，保留失败snapshot；新revision重试待实际UI前后验证
- 状态：open
