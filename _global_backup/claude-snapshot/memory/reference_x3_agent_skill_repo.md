---
name: reference-x3-agent-skill-repo
description: GitLab skills/ 群组里 X3 岗位技能仓 skills/x3/agent_skill（含前任数值策划交接 KB、x3-drop-map 投放地图、x3-port-system 搬运流程）+ BA 运营 skill 集合的入口；和 x3-project 仓内 skill 是两套，盘 skill 时两边都要扫
metadata:
  node_type: memory
  type: reference
  originSessionId: 4b567d8c-e6f8-4f82-a8a3-5cf2d4bbe986
  modified: 2026-09-23T06:53:14.745Z
---

# X3 岗位技能仓：GitLab `skills/x3/agent_skill`（project id 4458）

**和 `C:\x3-project` 仓内的 `.claude/skills` 是两套东西**。2026-09-23 盘点 x3-project 时只扫了仓内那套（见 KB `方法论\X3工程仓_skill与AIDocs盘点_20260923.md`），这套漏了。

## 是什么
- 公司 GitLab 有一个 `skills/` 群组，按项目/岗位分子群组（`skills/x3` `skills/x2` `skills/p2` `skills/bi` `skills/ba` `skills/qa` `skills/sre` …），2026-09 仍在活跃提交（多人，master 分支默认）。
- `skills/x3/agent_skill` = X3 岗位技能库，按岗位分目录：`gd/`（策划，~45 个）`qa/` `programmer/` `server/` `client/` `UX/`（L0~L2 分层 + T_ 工具）`Tools/` `x3-port-system/`。根 `SKILL.md` 是路由索引，规则=一次只读一个岗位子索引。
- 官方装法：`git clone git@git.tap4fun.com:skills/x3/agent_skill.git ~/.claude/skills/agent-skill-x3`。**本机截至 2026-09-23 未克隆**。

## 对数值策划最值钱的三块（`gd/` 下）
1. **`gd/kb-x3-数值/`** = 前任数值策划（吴瞻蔚，2026-05~07）离职交接知识库快照（2026-07-09）：`references/X3速查.md`（IAP 定价锚/推币机 ID/排期语义/英雄口径）、`references/刷表防翻车.md`（双轨刷表/Reward 硬规则/礼包五表链/WPS COM 坑）、`成长线手册/`、`05-投放地图/`、49 篇数值体系文档；海妖×酒馆联动/联盟 IPO/塞拉菲娜/抢车位的开发总文档。⚠️ 是快照，引用任何数值前先读 gdconfig tsv 源头。
2. **`gd/x3-drop-map`** = X3 投放地图（价值/坑深/时间轴/惯例/实况五层）查询与回写。和我们的 R:x3_roi_valuation、`tools\x3_item_drop_map.py` 同一问题域，**口径要对一次再用**。
3. **`gd/numerical-gate-check` / `numerical-design-decision` / `growth-line-audit` / `design-config-audit` / `version-regression-diagnosis` / `data-query-loop` / `feature-data-regression`** = 数值交付前独立重算、养成线体检、刷完表对策划案审计、版本指标下降归因、取数口径闭环。和我们的 task-checker / data_analysis_must_check 重叠，可借清单。

## 其他值得知道的
- **`x3-port-system/`** = X2→X3 搬运标准流程（源自 30 小时推币机搬运复盘）：摸 X2 现状→建总文档→拆子系统卡→逐个落地→切 session 续接；自带换算锚点表（1$=500 钻、VIP 点=美元×500、价位档 115=$99.99/116=$49.99 顺序反）。和我们的 W:p2_to_x3_asset_port / P:x3_digkeys_porting 同题。
- `gd/x3-config-loop`（gdconfig 双轨刷表循环，**注意它还按 xlsx+tsv 双轨写，我们 09 月已只改 tsv**）、`gd/x3-gd-bug-triage`（Jira 单→策划范畴分诊）、`gd/igame-auto-deploy`（Sheet 驱动批量上活动，和我们 igame-actv 同题）、`gd/igame-mail-sender`。
- `qa/test-env-prepare-x3` 源在这（我们已装）；`qa/x3-dlc-update` 发 DLC；`server/x3-svr-hotfix` gold 热更全流程。
- `.cursor/skills/` 下通用工具（gws-cli 13 个为 submodule，只读）。

