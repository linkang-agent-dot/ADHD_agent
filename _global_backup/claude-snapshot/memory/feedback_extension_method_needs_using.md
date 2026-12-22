---
name: feedback_extension_method_needs_using
description: X3 客户端写日志别用全名调扩展方法（TFW.D.I?.InfoFormat 编译不过）；用 DImpl 实例方法 Log/Warning/Error，或文件已 using TFW 才用 InfoFormat
metadata:
  type: feedback
---

X3 客户端 `D.I?.InfoFormat / WarnFormat / DebugFormat / ErrorFormat` 是 `TFW` 命名空间里的**扩展方法**（`client/Packages/com.tfw.common@*/Runtime/Debug/DImplExtensions.cs`，为双端共编译补的服务端别名）。扩展方法必须 `using TFW;` 才能解析，写全名 `TFW.D.I?.InfoFormat(...)` 也找不到 ⇒ CS1061。

**Why:** 2026-10-29 远航赛 !4618 我在没有 `using TFW;` 的 `ActivityMeta.GuildRegatta.cs` 里照 `TFW.D.I?.Log` 先例写了 `TFW.D.I?.InfoFormat`，合进 master 后编译挂了（用户「你的mr搞得编译没过」），!4631 修。先例里的 `Log` 是 DImpl 实例方法，不能类推。

**How to apply:** 往没 `using TFW;` 的客户端文件加日志 ⇒ 用 `TFW.D.I?.Log($"...")` / `Warning` / `Error`（实例方法）；文件已有 `using TFW;` 才用 `D.I?.InfoFormat`。照先例写代码时核对先例调用的是不是同一个方法，别只对写法。不能在 Unity 编译时，提 MR 前至少 grep 新引入的方法定义，确认是实例方法还是扩展方法。相关 [[feedback_bugfix_mrs_one_per_branch]]
