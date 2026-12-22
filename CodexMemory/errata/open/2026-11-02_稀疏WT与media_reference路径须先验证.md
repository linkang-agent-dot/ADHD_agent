# 稀疏WT与media reference路径须先验证

- 日期：2026-11-02
- 现象：恢复后读取type-general.md及WT的.claude/skills/displaykey/SKILL.md报不存在
- 根因：沿用逻辑路径未先验证实际文件；通用type无该文件且WT稀疏未检出旧目录
- 处理：后续先rg --files定位真实引用；displaykey用git show读HEAD实际.agents路径，general按成功原任务及协议执行
- 状态：已修正
