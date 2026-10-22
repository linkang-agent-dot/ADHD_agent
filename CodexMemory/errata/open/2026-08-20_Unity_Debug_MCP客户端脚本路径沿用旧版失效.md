# Unity Debug MCP客户端脚本路径沿用旧版失效

- 日期：2026-08-20
- 现象：当前PackageCache内旧Skill\\scripts\\client.py路径不存在，MCP ping未执行
- 根因：沿用会话摘要中的旧路径，未先按当前插件包文件清单确认client.py实址
- 处理：先在当前com.tfw.unity-editor-debug-mcp包内用rg --files定位client.py，再按实址调用
- 状态：已修正
