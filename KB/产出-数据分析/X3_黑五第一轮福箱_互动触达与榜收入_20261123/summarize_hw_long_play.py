import sys,json,collections
from datetime import datetime,timedelta
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
def dt(t):return datetime.fromisoformat(t)
raw=load('hw_long_video_events');checks=load('hw_long_video_count')
assert len(raw)==sum(r['n'] for r in checks) and len(raw)<50000
assets=load('hw_rank_skin_unlocks');ranked=sorted([r for r in load('hw_opens') if r['opens']>=2500],key=lambda r:-r['opens'])
rank={r['user_id']:i for i,r in enumerate(ranked,1)}
owned={}
for r in assets:
    if r['asset_id']=='HeroSkin_104203' and r['change_type']=='1' and r['created_at']<'2026-10-26 16:00:00':
        owned[r['user_id']]=min(owned.get(r['user_id'],r['created_at']),r['created_at'])
assert len(owned)==20
events=[];excluded=[]
for r in raw:
    layer=next((i for i,k in enumerate(['drink','whisper','intimate'],1) if '_interact_'+k in r['path']),None)
    if r['user_id'] not in owned or dt(r['created_at'])<dt(owned[r['user_id']]) or layer is None:
        excluded.append(r);continue
    events.append(dict(r,layer=layer,hours_after_skin=(dt(r['created_at'])-dt(owned[r['user_id']])).total_seconds()/3600))
success=[r for r in events if r['event_name']=='Video_PlaySuccess']
def stats(ee):
    return dict(users=len({r['user_id'] for r in ee}),plays=len(ee),
                layers=[dict(layer=k,users=len({r['user_id'] for r in ee if r['layer']==k}),plays=sum(r['layer']==k for r in ee)) for k in [1,2,3]])
windows={'settlement_first8h':stats([r for r in success if r['created_at']<'2026-10-26 16:00:00'])}
for name,h in [('after_skin_24h',24),('after_skin_3d',72),('after_skin_7d',168),('after_skin_14d',336)]:
    windows[name]=stats([r for r in success if r['hours_after_skin']<h])
windows['until_20261123_0800']=stats(success)
assert windows['settlement_first8h']['users']==14 and windows['settlement_first8h']['plays']==35
rows=[]
for u in sorted(owned,key=lambda u:rank[u]):
    ee=[r for r in success if r['user_id']==u]
    first8=[r for r in ee if r['created_at']<'2026-10-26 16:00:00']
    login=[r for r in load('hw_long_login_activity') if r['user_id']==u]
    fail=[r for r in events if r['user_id']==u and any(s in r['event_name'].lower() for s in ['fail','timeout','stall'])]
    rows.append(dict(rank=rank[u],user_id=u,skin_time=owned[u],first8_plays=len(first8),
                     plays24h=sum(r['hours_after_skin']<24 for r in ee),plays3d=sum(r['hours_after_skin']<72 for r in ee),
                     plays7d=sum(r['hours_after_skin']<168 for r in ee),plays14d=sum(r['hours_after_skin']<336 for r in ee),
                     total=len(ee),layers=[sum(r['layer']==k for r in ee) for k in [1,2,3]],
                     first_play=min((r['created_at'] for r in ee),default=None),last_play=max((r['created_at'] for r in ee),default=None),
                     layer_first_play=[min((r['created_at'] for r in ee if r['layer']==k),default=None) for k in [1,2,3]],
                     login_days=len({r['activity_day'] for r in login}),last_login=max((r['last_t'] for r in login),default=None),
                     failure_events=len(fail)))
out=dict(scope='固定最初20名夜玫瑰至尊获得者；2026-10-26 08:00至2026-11-23 08:00北京。24h/3d/7d/14d按各自获皮后经过时间；最初8h与此前报告同窗；长期末窗约28天，并非每人足28天。',
         owners=20,windows=windows,rows=rows,initial_no_play=[r for r in rows if r['first8_plays']==0],
         first_layer2_play=min((r['created_at'] for r in success if r['layer']==2),default=None),
         first_layer3_play=min((r['created_at'] for r in success if r['layer']==3),default=None),
         event_counts=checks,excluded_count=len(excluded),
         limits=['20人是获至尊者，非后两层实际解锁者。','视频成功开播不等完整观看；无成功日志不证明从未播放。','万圣当时无福箱QTE预览入口；后两层经代码解锁门槛后播放，但成功起播不是精确解锁时间。','万圣长窗不与黑五结算日8小时直接比较。','层2/3当期初始配置故障，后续修复实际生效时间需日志验证，不能把10/31提MR当上线时刻。'])
(ROOT/'hw_long_play_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['万圣互动播放：延长观察期复核','固定20名10/26已领取至尊者。此前20人是获皮人数，不是后两层实际解锁人数。',out['scope'],'','窗口 | 播放人数/20 | 次数 | 第1/2/3层次数']
names={'settlement_first8h':'原结算日8小时','after_skin_24h':'获皮后24小时','after_skin_3d':'获皮后3天','after_skin_7d':'获皮后7天','after_skin_14d':'获皮后14天','until_20261123_0800':'截至11/23 08（约28天）'}
for k,s in windows.items():lines.append(f"{names[k]} | {s['users']}/20 | {s['plays']} | "+'/'.join(str(x['plays']) for x in s['layers']))
lines+=['','最初8小时未见播放的6人','排名 | UID | 获皮时间 | 首次播放时间 | 24h/3d/7d/14d/长期次数 | 长期第1/2/3层 | 登录天数']
for r in out['initial_no_play']:
    lines.append(f"{r['rank']} | {r['user_id']} | {r['skin_time']} | {r['first_play'] or '未见播放'} | "+'/'.join(str(r[k]) for k in ['plays24h','plays3d','plays7d','plays14d','total'])+' | '+'/'.join(map(str,r['layers']))+f" | {r['login_days']}")
lines+=['','20人完整明细','排名 | 原8小时/24h/3d/7d/14d/长期次数 | 第1/2/3层 | 各层首次开播']
for r in rows:lines.append(f"{r['rank']} | "+'/'.join(str(r[k]) for k in ['first8_plays','plays24h','plays3d','plays7d','plays14d','total'])+' | '+'/'.join(map(str,r['layers']))+' | '+' / '.join(t or '未见' for t in r['layer_first_play']))
lines+=['','边界：']+out['limits']
(ROOT/'万圣互动播放_延长观察期复核.txt').write_text('\n'.join(lines),encoding='utf-8')
print('\n'.join(lines[:23]));print('first_layer2',out['first_layer2_play'],'first_layer3',out['first_layer3_play'],'excluded',len(excluded),'raw',len(raw))
