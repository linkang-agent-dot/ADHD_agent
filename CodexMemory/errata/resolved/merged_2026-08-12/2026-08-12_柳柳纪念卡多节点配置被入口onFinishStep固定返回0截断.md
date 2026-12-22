# 柳柳纪念卡多节点配置被入口onFinishStep固定返回0截断

- 日期：2026-08-12
- 现象：Dialogue TSV和bytes已有两条各6节点链，但游戏内每段回忆仍只显示第一句，点击后直接关闭。
- 根因：UIMemorialCard.ContentActions.ShowMemory给UINpcDialogueData注入onFinishStep = _ => UniTask.FromResult(0)；UINpcDialogue优先使用该回调，不读取配置NextID，因此后续870102/870202永远不可达。
- 处理：代码修复应保留单CG背景覆盖，同时让纪念卡回忆翻页返回当前CDialogue.NextID（推荐新增明确的本地配置链模式，避免影响GuideMeta服务器结算链）；修复前多节点配置只能视为已落表未生效。
- 状态：open

- 再犯 2026-08-12：用户实测回忆剧情只显示空框；运行时CDialogue.I(850101)存在但DialogueTxt为空且NextID为0，与TSV不一致。
