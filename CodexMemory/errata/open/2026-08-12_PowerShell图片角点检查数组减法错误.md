# PowerShell图片角点检查数组减法错误

- 日期：2026-08-12
- 现象：构造坐标数组时直接写.Width-1，被PowerShell解析为对象数组减法，角点alpha未测出
- 根因：属性算术未用括号固定为标量
- 处理：先把宽高转int变量，再用(-1)/(-1)构造坐标
- 状态：已修正

- 再犯 2026-08-31：读取PNG四角Alpha时在嵌套数组字面量中直接写.Width-1，PowerShell将其解析成Object[]减法并报op_Subtraction。
