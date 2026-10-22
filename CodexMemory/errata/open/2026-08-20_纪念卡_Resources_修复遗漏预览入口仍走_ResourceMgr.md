# 纪念卡 Resources 修复遗漏预览入口仍走 ResourceMgr

- 日期：2026-08-20
- 现象：Android 日志对 Hopkins_t2_face1.png 报 bundleName is null，证明 Assets/Resources 图片仍从 ResourceMgr/AssetBundle 路径加载。
- 根因：首轮只替换 UIMemorialCardTemplate 的进阶详情和解锁反馈调用点，未从资源路径反向枚举所有 UI 入口；某个第一卡面预览入口仍经 UIHelper.SetImageWithDisplayKey/ResourceMgr。
- 处理：以目标 DK/资源路径为起点全量反查消费者，覆盖详情、活动预览、列表/模板、解锁反馈；回归测试必须断言目标入口不再调用 ResourceMgr，并用 Android 日志确认不再出现 bundleName is null。
- 状态：已修正
