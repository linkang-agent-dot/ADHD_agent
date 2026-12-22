# x3-media 任务初始状态写成 queued 导致 worker 跳过

- 日期：2026-08-11
- 任务：并行生成赛米拉两张高级纪念卡卡面
- 现象：两个 media-worker 均立即返回 `skipped`，任务 JSON 保持未执行。
- 根因：主 agent 沿用了错误的 `queued` 状态；x3-media 当前派发协议要求初始状态为 `pending`。
- 处理：将两个任务状态改为 `pending`，使用同一 task_id 重新唤起 worker；后续严格按 SKILL.md 派发流程建任务。
- 状态：已修正

- 再犯 2026-08-13：三份pending任务刚写入后在spawn前被本地钩改成running且无server_task_id，media-worker接管时判定非pending直接skipped。

- 再犯 2026-08-31：按x3-media派发新media-worker时，子代理在接管任务前因Selected model is at capacity直接失败，task仍为pending

- 再犯 2026-11-21：收口读取JSON发现模型入口待定位，未查DOM就向用户说详情在显示旧提示

- 再犯 2026-12-08：报告生成曾将 linked.ack 当数值状态而触发断言
