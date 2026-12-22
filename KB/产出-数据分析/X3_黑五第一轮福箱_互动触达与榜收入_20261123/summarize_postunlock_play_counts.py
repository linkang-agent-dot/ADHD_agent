import json,sys,collections
from datetime import datetime
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
def dt(t):return datetime.fromisoformat(t).replace(tzinfo=None)
unlock=load('rank_interact_unlock_summary')['unlock_events']
out={}
for lab,skin,date in [('bf','104703','2026-11-23'),('hw','104203','2026-10-26')]:
    ranks=sorted([r for r in load(lab+'_opens') if r['opens']>=2500],key=lambda r:-r['opens'])
    assets=load('rank_skin_unlocks' if lab=='bf' else 'hw_rank_skin_unlocks')
    owners={}
    for a in assets:
        if a['asset_id']=='HeroSkin_'+skin and a['change_type']=='1' and a['created_at']<date+' 16:00:00':
            owners[a['user_id']]=min(owners.get(a['user_id'],a['created_at']),a['created_at'])
    events=[];excluded=[]
    for e in load(lab+'_postunlock_play_events'):
        u=e['user_id'];p=e['path']
        layer=1 if '_interact_drink' in p else 2 if '_interact_whisper' in p else 3 if '_interact_intimate' in p else None
        z=dict(e,layer=layer)
        if u not in owners or e['created_at']<owners[u] or layer is None:
            excluded.append(z);continue
        threshold=owners[u] if layer==1 else next((r['time'] for r in unlock if r['user_id']==u and r['layer']==layer),None) if lab=='bf' else None
        delta=(dt(e['created_at'])-dt(threshold)).total_seconds() if threshold else None
        z.update(unlock_time=threshold,seconds_after_unlock=delta,
                 timing='strict_after' if delta is not None and delta>=0 else 'under_1s_before_unlock_log' if delta is not None and -1<delta<0 else 'unlock_unconfirmed_or_before')
        events.append(z)
    rows=[]
    for i,r in enumerate(ranks,1):
        u=r['user_id'];ee=[e for e in events if e['user_id']==u]
        rows.append(dict(rank=i,user_id=u,skin_received=u in owners,skin_time=owners.get(u),
                         layers=[sum(e['layer']==k for e in ee) for k in [1,2,3]],
                         strict_layers=[sum(e['layer']==k and e['timing']=='strict_after' for e in ee) for k in [1,2,3]],
                         total=len(ee),strict_after_unlock=sum(e['timing']=='strict_after' for e in ee),
                         near_unlock=sum(e['timing']=='under_1s_before_unlock_log' for e in ee)))
    out[lab]=dict(window=date+' 08:00:00—16:00:00',owners=len(owners),play_users=sum(r['total']>0 for r in rows),
                  post_skin_total=len(events),strict_after_unlock_total=sum(e['timing']=='strict_after' for e in events),
                  near_unlock_total=sum(e['timing']=='under_1s_before_unlock_log' for e in events),
                  layers=[dict(layer=k,plays=sum(e['layer']==k for e in events),users=len({e['user_id'] for e in events if e['layer']==k}),
                               strict_plays=sum(e['layer']==k and e['timing']=='strict_after' for e in events)) for k in [1,2,3]],
                  per_owner=len(events)/len(owners),per_play_user=len(events)/sum(r['total']>0 for r in rows),
                  repeat_users=sum(r['total']>=2 for r in rows),rows=rows,events=events,excluded=excluded)
assert out['bf']['post_skin_total']==56 and out['hw']['post_skin_total']==35
assert out['bf']['strict_after_unlock_total']==53 and out['bf']['near_unlock_total']==3
assert len(out['bf']['excluded'])==len(out['hw']['excluded'])==0
out['limits']=['统计Video_PlaySuccess成功开播，不是完整观看、QTE完成或主动重播；解锁成功会自动首播。',
 '黑五亲昵QTE与福箱预览共享视频路径，Video_PlaySuccess未带界面来源；不能把所有亲昵次数认定为俱乐部正式播放。',
 '万圣第二三层当时配置故障不能解锁，不能作为正常零基线；第一层可单列对照。',
 '获皮后黑五56次中53次事件时间不早于对应层解锁证据；3次比服务端日志早不足1秒，单列时间边界，不默认为未解锁播放。',
 '同一结算日8小时，个人实际获皮时间不同，不是每人获皮后完整8小时；未获皮玩家不计入人均。',
 '34/35同积分正式先后未核，本轮播放均0不影响结果。']
(ROOT/'postunlock_play_counts_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['解锁后互动播放次数对比','窗口：两期第一轮结算日08:00–16:00；黑五11/23，万圣10/26。','统计成功开播，不等于看完；不含迎接/待机、普通摸头身体或小游戏。',
 '指标 | 黑五 | 万圣']
for title,key in [('领取至尊人数','owners'),('有互动开播人数','play_users'),('领取至尊后开播次数','post_skin_total'),('严格晚于对应层解锁证据的次数','strict_after_unlock_total'),('解锁日志前不足1秒的边界次数','near_unlock_total'),('每名领取至尊者开播次数','per_owner'),('每名播放者开播次数','per_play_user')]:
    lines.append(f"{title} | {out['bf'][key]:.2f} | {out['hw'][key]:.2f}")
for k in range(3):
    lines.append(f"第{k+1}层（次数/人数） | {out['bf']['layers'][k]['plays']}/{out['bf']['layers'][k]['users']} | {out['hw']['layers'][k]['plays']}/{out['hw']['layers'][k]['users']}")
lines+=['','按排名列出：严格不早于对应层解锁证据的开播次数（第一/第二/第三层）；边界次数另列，不计入此总数','排名 | 黑五 | 万圣']
for i in range(max(len(out['bf']['rows']),len(out['hw']['rows']))):
    vals=[]
    for lab in ['bf','hw']:
        if i>=len(out[lab]['rows']):vals.append('—');continue
        r=out[lab]['rows'][i]
        vals.append(str(r['strict_after_unlock'])+' ('+'/'.join(map(str,r['strict_layers']))+')'+('；另有解锁时间边界'+str(r['near_unlock']) if r['near_unlock'] else '') if r['skin_received'] else '未见领取至尊')
    lines.append(str(i+1)+' | '+' | '.join(vals))
lines+=['','边界：']+out['limits']
(ROOT/'解锁后播放次数_黑五对比万圣.txt').write_text('\n'.join(lines),encoding='utf-8')
for lab in ['bf','hw']:
    print(lab,json.dumps({k:v for k,v in out[lab].items() if k not in ['rows','events','excluded']},ensure_ascii=False))
print('\n'.join(lines[15:40]))
