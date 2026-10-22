# 拼图通用关闭 GM 只移除玩家侧，服务器实例仍在

- 时间：2026-08-07
- 场景：本地 3080 关闭马戏拼图 AO 101831 后重开。
- 操作：`GMRemoveServerActivityByCfgId 101831` 返回 `errCode=0`，文本为 `removed 1 player activities`。
- 复查：紧接着 `GMPrintServerActivityByCfgId 101831` 仍显示原服务器实例 `7670528419974610944`，count=1。
- 原因：拼图 ActvType=18 不在 `ActivityConst.AllServerActivityTypes`，通用关闭 GM 按个人活动分支只删当前玩家数据；但 GM 手动开启时仍建立了 ActivityMgr 服务器实例。
- 修正：重置此类活动不能只看 remove 的 errCode；必须复查服务器实例，并改走 `ActivityMgr` 的强制删除实例入口，再确认 count=0 后重开。
- 教训：活动关闭验收至少同时看“GM 回执语义 + GMPrint 服务器实例”，不能用单个 errCode=0 判成功。
