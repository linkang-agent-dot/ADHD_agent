import json,sys
from datetime import datetime,timedelta
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
def dt(t):return datetime.fromisoformat(t)
window=load('latest_play_window');out={'window':window}
for lab,skin,date in [('bf','104703','2026-11-23'),('hw','104203','2026-10-26')]:
    end=window[lab+'_end']
    assets=load('bf_latest_skin_assets' if lab=='bf' else 'hw_rank_skin_unlocks')
    owners={}
    for r in assets:
        if r['asset_id']=='HeroSkin_'+skin and r['change_type']=='1' and r['created_at']<end:
            owners[r['user_id']]=min(owners.get(r['user_id'],r['created_at']),r['created_at'])
    ranks=sorted([r for r in load(lab+'_opens') if r['opens']>=2500],key=lambda r:-r['opens'])
    raw=load('bf_latest_play_events' if lab=='bf' else 'hw_long_video_events')
    if lab=='bf':assert len(raw)==load('bf_latest_play_count')[0]['n']
    events=[];excluded=[]
    for r in raw:
        if r.get('event_name','Video_PlaySuccess')!='Video_PlaySuccess' or not date+' 08:00:00'<=r['created_at']<end:continue
        k=next((k for k,n in enumerate(['drink','whisper','intimate'],1) if '_interact_'+n in r['path']),None)
        if r['user_id'] not in owners or r['created_at']<owners[r['user_id']] or k is None:
            excluded.append(r);continue
        events.append(dict(r,layer=k,hours_after_skin=(dt(r['created_at'])-dt(owners[r['user_id']])).total_seconds()/3600))
    rows=[]
    for i,r in enumerate(ranks,1):
        u=r['user_id'];ee=[e for e in events if e['user_id']==u]
        rows.append(dict(rank=i,user_id=u,skin_received=u in owners,skin_time=owners.get(u),
                         layers=[sum(e['layer']==k for e in ee) for k in [1,2,3]],plays=len(ee)))
    out[lab]=dict(owners=owners,owner_count=len(owners),play_users=len({r['user_id'] for r in events}),plays=len(events),
                  play_rate=len({r['user_id'] for r in events})/len(owners),per_owner=len(events)/len(owners),
                  per_play_user=len(events)/len({r['user_id'] for r in events}),
                  layers=[dict(layer=k,users=len({r['user_id'] for r in events if r['layer']==k}),plays=sum(r['layer']==k for r in events)) for k in [1,2,3]],
                  rows=rows,events=events,excluded=excluded,
                  min_post_skin_observation_hours=min((dt(end)-dt(t)).total_seconds()/3600 for t in owners.values()))
h=int(min(out['bf']['min_post_skin_observation_hours'],out['hw']['min_post_skin_observation_hours']))
out['equal_individual_post_skin_hours']=h
for lab in ['bf','hw']:
    ee=[r for r in out[lab]['events'] if r['hours_after_skin']<h]
    out[lab]['equal_post_skin']=dict(hours=h,users=len({r['user_id'] for r in ee}),plays=len(ee),
                                    layers=[sum(r['layer']==k for r in ee) for k in [1,2,3]])
out['limits']=['本次两期统一按获皮后目标互动视频成功开播，原黑五53次是另按服务器解锁时间过滤的口径；不混为一项。',
 '成功开播含解锁自动首播，非完整观看。黑五亲昵与福箱预览共享路径，可能含获皮后预览，不能当纯正式使用或预览带来的因果效果。',
 '万圣同期后两层漏配不可正常解锁，0不是正常基线；仅第一层可作同层参照。',
 '黑五截至11/23 20点仅有结算后12小时；24小时/7天待后续数据，不拿万圣长期244次直接比较。',
 '结算后同窗12小时中，个人领取时间不一；额外附各自获皮后相同小时的完整随访作核对。',
 '未见播放只代表当前窗口未记录，万圣原6名在7天内均已播放，不据黑五当前8人未播推断长期不使用。']
(ROOT/'latest_play_comparison_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['黑五与万圣：最新同窗播放对比',f"同一结算后{window['hours']:.0f}小时：黑五11/23 08–{window['bf_end'][11:16]}，万圣10/26 08–{window['hw_end'][11:16]}。",'统一统计获皮后的目标互动视频成功开播。','指标 | 黑五 | 万圣']
for label,key in [('获至尊人数','owner_count'),('有开播人数','play_users'),('开播次数','plays'),('参与率','play_rate'),('每获皮者开播次数','per_owner'),('每播放者开播次数','per_play_user')]:
    vals=[out[l][key] for l in ['bf','hw']]
    lines.append(label+' | '+' | '.join(f'{v:.1%}' if key=='play_rate' else f'{v:.2f}' if isinstance(v,float) else str(v) for v in vals))
for k in [1,2,3]:lines.append(f"第{k}层次数/人数 | "+' | '.join(f"{out[l]['layers'][k-1]['plays']}/{out[l]['layers'][k-1]['users']}" for l in ['bf','hw']))
lines+=['',f'辅助核对：各自获皮后相同{h}小时完整随访']
for l in ['bf','hw']:lines.append(l+' '+json.dumps(out[l]['equal_post_skin'],ensure_ascii=False))
lines+=['','按排名列出同窗12小时次数','名次 | 黑五 | 万圣']
for i in range(max(len(out['bf']['rows']),len(out['hw']['rows']))):
    vals=[]
    for l in ['bf','hw']:
        if i>=len(out[l]['rows']):vals.append('—');continue
        r=out[l]['rows'][i];vals.append(str(r['plays'])+' ('+'/'.join(map(str,r['layers']))+')' if r['skin_received'] else '未见获皮')
    lines.append(str(i+1)+' | '+' | '.join(vals))
lines+=['','边界：']+out['limits']
(ROOT/'黑五对比万圣_最新同窗播放.txt').write_text('\n'.join(lines),encoding='utf-8')
print('\n'.join(lines[:22]))
print('excluded', {l:len(out[l]['excluded']) for l in ['bf','hw']})
