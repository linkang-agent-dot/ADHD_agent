# UnityUIBase非组件不能直接枚举GetComponentsInChildren

- 日期：2026-11-11
- 现象：execute_code读取UITimeOutPopup，UI.WndMgr.GetByTypeName返回UIBase，直接GetComponentsInChildren编译失败。
- 根因：UIBase是窗口封装，不是MonoBehaviour组件。
- 处理：改按已验证x3_ui_click的RectTransform查找方式枚举节点，按钮路径从Auto绑定读取。
- 状态：已修正
