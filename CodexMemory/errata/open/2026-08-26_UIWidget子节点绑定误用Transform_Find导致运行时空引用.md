# UIWidget子节点绑定误用Transform.Find导致运行时空引用

- 日期：2026-08-26
- 现象：UIHeroSkinUnit新增background引用后，Refresh第79/88行持续NullReferenceException，用户指出编译错了
- 根因：该项目UIWidget的mGo路径绑定应使用mGo.GetComponent<T>(子路径)，直接transform.Find在实际Widget根语义下未取到background
- 处理：对齐Auto_UIHeroSkinUnit生成代码，改用mGo.GetComponent<TFWImage>(background)，清Console后重新编译并走真实入口验证
- 状态：已修正

- 再犯 2026-08-26：改用mGo.GetComponent<TFWImage>(background)后编译报CS1501没有单参数重载
