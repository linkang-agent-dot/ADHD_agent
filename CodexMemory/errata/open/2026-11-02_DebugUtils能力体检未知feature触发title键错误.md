# DebugUtils能力体检未知feature触发title键错误

- 日期：2026-11-02
- 现象：capabilities check --feature editor_mcp报KeyError title，但21891 ping真实成功
- 根因：调用的feature标识未对应当前工具功能表且错误封装缺title
- 处理：不据体检异常认定桥不可用，读取当前功能表后使用真实feature；以已授权工程ping和批量状态探针确认
- 状态：已修正

- 再犯 2026-11-04：capabilities check传未登记editor_debug，脚本KeyError title

- 再犯 2026-11-12：capabilities check --feature editor_mcp返回KeyError title

- 再犯 2026-11-20：check --feature editor_mcp输出KeyError title，未生成能力报告

- 再犯 2026-11-24：capabilities.py check --feature editor_mcp抛KeyError title，尚未连接或改变Editor

- 再犯 2026-11-24：capabilities check --feature editor_mcp报KeyError title，之前共享桥只读preflight正常返回
