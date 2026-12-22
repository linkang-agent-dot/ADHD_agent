import json,re,sys
from collections import defaultdict
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
players=load('rank_reach_summary')['rows'];uid={r['user_id'] for r in players}
tap=defaultdict(int);drag=defaultdict(int);go=defaultdict(int)
for r in load('rank_preview_paths'):
    if r['win']!='UIActvCrafting':continue
    if r['path']=='HeroClubQtePreview/Window/QteLayer/TouchCatcher':
        if r['typ']=='D':tap[r['user_id']]+=r['n']
        if r['typ']=='G':drag[r['user_id']]+=r['n']
    if r['path']=='HeroClubQtePreview/Window/Lock/BtnGo' and r['typ']=='C':go[r['user_id']]+=r['n']
unlocks=defaultdict(dict);alllogs=[]
for p in sorted((ROOT/'unlock_logs').glob('????????.jsonl')):
    for ln in p.read_text(encoding='utf-8').splitlines():
        r=json.loads(ln);m=re.search(r'UID\[(\d+)\].*heroCfgID:1047, layer:(\d+), costItemID:(\d+), costItemCount:(\d+)',r['line'])
        if m and m[1] in uid:
            entry=dict(user_id=m[1],layer=int(m[2]),item=int(m[3]),count=int(m[4]),time=r['timestamp'])
            unlocks[m[1]][int(m[2])]=entry;alllogs.append(entry)
skin=defaultdict(list)
for r in load('rank_skin_unlocks'):
    if r['asset_id']=='HeroSkin_104703' and r['change_type']=='1':skin[r['user_id']].append(r['created_at'])
rows=[]
for r in players:
    u=r['user_id'];layers=unlocks.get(u,{})
    rows.append(dict(rank=r['rank'],user_id=u,box_rev=r['box_rev'],entry_clicks=r['clicks'],observed=r['observed'],qte_taps=tap.get(u,0),qte_drags=drag.get(u,0),go_clicks=go.get(u,0),supreme_skin_confirmed=bool(skin.get(u,[])),skin_times=skin.get(u,[]),layer2_confirmed=2 in layers,layer3_confirmed=3 in layers,unlock_events=list(layers.values())))
entered={r['user_id'] for r in rows if r['entry_clicks']}; touched=set(tap)|set(drag); touched={u for u in touched if tap[u] or drag[u]}
assert touched<=entered and set(go)<=entered
queries=json.loads((ROOT/'unlock_logs'/'queries.json').read_text(encoding='utf-8'))
assert len(queries['days'])==11 and all(d['exit']==0 and d['lines']<1000 for d in queries['days'])
s=dict(players=42,entered=len(entered),qte_touch_users=len(touched),qte_tap_events=sum(tap.values()),qte_drag_events=sum(drag.values()),qte_touch_rate_among_entered=len(touched)/len(entered),go_users=len(go),go_events=sum(go.values()),supreme_skin_users=len(skin),layer2_users=sum(r['layer2_confirmed'] for r in rows),layer3_users=sum(r['layer3_confirmed'] for r in rows),any_extra_layer_users=sum(r['layer2_confirmed'] or r['layer3_confirmed'] for r in rows),both_extra_layer_users=sum(r['layer2_confirmed'] and r['layer3_confirmed'] for r in rows),unlock_event_count=len(alllogs),unlock_logs_to=max(d['to_time'] for d in queries['days']),all_confirmed_skin_times=sorted(t for ts in skin.values() for t in ts),unlock_ranks=[r['rank'] for r in rows if r['layer2_confirmed'] or r['layer3_confirmed']])
out={'summary':s,'rows':rows,'unlock_events':alllogs,'limits':['QTE的D行是实际触摸输入，因控件使用PointerDown/Up而非Click才记D，不能视为无效点击；不证明完整剧情通关。','Go按钮在预览停点、视频结束或加载失败时都可能显示，不将其当作完整观看证据。','解锁成功日志是heroCfgID1047的永久置位证据；无记录写未见确认，不能当未解锁快照。','预览操作窗截至11/23 08:00；解锁核对包含结算后至日志截止的进展。','34/35同积分，消费409.72与459.73区分，先后未核。']}
(ROOT/'rank_interact_unlock_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['排名 | 入口次数 | QTE触摸次数 | 去开福箱次数 | 至尊皮/层1已确认 | 层2已确认 | 层3已确认']
for r in rows:
    rank=str(r['rank']) if r['rank'] not in (34,35) else f"34–35（消费{r['box_rev']:.2f}）"
    state=lambda x:'已确认' if x else '未见确认'
    lines.append(f"{rank} | {r['entry_clicks'] if r['observed'] else '未采到'} | {r['qte_taps'] if r['observed'] else '未采到'} | {r['go_clicks'] if r['observed'] else '未采到'} | {state(r['supreme_skin_confirmed'])} | {state(r['layer2_confirmed'])} | {state(r['layer3_confirmed'])}")
(ROOT/'榜上42人_预览交互与解锁.txt').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n\n'+'\n'.join(lines)+'\n\n'+'\n'.join(out['limits']),encoding='utf-8')
print(json.dumps(s,ensure_ascii=False,indent=2));print('\n'.join(lines))
