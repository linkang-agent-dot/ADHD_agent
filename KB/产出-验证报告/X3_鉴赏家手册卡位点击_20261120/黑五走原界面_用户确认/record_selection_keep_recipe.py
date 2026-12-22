from pathlib import Path
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');raw=p.read_bytes();text=raw.decode('utf-8')
needle='同步卡包选册、回收币按册配置。'
decision='用户16:26确认保持选册同步副作用：看哪本，通用卡包入口及相关红点跟哪本，不提修复MR（!5953 note903959 / !5954 note903960）。'
if decision not in text:
    assert text.count(needle)==1 and p.read_bytes()==raw
    p.write_bytes(text.replace(needle,needle+decision).encode('utf-8'))
print('selection keep decision recorded in existing recipe; no additional recipe card')
