# X3 AssetsEditor程序集不可引用游戏运行时asmdef

- 日期：2026-08-12
- 任务：编写柳柳纪念卡Editor-only运行时探针
- 现象：Assets/Editor探针编译报CS0246，找不到GameCommon与Logic
- 根因：Assembly-CSharp-Editor不具备目标游戏运行时asmdef引用链
- 处理：探针移到Assets/Scripts/UI/Date对应运行时程序集，并用UNITY_EDITOR条件隔离
- 状态：open
- 强制新建理由：true

- 再犯 2026-08-13：为自动打开巡游界面新增Editor方法后，GameMainLogicEditor程序集找不到G与ActivityMeta，导致编译失败。

- 再犯 2026-11-05：复制已验证runner后，TFWConfig子树不等导致复编准备被断言挡住

- 再犯 2026-11-20：客户端第二轮离线编译CS0246，CardMgr找不到PrivilegeMeta

- 再犯 2026-11-24：手工CSC全引用0错，原生Unity默认Editor程序集却CS0246找不到TFWText
