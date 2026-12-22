# tar源码按basename扁平化碰撞send和receive同名文件

- 日期：2026-11-17
- 现象：静态Lua提取两个eygameluckydraw.lua来自send/receive目录，第二个被字节一致性断言拦下，未覆盖首个
- 根因：提取工具忽略归档内目录，假定选中文件basename唯一
- 处理：保留完整归档相对路径并校验仍在D输出根内；先前扁平提取物保留，后续引用只用新manifest
- 状态：已修正

- 再犯 2026-11-17：读取eygameluckydraw.lua按印象拼logic/proto/receive失败
