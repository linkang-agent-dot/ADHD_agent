# 异步反射调用先接Task再await避免跨层CSharp解析

- 日期：2026-11-24
- 现象：运行探针内联await强转反射Invoke报CS1002，业务窗口测试未执行
- 根因：动态CodeDOM跨层强转与await表达式组合不稳定
- 处理：显式var task=(Task)Invoke后await task；对未完成用例重新运行并保留失败证据，不把探针错误计通过
- 状态：已修正
