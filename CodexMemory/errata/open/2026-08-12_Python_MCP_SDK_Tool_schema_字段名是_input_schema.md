# Python MCP SDK Tool schema 字段名是 input_schema

- 日期：2026-08-12
- 现象：通过 mcp ClientSession.list_tools 读取 Tool.inputSchema 报 AttributeError
- 根因：当前 Python MCP SDK 的 Pydantic 模型使用 snake_case 字段 input_schema
- 处理：改用 Tool.input_schema；调用前先按当前 SDK 对象字段读取
- 状态：已修正
