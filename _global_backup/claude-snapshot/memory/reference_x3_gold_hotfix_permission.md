---
name: reference_x3_gold_hotfix_permission
description: X3 gold 线上热更(x3-svr-hotfix skill)本机已配好凭据，但卡在 kadmin 账号无工作流操作权限；自己热更前先开权限
metadata:
  node_type: memory
  type: reference
  originSessionId: 099b14a5-c17d-4306-83a7-561e2b515b2a
  modified: 2026-11-24T11:59:35.385Z
---

**入口**：skill `C:\Users\linkang\.claude\skills\agent-skill-x3\server\x3-svr-hotfix`（`scripts/hotfix_cli.py`）。见 [[reference_x3_agent_skill_repo]]。

**2026-11-24 本机已配好**（`agent-skill-x3\.env`，11-24 新建）：
- `X3_IGAME_TOKEN_GOLD/CLIENTID_GOLD` = 抄自 `~/.igame-auth.json`（prod token，exp 12-17）；过期就从那里重抄。
- `X3_KADMIN_WEB_TOKEN` 用 `hotfix_cli.py refresh-kadmin-token` 自动取（专用 Chrome profile 已登 Google，以后免登）。
- `X3_PROJECT_PATH=C:\x3-project`，`X3_WSS_CURL` = winget 装的 curl 8.23。
- 缺：`X3_OOPS_COOKIE`；Google Sheets OAuth `credentials.json`（登记表只能走浏览器备用路径）。

**☠真正的卡点 = kadmin 权限，不是凭据**：
- `build freeze --apply` 报「kadmin 拒绝:无权操作」→ 林康账号对 kadmin Inner 工作流「Dockerfile-构建服务器镜像-Release」无操作权限。
- `task-log` 报 `Refused WebSocket upgrade: 200`，换新 curl 照旧 ⇒ 同属 kadmin 权限/鉴权，别再折腾 curl。
- **根因已实锤（11-24 网页登录看）**：kadmin 账号 linkang 只在 **x2 组织**，右上角菜单「组织切换」是灰的 = 没有 X3 / Kadmin Inner 组织。开权限要找 kadmin 管理员把账号加进 X3（Kadmin Inner）组织并给工作流操作权限。
- 推测 Step 2 释放(`x3-hotupdate-flow`)同样会拒；igame ReloadGameServer 无权限会挂审批队列。
- **How to apply**：要自己热更 → 先找服务端负责人/kadmin 管理员开这两个工作流权限；急的话直接交有权限的服务端同学热更，附上「master commit + 会顺带上线的他人改动」。

**判断「合了的改动线上是否已随别人热更生效」的快法**：`c-prev` 列出部署后最后一次全服 GM 时刻 → `git merge-base --is-ancestor <我的commit> <该时刻前最后 success 构建commit>`。

**11-27 复查（远航赛 !6269/!6275 想自己热更）**：仍卡。task-log 照旧报 Refused WebSocket upgrade: 200，导致 c-prev 拿不到 C_prev=UNKNOWN；kadmin token 里只有 TeamId=30（推测仍是 x2）。state 里有 11-24 留下的假冻结记录（显示持有者 hotfix:gold，但 build status 实际自动触发=开），是 11-24 freeze 被拒后没清，不影响构建；下次真热更前先 build thaw 清掉。线上 11-26 13:40 UTC 全服 GM 14964 是别人做的 ⇒ 有权限的人存在，急事交给他，附 master 构建 409195(c6e60a38beef，已含修复)。

**11-27 加组织后坑**：被加进 X3 组织后，refresh-kadmin-token 取到的 token 仍是 TeamId=30、task-log 仍拒 ⇒ token 按专用浏览器(~\.x3-hotfix\kadmin-browser)当前选中的组织签发；要在该窗口右上角「组织切换」切到 X3 再 refresh，用 JWT 里 TeamId 变化 + c-prev 能读 task-log 判通过。

**11-27 打通**：切 X3 组织后 refresh-kadmin-token 仍沿用 .env 旧 token（旧的还有效>24h 就不换）⇒ 要从专用浏览器 localStorage 直接读 token 写 .env（JWT TeamId=31=x3，30=x2）；之后 c-prev 正常读 task-log。热更远航赛修复第1步已确认（构建409195，带上仁德英雄聊天第2批+公会自动移交反射兜底+Text 1行），等用户补 X3_OOPS_COOKIE 后开跑；Sheets 无 credentials.json 走浏览器备用写表。

**oops cookie 坑(11-27)**：poker-uid/poker-uid.sig 是 httpOnly，Chrome 插件 JS 读不到(只见 _ga 统计 cookie)⇒只能用户 F12→Application→Cookies 手抄进 .env；oops「公钥管理」页(SSH 公钥 curl|sh)不是它，别混。

**11-27 远航赛热更进度**：kadmin 权限通(freeze/release 都成)。批次 gold-1795762968，plan 0047ccb4a3ff..c6e60a38beef，释放#409218 34/34 success，GameServer script_md5=e83fa0d93e9149a3b5e58b581cb5ec03，发布表第71行预登记(浏览器写)。试水 GM 14968(3160,3190，epoch 1795763328)⇒**进了 iGame 审批队列**=linkang 的 igame 账号无 GM 直接执行权限，需有权限人审批；审批后跑 verify→observe-gate --reload-epoch 1795763328→全服。此时构建处于冻结状态。

**审批型 GM 的观察期坑(11-27)**：GM 进审批队列时 state 记的试水 epoch=提交时刻，实际执行=审批时刻(本轮晚约10分钟)；observe-gate 必须传 --reload-epoch 实际 Reload Start 时刻(本轮 1795763932)，否则观察期被等审批的时间吃掉。查实际 reload 了哪些服：Loki module=PlayService 过滤 "** Reload Start"。同期 1170 告警 GMPunion EnumOpCantHappen=调试 GM punion 不带 path 时枚举 OrderedDictionary 非泛型 Keys 的老 BUG(7月起未改)，与热更无关。

**门禁缺口(11-27)**：全服门禁要求 observe.reload_epoch == canary_reload.epoch(提交时刻)，审批型 GM 按实际执行时刻跑的观察期会被判「没跑」⇒ 经用户同意 --force --force-reason 放行(本轮全服 GM 14969 同样进审批)。待改工具：canary_reload.epoch 应在 verify 时改写为 Loki 实际 Reload Start 时刻。

**11-27 首次本人全流程跑通**：远航赛批次 gold-1795762968 全服 107/107 PASS 已完成。本人可热更了，前提：kadmin 用 X3 组织 token(TeamId=31)；iGame GM 每步要审批(试水+全服各一次)；Sheets 走浏览器写；钉钉 notify-dlc.js --send 正常。
