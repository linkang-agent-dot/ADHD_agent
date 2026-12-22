# DebugUtils invoke args把JSON数组当单参数

- 日期：2026-11-13
- 现象：退出Play传--args [false]被转换为JArray导致布尔参数失败
- 根因：从http_post的args数组口径误迁移到CLI多参数口径
- 处理：改用已验证http_post结构化调用，先读CLI parser才使用命令参数
- 状态：已修正

- 再犯 2026-11-24：GetBool把两个参数打成一个JArray被拒，无现场状态改变；前一CodeDom释放刷新请求超时
