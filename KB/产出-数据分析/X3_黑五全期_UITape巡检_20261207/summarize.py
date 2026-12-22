from pathlib import Path
import csv,json
root=Path(__file__).resolve().parent
ev=root/'evidence'
phase=('w1','w2','w3')
def load(f,optional=False):
    p=ev/(f+'.json')
    if optional and not p.exists(): return []
    b=json.loads(p.read_text(encoding='utf-8'))
    assert len(b['data'])==b['row_count'],str(p)
    return b['data']
def csv_out(f,rows):
    if not rows: return
    with (root/f).open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.DictWriter(out,list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def check_metrics(rows):
    for r in rows:
        assert r['taps']>=r['dead_taps']+r['rejects']>=0
        assert r['dead_rows']<=r['win_rows'] and r['hitch_rows']<=r['win_rows'] and r['rage_rows']<=r['win_rows']
        for n,d,p in [('dead_taps','taps','dead_tap_pct'),('rage_rows','win_rows','rage_row_pct'),('hitch_rows','win_rows','hitch_row_pct')]:
            if r[d]:
                assert abs(r[n]*100/r[d]-r[p])<=0.005001,(r,n,d,p)
screens=[dict(phase=ph.upper(),**r) for ph in phase for r in load('03_screens_os_'+ph)]
check_metrics(screens)
csv_out('screen_metrics.csv',screens)
S={(r['phase'],r['win'],r['os']):r for r in screens}
a={r['cfg']:r for r in load('02_activity_instances_full')}
t=load('01_exact_tabs_full')
extra=load('05_extra_entries_full',True)
x={r['cfg']:r for r in extra}
mapping=list(csv.DictReader((root/'activities.tsv').open(encoding='utf-8'),delimiter='\t'))
assert len({r['cfg'] for r in mapping})==len(mapping)
cfg_list=[]
for i,r in enumerate(mapping,1):
    k=r['cfg']
    s=a.get(k,{})
    add=x.get(k,{})
    c=[v for v in t if v['cfg']==k]
    line=dict(r)
    line.update({
        '已查': ('是' if i<=38 or extra else '否'),
        '观测参与服数':s.get('servers',add.get('activity_servers')),
        '实例最早开始_北京':s.get('first_instance_start',add.get('first_instance_start')),
        '实例最晚结束_北京':s.get('last_instance_end',add.get('last_instance_end')),
        '页签手动点击':sum(v['tabs'] for v in c if v['src']=='click') if i<=38 else add.get('clicked'),
        '页签总行':sum(v['tabs'] for v in c) if i<=38 else add.get('tab_events'),
        '页签首次_北京':min((v['first_seen'] for v in c),default=add.get('first_tab')),
        '页签末次_北京':max((v['last_seen'] for v in c),default=add.get('last_tab')),
    })
    cfg_list.append(line)
csv_out('activity_coverage.csv',cfg_list)
entries=sum(r['已查']=='是' for r in cfg_list)
with_part=sum(bool(r['观测参与服数']) for r in cfg_list)
with_tab=sum(bool(r['页签总行']) for r in cfg_list)
cfgout=[]
for ph in phase:
    q='07_active_cfg_match_'+ph
    exact=load(q,True)
    if exact or (ev/(q+'.json')).exists():
        cfgout.extend(dict(phase=ph.upper(),mode='instance_envelope',**r) for r in exact)
    else:
        cfgout.extend(dict(phase=ph.upper(),mode='phase_only',**r) for r in load('04_matched_cfg_'+ph,True))
if cfgout:
    check_metrics(cfgout)
    csv_out('cfg_matched_metrics.csv',cfgout)
names={r['cfg']:r['模块'] for r in mapping}
nodes=[]
for p in sorted(ev.glob('06_hotspots*.json')):
    for row in load(p.stem):
        nodes.append({'取样':p.stem.removeprefix('06_hotspots_'),**row})
csv_out('hotspots.csv',nodes)
focus=[
('W1','UIActvCrafting','福箱'),('W1','UIActvWishingPool','许愿池'),('W1','UIActvSavingCard','省省卡'),('W1','UIActvFlashSale','限时抢购'),
('W1','UIActvVoyage','大富翁'),('W2','UIActvVoyage','大富翁'),('W3','UIActvVoyage','大富翁'),
('W1','UICardBookFestival','鉴藏册'),('W2','UICardBookFestival','鉴藏册'),('W3','UICardBookFestival','鉴藏册'),
('W2','UIDigKeys','深渊探宝'),('W2','UIDigKeysShop','挖孔兑换店'),
('W2','UIActivityFishGame','钓鱼主界面'),('W2','UIFishBasket','鱼篓'),
('W2','UICombinationPack','通用组合礼包窗'),
('W3','UISlotMachine','星辰命运轮'),('W3','UIActvResignLogin','签到复用页'),
('W2','UIActvMainPanel','活动中心'),('W3','UIActvMainPanel','活动中心'),
]
def pct(r,p):
    return '—' if r[p] is None else str(r[p])+'%'
def row(ph,win,name):
    z=[S.get((ph,win,os)) for os in ('android','ios')]
    if None in z:return ''
    ar,ir=z
    vals=[f"{ar[k]:,} / {ir[k]:,}" for k in ('users','win_rows','taps')]
    return '| '+' | '.join([ph,name,*vals,*[pct(ar,k)+' / '+pct(ir,k) for k in ('dead_tap_pct','rage_row_pct','hitch_row_pct')]])+' |'
table='\n'.join(filter(None,(row(*q) for q in focus)))
cfg_table=[]
for k in ('101047','105017','108502','10072106','103791','106113','102815','102816','102817','102818','101049','101051','101412'):
    s=a.get(k,{})
    c=[r for r in t if r['cfg']==k]
    inst=(s['first_instance_start'][5:16]+' → '+s['last_instance_end'][5:16]) if s else '两路无样本' if not c else '参与未观测'
    cfg_table.append(f"| {names[k]} | {k} | {s.get('servers','—')} | {inst} | {sum(r['tabs'] for r in c if r['src']=='click'):,} |")
md=(root/'template.md').read_text(encoding='utf-8')
md=md.replace('[SCREEN_ROWS]',table).replace('[CFG_ROWS]','\n'.join(cfg_table))
md=md.replace('[ENTRIES]',str(entries)).replace('[PART]',str(with_part)).replace('[TABS]',str(with_tab))
(root/'README.md').write_text(md,encoding='utf-8')
print("verified",len(screens),"screen aggregates,",len(cfgout),"attribution aggregates,",entries,"activity cfg checks,",len(nodes),"node aggregates")
