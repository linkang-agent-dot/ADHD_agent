# 动态纪念卡未在首次派发前加载赛米拉定版任务

- 日期：2026-08-11
- 任务：基于柳柳两张高级卡面制作动态卡资源
- 现象：已存在赛米拉三条定版任务结构 `type=general + seadance + video_params + 同图首尾 + trim_3s`，主 agent 却先走新的通用 `game_video` 结构，直到用户要求复查后才找到旧任务。
- 根因：一是检索优先级错误；只读泛化 type 文档，没有在首次派发前查询同类成功先例。二是把 task JSON / history / success 状态这种“单次应用运行标记”误当成了知识沉淀；它们只能作证据，不能替代对成功条件、参数结构、验收标准和失败分流的提炼。
- 处理：新增 `templates/dynamic_memorial_card_task.json`；在 x3-media 类型路由与 Gotcha 15f 中把动态纪念卡模板置于 `game_video` 之前；KB 方法论新增“唯一开工模板”，强制首次提交前读取模板。原 task/history 只保留为来源证据，不再承担知识入口职责。
- 状态：已修正

- 再犯 2026-10-30：本task已写success和history后，校验全量history遇旧行Invalid escape导致收尾checkpoint未执行

- 再犯 2026-10-31：续接皮肤选型查询时未从User环境加载DATAIN_API_KEY，且猜测type-general.md路径不存在。

- 再犯 2026-11-09：核验本任务history追加时全表json.loads遇历史行Invalid escape

- 再犯 2026-11-09：校验本次history追加行时遍历解析全历史遭遇既有Invalid escape

- 再犯 2026-11-09：fr L03已写success，收口验history对全历史json.loads遇旧行非法反斜杠报错。

- 再犯 2026-11-19：完成task与append后逐行json.loads查重时，history旧行含非法反斜线转义报JSONDecodeError
