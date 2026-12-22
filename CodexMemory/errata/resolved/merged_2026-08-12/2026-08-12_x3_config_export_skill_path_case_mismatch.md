# X3 导表脚本沿用旧 `.Codex` 路径导致首次调用失败

- 日期：2026-08-12
- 任务：赛米拉纪念卡剧情正文修复后触发 X3 导表
- 现象：按旧规则路径调用 `C:\Users\linkang\.Codex\skills\x3-config-export\scripts\jolt_verify.py`，文件不存在。
- 根因：当前 Codex skill 真路径为 `C:\Users\linkang\.agents\skills\x3-config-export\scripts\jolt_verify.py`；未先解析可用 skill 路径。
- 处理：改用 `.agents\skills` 下脚本成功触发 Jenkins #2652。
- 防复发：执行 skill 附带脚本时以本轮 Skills 清单中声明的根路径为准，不抄旧 memory 中的 `.Codex\skills` 路径。
- 状态：open

- 再犯 2026-08-13：直接调用C:\Users\linkang\.agents\skills\x3-config-export\scripts\safe_tsv_edit.py报文件不存在

- 再犯 2026-08-13：直接调用 scripts/append_texts.py，实际 skill 仅提供完整性和泄漏审计脚本，命令失败。

- 再犯 2026-08-25：直接调用 x3-config-export/scripts/x3_dk_registry_check.py 报文件不存在

- 再犯 2026-08-26：调用C:\Users\linkang\.Codex\skills下脚本报文件不存在

- 再犯 2026-08-27：调用 C:\Users\linkang\.agents\skills\x3-config-export\scripts\pre_push_check.py 报文件不存在。

- 再犯 2026-09-01：调用 C:\Users\linkang\.agents\skills\x3-config-export\scripts\x3_safe_change.py 报文件不存在

- 再犯 2026-09-01：按旧摘要调用 C:\Users\linkang\.Codex\skills\x3-config-export\scripts\jolt_verify.py，Test-Path 为 False

- 再犯 2026-11-04：Read .agents/skills/x3-config-merge/SKILL.md failed: path absent

- 再犯 2026-11-06：读取.agents/skills/x3-config-review/SKILL.md不存在
