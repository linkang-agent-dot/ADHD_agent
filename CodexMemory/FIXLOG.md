# 基建修复台账（FIXLOG）

> **用途**：记录 Claude/用户对 Codex 工作基建的修复——症状 → 根因 → 修复落点 → 再遇到先看哪。
> **读法**：撞到似曾相识的问题，先查本表"症状"列；命中 = 修复已存在，去"落点"读实现，别重新发明。发现修复失效/回退 = 在对应行标注日期+现象，报主对话。
> 维护：每次基建级修复（hook/协议/worker说明书/闸门）落地后加一行。案子级业务修复不进本表。

## 2026-08-11 ~ 08-12 GRFal 媒体管线 + 协作纪律批量修复

| 症状 | 根因 | 修复落点 | 再遇到先看 |
|---|---|---|---|
| 好图被判 failed 只留 TEMP、用户自己捞图 | 自杀式验收（原生尺寸≠目标即废）+全程无视觉验收 | `x3-media\references\dispatch-protocol.md` §9（返图全量落台账/尺寸走后处理/视觉验收必做/定稿权归用户） | §9 + `C:\ADHD_agent\GRFal返图台账\` |
| GRFal 报"安全拦截"但网页历史里有图 | 安全裁决在**结果交付层**，图已生成并传 GCS 桶 fluxlora；`/api/async/status` 是 completed | §9.4"被拦≠无图"三步 + `x3-media\scripts\grfal_rescue.py`（按时间窗从桶捞图落台账） | 先查 status，completed 就跑 rescue |
| 成功配方不复用、按新 type 检索漏掉旧先例 | 只有 LESSONS（教训）没有战功层；历史检索键错位 | `CodexMemory\RECIPES.md` + `inject_lessons.py` 双注入 `[CODEX_RECIPES]`；AGENTS.md「经验优先于流程」 | 派媒体任务前扫 RECIPES 卡 |
| 每条用户消息重复注入过期失败 checkpoint | handoff recovery 靠模型手动 claim（从不执行），completed 也不豁免 | `CodexMemory\scripts\subagent_handoff.py`：**注入即自动 claim** | 收到 RECOVERY 块直接吸收即可，无需 claim 命令 |
| worker 严格照章办事却把任务办死（完美官僚） | 目标不随任务下传；用户纠正被扩成全类禁令；必挂条款空跑 | §9.5（task json 必填 `goal`/最小禁令/必挂先顶回）+ `~\.codex\agents\media-worker.toml`（终态前目标校验、歧义按 goal 解释） | §9.5 |
| errata 同一个坑记几十个文件、写前不判重 | 判重只是提示词要求，模型不执行 | `CodexMemory\scripts\errata_add.py`（唯一写入口·机械判重·--scan/--sweep-lessons 清存量）+ `~\.codex\hooks\errata_gate.py`（物理拦手建文件） | 写 errata 一律走脚本 |
| 声称"已 push"但远端没有 | 分支 upstream 挂到 dev_festival/没设 → status 永不显示 ahead | `~\.codex\hooks\push_verify_hook.py`（PostToolUse 注入 `[PUSH-VERIFY]` 地面真相）+ AGENTS.md"完成声明必须有机器证据" | 汇报 push 必引 PUSH-VERIFY 行 |
| GRFal"总是提交不成功" | ①worker 说明书指向不存在的 vendored 脚本和 `--download-dir` 参数 ②JS 对 shell_command 返回值解构成逐字符对象 ③（worker 磨蹭先读文档后提交，Codex 自修为 submit-first） | `media-worker.toml` Step 4（全局脚本唯一路径+真实参数集）+ LESSONS 两行（禁解构/真实参数集） | 先 `--help` 确认参数 |
| 出完图不往回推送、通知躺队列等用户来问 | 完成通知被当回合终点；派发后不 wait_agent 静默收尾 | dispatch-protocol §5 重写（success=交付链起点：验图→对照goal→集成→交付；回合收尾前必查在途） | §5 |
| 数据边界闸门误拦正常工作窗口 / 个人素材曾误传公司 GRFal | 初版闸门把未登记窗口默认判 personal（Codex 已自修：按 `CODEX_HOME=.codex-personal` 判身份） | `~\.codex\hooks\block_grfal.py` + CLAUDE.md 最高优先级规则（普通 codex=work 默认放行） | 被误拦先核对 CODEX_HOME |

| LESSONS 注入了也照犯（上下文里有≠执行时想起） | 规则离动作太远：开工注入一整墙，写第 50 条命令时早被稀释 | ①`~\.codex\hooks\cmd_lint_gate.py`（PreToolUse）：高频机械坑正则表，执行前 deny+喂正确写法+自动记 REPEAT_LOG；②`~\.codex\hooks\inject_relevant.py`（UserPromptSubmit）：按消息关键词精准召回 LESSONS/RECIPES/FIXLOG 相关 2-3 条注入眼前 | 被 LINT-GATE 拦=按提示改写；某规则周再犯≥3 → 加进 cmd_lint_gate.py RULES 表 |

## 相关入口

- 规则卡（每会话注入）：`errata\LESSONS.md` · 配方卡：`RECIPES.md`
- 协议真源：`~\.claude\skills\x3-media\references\dispatch-protocol.md`（改完需 cp 同步 `~\.agents\` 侧）
- hooks 注册表：`~\.codex\hooks.json`（新 hook 需在 TUI `/hooks` 信任一次）

## 2026-10-30 所有GUI统一SOP

- 症状：只靠上下文提醒导致GUI试坐标、局部验收、无证据报完成。落点：`KB/方法论/GUI开发与验收SOP.md`（唯一入口）+ `tools/gui_sop.py` + 两端 `gui-implementation-sop` 薄技能及全局CLAUDE路由。
- 新门禁先观察，独立回归后只启用已验收脚本SHA；代码变动自动退观察。33项行为回归及独立复验通过；任意脚本/视觉语义存在明确边界，不能宣称绝对覆盖。
- 当前宿主激活未完成：真实当前/新agent探针均未拦，不能报门禁生效；沿用上文 `/hooks` 正式信任要求，激活后必须再跑真实探针。证据和回滚备份索引：`D:/gui_sop_setup_20261030_114545/verification.json`。
