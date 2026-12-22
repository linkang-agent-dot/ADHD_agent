# 非锥稀疏漏检出gitattributes导致Text合并冲突

- 日期：2026-11-17
- 现象：MR更新目标df后，merge-tree显示Text冲突；check-attr却显示tsv3way，物理两份gitattributes均不存在
- 根因：复用旧稀疏patterns时缺根及gdconfig的gitattributes，check-attr读取index产生假绿
- 处理：实际merge前补两份attributes及导表data稀疏路径，日志确认tsv_merge_pro按key自动完成15项；双向丢行审计2表零丢行，继续全量导表后提交
- 状态：已修正
