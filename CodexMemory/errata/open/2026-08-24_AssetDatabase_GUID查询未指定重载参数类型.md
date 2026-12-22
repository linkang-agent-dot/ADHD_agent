# AssetDatabase GUID查询未指定重载参数类型

- 日期：2026-08-24
- 现象：GUIDToAssetPath在EditorDebugMCP中因String与UnityEditor.GUID两个重载返回AmbiguousMatchException
- 根因：简化eval未提供argTypes，反射分发无法选择重载
- 处理：改用client.py invoke并显式arg-types System.String
- 状态：已修正

- 再犯 2026-08-25：AssetDatabase.GUIDToAssetPath 有String与GUID两个重载，invoke报AmbiguousMatchException
