# PowerShell 单引号参数内夹 ASCII 单引号导致 handoff 参数断裂

- 日期：2026-08-14
- 现象：subagent_handoff checkpoint 的 --message 被内部 ASCII 单引号截断，后半句被解析成额外参数。
- 根因：命令外层用单引号包裹消息，消息正文又包含 ASCII 单引号。
- 处理：移除正文内部 ASCII 单引号，或改用不冲突的引号/参数传递方式后重跑。
- 状态：已修正

- 再犯 2026-08-14：handoff --message 使用单引号包裹，消息正文又含单引号，后半段被解析为额外参数。

- 再犯 2026-08-17：checkpoint message 内含单引号包围的英文短语，命令被拆成额外参数

- 再犯 2026-08-27：subagent_handoff checkpoint报unrecognized arguments，中文消息后半段被拆成独立参数

- 再犯 2026-09-01：subagent_handoff checkpoint 的 message 被PowerShell提前截断，后半段被识别为额外参数
