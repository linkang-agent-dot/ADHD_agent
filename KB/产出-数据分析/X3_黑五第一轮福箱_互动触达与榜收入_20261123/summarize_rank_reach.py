import json,sys
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
players=sorted([r for r in load('bf_opens') if r['opens']>=2500],key=lambda r:-r['opens'])
raw=load('rank_reach_raw');assert len(raw)<=42
logs={r['user_id']:r for r in raw};assert len(logs)==len(raw)
paid={r['user_id']:r for r in load('bf_payments')}
out=[]
for i,p in enumerate(players,1):
    r=logs.get(p['user_id'])
    out.append(dict(rank=i,user_id=p['user_id'],opens=p['opens'],box_rev=paid.get(p['user_id'],{}).get('box_rev',0),observed=r is not None,clicks=r['clicks'] if r else None,click_days=r['click_days'] if r else None,first_click=r['first_click'] if r else None))
assert len(out)==42 and len({r['user_id'] for r in out})==42
observed=[r for r in out if r['observed']];clicked=[r for r in observed if r['clicks']>0]
summary=dict(players=42,observed=len(observed),clicked=len(clicked),observed_no_click=len(observed)-len(clicked),unobserved=42-len(observed),clicks=sum(r['clicks'] for r in clicked),min_confirmed_reach=len(clicked)/42,observed_reach=len(clicked)/len(observed) if observed else None,top20_clicked=sum(r['rank']<=20 for r in clicked),top20_observed=sum(r['rank']<=20 for r in observed),clicked_box_rev=sum(r['box_rev'] for r in clicked),all_box_rev=sum(r['box_rev'] for r in out))
for a,b in [(1,3),(4,10),(11,20),(21,42)]:
    group=[r for r in out if a<=r['rank']<=b]
    summary[f'rank{a}_{b}']=dict(n=len(group),observed=sum(r['observed'] for r in group),clicked=sum(bool(r['clicks']) for r in group),clicks=sum(r['clicks'] or 0 for r in group))
result={'summary':summary,'rank_order_note':'第34/35同为4080积分，正式先后未核；按消费409.72/459.73区分，两人分别点击2/5次。','rows':out}
(ROOT/'rank_reach_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
lines=[result['rank_order_note'],'排名 | 福箱消费USD | 入口点击次数 | 点击天数 | 日志覆盖']
for r in out:
    rank_label='34–35（同分）' if r['rank'] in (34,35) else str(r['rank'])
    lines.append(f"{rank_label} | {r['box_rev']:.2f} | {r['clicks'] if r['observed'] else '未采到'} | {r['click_days'] if r['observed'] else '—'} | {'有' if r['observed'] else '无'}")
(ROOT/'榜上42人_互动入口触达.txt').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n\n'+'\n'.join(lines),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2));print('\n'.join(lines))
