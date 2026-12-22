# DebugUtils反射桥不能直接调用FindByFullPath扩展方法

- 日期：2026-08-19
- 现象：client.py eval 对运行时GameObject链调用FindByFullPath时报 MissingMethodException
- 根因：FindByFullPath是项目扩展方法，不是UnityEngine.GameObject实例成员，反射dispatcher不会解析扩展方法
- 处理：不再通过该链回读节点；使用Prefab序列化真值、唯一节点GameObject.Find或窄探针取证
- 状态：已修正

- 再犯 2026-08-26：用client.py eval对DKVideo字符串链式调用ToDisplayKeyAssetPath，桥按实例方法反射并报MissingMethodException。