## 同群组另一个相关仓：`skills/ba/ops-skills`（id 4693，2026-09-16）
BA 商业化运营自研 skill 集合，8 个：`ba-activity-excavator`（活动考古）`ba-config-modifier`（配置修改）`ba-data-regression`（数据回归）`ba-value-audit`（数值核对）`ba-redbold-audit`（红粗对比）`ba-version-diff-audit`（版本 diff 审计）`ba-jenkins-build` `ba-daily-briefing`。无 README。

## 查法
```
curl -H "PRIVATE-TOKEN: $GITLAB_TAP4FUN_TOKEN" "https://git.tap4fun.com/api/v4/groups/skills/projects?include_subgroups=true&per_page=100&order_by=last_activity_at"
# 读单文件：/projects/4458/repository/files/<url-encoded path>/raw?ref=master ；python 输出加 PYTHONUTF8=1 否则 gbk 报错
```
关联 [[reference_x3_project_repo]] · [[reference_x3_aidocs_index]] · [[reference_x3_roi_valuation]]

## 2026-09-23 盘点结果（详情见 KB 第四节）
KB `KB\方法论\X3工程仓_skill与AIDocs盘点_20260923.md` §四（master@cff4caf）：gd 39 个顶层 skill 全表 + 前任 KB 接管地图 + 10 条口径冲突 + port-system 对比。
- 前任 KB 先读 3 份（都在 `gd/kb-x3-数值/`）：`references/X3速查.md`（信息最密）→ `05-投放地图/00-投放地图总览.md`（坑深/时间轴/持有缺溢，我们没有）→ `references/离职交接-吴瞻蔚_X3版.md`（遗留 X3NEW-1089、X3NEW-559）。
- ☠ 冲突 1：他们把万能传奇信物估 5000 钻、传奇技能书估 1000 钻，我们按货架是 $2=1000 钻 / 500 钻，以 R:x3_roi_valuation 为准。
> 🔴 2026-09-23 口径未统一：万能传奇信物 52003 单价在 memory 里有三个值——**1000 钻**（reference_x3_roi_valuation §十五 货架 0.5 个/$ = $2/个；reference_x3_flashsale_config 工具锚；reference_x3_agent_skill_repo「冲突 1」）/ **5000 钻**（reference_x3_roi_valuation §一 四道具交叉验证 = 官方价值表面值；reference_x3_progression_delivery_channels 荣耀牌店反推）/ **10000 钻**（numerical-manual 道具表：荣耀牌=100 钻 ⇒ 1 万钻）；另有备注锚 8000；用前现查：GSheet 道具价值表 52003 行（面值）+ `KB\方法论\tools\x3_pack_rate_compare.py` 的 UNIT 锚 + 纯售卖包实付单价，报数时写明用的哪本账；详见 skill `x3-reskin-port` SKILL.md（换皮数值章节）
- ☠ 冲突 2：投放地图把 Item col35 当第二估值源，还要求回写 col35；我们判定 col35 不能算 ROI（§七），别照做。
- ☠ 冲突 3：刷表 xlsx+tsv 双轨、gdconfig 可直推 dev、路径指老仓，全部作废，以我们只改 tsv + 走 MR 为准。TT=6 周锚 09-23 读代码定案=**前任对**（锚=开服周 UTC 周日 00:00，M 取 0~7），R:x3_timecycle 已改精确口径。
- ☠ gd 下多数 skill 的 `kb/…/_X3项目速查.md` 链接是断的（真文件在 `gd/kb-x3-数值/`）；numerical-gate-check 原样跑什么也查不到。
- port-system 最值得借的 2 个闸门：①「X2 现状摸底结论」没写完不许拆子系统；② 每个子系统一张四栏卡（源头坐标 / 换算倍率+依据 / 待确认机制先读 X3 代码 / X3 落点），一个子系统一个 session。
- 结论：**整仓不装**（链接断、老仓路径、同名 skill 已分叉会抢触发），按文件读；可借 `gd/design-config-audit/scripts/content_diff.py`、`UX/L2_x2_to_x3_reskin/references/x3_reskin_mapping.tsv`。
