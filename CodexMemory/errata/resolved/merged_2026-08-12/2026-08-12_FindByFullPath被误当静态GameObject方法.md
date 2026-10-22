# FindByFullPath被误当静态GameObject方法

- 日期：2026-08-12
- 任务：编译柳柳纪念卡点击探针
- 现象：补TFW.UI后仍CS0117，因为代码调用GameObject.FindByFullPath(path)
- 根因：FindByFullPath是TFW中this GameObject扩展，只能从窗口根对象实例调用；现有UIMemorialCard里的GameObject是UIBase实例属性而非UnityEngine类型
- 处理：先在活动对象中定位名为UIMemorialCard的窗口根，再window.FindByFullPath(path)
- 状态：open
- 强制新建理由：true
