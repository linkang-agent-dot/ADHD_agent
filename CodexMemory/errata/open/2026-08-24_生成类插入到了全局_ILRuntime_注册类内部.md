# 生成类插入到了全局 ILRuntime 注册类内部

- 日期：2026-08-24
- 现象：补入 generated protobuf 类后，文件里能搜到声明但编译仍报 cspb 命名空间不存在该类型
- 根因：脚本用最后一个右花括号判断 namespace 结尾；生成文件在 namespace 后还有全局 ILRuntime_* 注册类，导致新类实际嵌套在注册类内
- 处理：以 namespace 关闭后紧邻 public class ILRuntime_ 的结构锚点插入，并把已误插的类块搬回该锚点前
- 状态：已修正
