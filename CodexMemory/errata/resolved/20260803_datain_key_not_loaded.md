# Datain 用户级 API Key 未自动加载到当前进程
- 日期：2026-08-03
- 任务：查询 X3 2026-08-02 大盘总收入与付费人数
- 现象：`query_game.py -c query` 首次报 `请在当前系统的环境变量中设置 DATAIN_API_KEY`；但用户级环境变量实际已设置，手动从 User scope 加载到当前 PowerShell 进程后查询成功。
- 初判根因：当前工具进程启动时未继承用户级环境变量；后续查数前应同时检查 Process 与 User scope，并在不回显密钥的前提下加载。
- 状态：open

---
## 复核结论（2026-08-03，Claude 巡检）
- double-check：**成立**。独立佐证=Claude 侧当天调用 query_game.py 同样需要手动 `[Environment]::GetEnvironmentVariable('DATAIN_API_KEY','User')` 加载（无头/工具子进程不继承 User 域环境变量，通用现象非 Codex 特有）。
- 解决方案：查询前从 User scope 显式加载到进程环境（不回显密钥）。
- 写入位置：`datain-skill/SKILL.md` 「配置与鉴权」节尾新增护栏（Junction 一处改两边生效）。
- 状态：resolved

- 再犯 2026-08-24：直接调用query_trino.py提示未检测到DATAIN_API_KEY

- 再犯 2026-09-01：query_trino.py 连接超时时 requests 异常包含带 api_key 查询参数的完整URL，原样输出会泄露凭证

- 再犯 2026-10-29：x3_dlc_adoption.py 查询 4690/3933 拉取率时，当前进程未检测到 DATAIN_API_KEY 并 exit1。

- 再犯 2026-11-03：get_game_info预检提示缺DATAIN_API_KEY，当前进程未继承变量，但Windows User级已有密钥。

- 再犯 2026-11-16：手动运行黑五日报提示DATAIN_API_KEY缺失，User级实际存在

- 再犯 2026-12-02：首轮 SHOW COLUMNS 因无头工具进程未继承 DATAIN_API_KEY 退出；批量取数时 CTE 的 full 列解析失败。
