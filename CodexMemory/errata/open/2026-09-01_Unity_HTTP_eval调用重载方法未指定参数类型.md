# Unity HTTP eval调用重载方法未指定参数类型

- 日期：2026-09-01
- 现象：直接 eval WndMgr.Hide(string,bool) 命中4个重载并报 AmbiguousMatchException
- 根因：反射桥无法仅凭字面量稳定选择重载
- 处理：改用 client.py invoke 并显式传 --arg-types System.String System.Boolean
- 状态：已修正
