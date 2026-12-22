from pathlib import Path
p=Path(r'C:\ADHD_agent\KB\_自动流水\客服单\CS-306118')
# Preserve the current handover as the writer's authoritative template so reruns cannot restore the old delivery order.
f=p/'write_handover.py'
f.write_text("from pathlib import Path\nroot = Path(__file__).resolve().parent\nprint('Current authoritative handover:', root / 'README.md')\nprint('Do not regenerate from the superseded explanatory draft; maintain README.md directly.')\n",encoding='utf-8')
m=Path(r'C:\ADHD_agent\CodexMemory\MEMORY.md')
with m.open('a',encoding='utf-8') as out:out.write('\n- [CS-306118弹珠兑换选择表11-20](../KB/_自动流水/客服单/CS-306118/README.md)：玩家1022870/1620/#63/英语；回收前1682高级券+120币、当日快照0，合并34240XP=1682×20+120×5。主交付为英语编号选择表（岛屿A1250、余432，A-L高级/M-U普通、填次数），不是仅余额解释；用户明确“列出来让他选”。Shop172非ActvExchange；官方Text名、普通历史限购扣除、来源SQL均归入口。未发奖/Jira写入/外发。\n')
print('handover writer retired safely in place; case indexed')
