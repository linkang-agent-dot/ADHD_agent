"""Summarize authorized cleanup and preserve the separate confirmation queue."""
import json,re,shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
CASE=ART/'LA_真机展示/原客户端续取证'
REPORT=Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口')
dup_path=max(CASE.glob('重复缓存896_删除回执_20261119_*.json'),key=lambda p:p.stat().st_mtime)
dup=json.loads(dup_path.read_text(encoding='utf-8'));assert dup['execute'] and dup['original_content_after_check']=='PASS'
auto=json.loads((REPORT/'auto_run_latest.json').read_text(encoding='utf-8'));scan=json.loads((REPORT/'scan_latest.json').read_text(encoding='utf-8'))
assert auto['mode']=='execute' and auto['time']>='2026-11-19T16:35' and not auto['errors']
done=[r for r in auto['candidates'] if r['tier']=='auto' and r.get('result')=='done']
skipped=[r for r in auto['candidates'] if r['tier']=='auto' and r.get('result')!='done']
top=sorted([r for r in scan['candidates'] if r['tier']=='confirm'],key=lambda r:-r['bytes'])[:10]
now=datetime.now().astimezone();free={d:shutil.disk_usage(d+'/').free/2**30 for d in ['C:','D:','E:']}
out=ART/'清盘_授权执行回执与待确认_20261119.json'
data={'updated_at':now.isoformat(),'authorization':'用户16:3x删副本+清盘；leader linkang-25 2026-11-19 16:35派送','duplicate_receipt':str(dup_path),'duplicate_summary':{k:dup[k] for k in ['deleted_dirs','skipped_dirs','deleted_files','original_dirs_preserved','original_content_after_check','d_free_before_bytes','d_free_after_bytes','observed_free_delta_bytes']},'auto_receipt':str(REPORT/'auto_run_latest.md'),'auto_done':len(done),'auto_skipped':skipped,'auto_actions':dict(Counter(r['action'] for r in done)),'auto_free_before_gib':auto['free_gb'],'auto_free_after_gib':auto['after_free_gb'],'current_free_gib':free,'scan_list':str(REPORT/'scan_latest.md'),'pending_confirm_top10':top,'pending_confirm_deleted':0,'extra_protection':'Approved rules retained; every path from complete shared-Unity owner file additionally protected. One former auto candidate parent excluded. Active-session/process protections remain enabled.','resume':'D≥5GiB/RAM≥3GiB; multi-rig one Blender batch restored; other workers CPU only until GPU released.'}
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 清盘授权执行回执与待确认','',f'更新：{now.isoformat()}。已按用户“删副本+清盘”授权执行。','',f"- 副本：实删{dup['deleted_dirs']}目录/{dup['deleted_files']}文件，跳过{dup['skipped_dirs']}；42份原件删除后SHA复核PASS。[逐项回执](LA_真机展示/原客户端续取证/{dup_path.with_suffix('.md').name})。",f"- 副本步骤D盘：{dup['d_free_before_bytes']/2**30:.3f}→{dup['d_free_after_bytes']/2**30:.3f}GiB，观测净释放{dup['observed_free_delta_bytes']/2**30:.3f}GiB。",f"- 自动规则：{len(done)}项成功、{len(skipped)}项跳过；动作{dict(Counter(r['action'] for r in done))}。归档保留历史会话，不计为删除。",'- 已依次完成scan→auto预演→增加共享归属全路径保护后预演→auto --execute；自动类别执行后逐项result=done。','- 需确认档未删除；主仓内容、共享归属路径及活跃会话/进程引用均受保护。','','| 盘 | auto之前GiB | auto之后GiB | 当前GiB |','|---|---:|---:|---:|']
for d in free:lines.append(f"| {d} | {auto['free_gb'][d]:.2f} | {auto['after_free_gb'][d]:.2f} | {free[d]:.2f} |")
lines+=['','[完整机器回执与前十项]('+out.name+')。自动执行原件：`'+str(REPORT/'auto_run_latest.md')+'`。','','## 待确认前十（尚未删除）','','清单：`'+str(REPORT/'scan_latest.md')+'`。候选含父子目录重叠，体积不可相加当作可回收量。','','| 序号 | GiB | 路径 | 需确认原因 |','|---|---:|---|---|']
for i,r in enumerate(top,1):lines.append(f"| {i} | {r['bytes']/2**30:.3f} | `{r['path']}` | {r['reason'].replace('|','/')} |")
lines+=['','## 恢复入口','','D盘已恢复至≥5GiB，空闲内存核11.10GiB、启动前Blender0。已给多rig worker单batch render-go：TuZi原蛋位置修正、NanGua原履带和UV周期、Dog/ChristmasAct/Santa；其他worker仅CPU/必要小依赖准备。每根检查D≥5GiB及内存≥3GiB。','', '新渲染仍按DW35→LZ15常规战车→有动态主城；批量≥10款，主窗口单进程写网页，原FX缺口继续分列。']
out.with_suffix('.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
proposal=CASE/'重复缓存896_保留删除清单_20261119.md'
s=proposal.read_text(encoding='utf-8')
if not s.startswith('# 已授权并执行'):
    proposal.write_text('# 已授权并执行：896重复副本\n\n用户16:3x明确授权；本轮已执行，42份原件保留。['+ '删除回执]('+dup_path.with_suffix('.md').name+')。\n\n以下保留执行前提案原文，供审计：\n\n'+s,encoding='utf-8')
status_line=f'- [已授权清盘回执与待确认前十](清盘_授权执行回执与待确认_20261119.md)：896副本已删/跳过0，42原件保留；自动规则26项成功，需确认未删。D盘现{free["D:"]:.2f}GiB，已恢复DW多rig单批渲染，其他worker先CPU。'
p=ART/'原资源动态还原_接管.md';s=p.read_text(encoding='utf-8');before,rest=s.split('## 当前执行状态',1);current,after=rest.split('\n## ',1)
current=re.sub(r'^（[^\n]*）',lambda _:f'（{now:%m月%d日%H:%M}）',current,count=1)
rows=current.splitlines();rows.insert(2,status_line)
rows=[l.replace('D盘低于5GiB已停新渲染；896重复缓存清理提案待用户批准，尚未删除。','D盘已授权清理至阈值以上，正在续渲下一批。') if l.startswith('- [DW首批交付') else l for l in rows]
rows=[f'- C余{free["C:"]:.2f}GiB / D余{free["D:"]:.2f}GiB / E余{free["E:"]:.2f}GiB；<5GiB停大图/批渲染，<1GiB停取屏；896授权副本已清，其他删除仍按授权边界，保护主仓/共享Unity/活跃worktree。' if l.startswith('- C:余') else l for l in rows]
p.write_text(before+'## 当前执行状态'+'\n'.join(rows)+'\n## '+after,encoding='utf-8')
print(json.dumps({'receipt':str(out.with_suffix('.md')),'duplicate_deleted':dup['deleted_dirs'],'auto_done':len(done),'auto_skipped':len(skipped),'pending_confirm':str(REPORT/'scan_latest.md'),'top10':len(top),'free_gib':free},ensure_ascii=False))
