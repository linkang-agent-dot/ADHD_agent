import json,sys,collections
from query import ROOT
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
comparison={};owners_by={}
for lab,skin,date in [('bf','104703','2026-11-23'),('hw','104203','2026-10-26')]:
    assets=load('rank_skin_unlocks' if lab=='bf' else 'hw_rank_skin_unlocks')
    owners={r['user_id'] for r in assets if r['asset_id']=='HeroSkin_'+skin and r['change_type']=='1' and r['created_at']<date+' 16:00:00'}
    owners_by[lab]=owners
    videos=load(lab+'_postsettlement_videos');cats={}
    for kind in ['greet','idle','interact_drink','interact_whisper','interact_intimate']:
        cats[kind]={r['user_id'] for r in videos if r['event_name']=='Video_PlaySuccess' and r['path'] and 'HeroClubVideo/' in r['path'] and '_'+kind in r['path'] and r['first_t']<date+' 16:00:00'} & owners
    played=set.union(*(cats[k] for k in ['interact_drink','interact_whisper','interact_intimate']))
    comparison[lab]={'window':date+' 08:00:00—16:00:00','owners':len(owners),'layer_play_users':len(played),'layer_play_rate':len(played)/len(owners),'played_ids':sorted(played),'layer_users':{k:len(v) for k,v in cats.items()}}
ps=load('rank_interact_unlock_summary')['rows'];pid={r['user_id']:r for r in ps}
video=load('bf_owner_video_dlc');club=load('bf_owner_club_events');logins=load('bf_owner_login_dlc');tokens=load('bf_owner_token_ledger');tape=load('bf_missing_club_paths')
positive=collections.defaultdict(set)
for r in video:
    if r['event_name']=='Video_PlaySuccess' and r['path'] and '_104703_interact_' in r['path'] and 'HeroClubVideo/' in r['path']:positive[r['res_version']].add(r['user_id'])
positive_versions=set(positive)
if any(r['users']>0 for r in load('bf_4023_positive_control')):positive_versions.add('4023')
missing=[]
for pl in ps:
    u=pl['user_id']
    if u not in owners_by['bf'] or u in comparison['bf']['played_ids']:continue
    lg=[r for r in logins if r['user_id']==u and '2026-11-23 08:00:00'<=r['created_at']<'2026-11-23 16:00:00']
    balances=[r for r in tokens if r['user_id']==u and r['created_at']<'2026-11-23 16:00:00']
    vi=[r for r in video if r['user_id']==u and r['path'] and '104703' in r['path']]
    active_versions=sorted({r['patch_ver'] for r in lg if r['patch_ver']})
    visits=[r for r in club if r['user_id']==u and r['hero_id']=='1047']
    target_display=any(r['event_name']=='Video_PlaySuccess' and any('_'+k in r['path'] for k in ['greet','idle']) for r in vi)
    fail=[r for r in video if r['user_id']==u and any(k in r['event_name'] for k in ['Failed','Timeout','Stalled'])]
    missing.append(dict(rank=pl['rank'],user_id=u,login_versions=active_versions,versions_with_positive_controls={v:v in positive_versions for v in active_versions},latest_token_record=balances[-1] if balances else None,target_club_display=target_display,target_club_events=sum(r['n'] for r in visits),target_video_failure_users=bool(fail),prior_preview_taps=pl['qte_taps'],ui_layer_clicks={str(layer):sum(r['n'] for r in tape if r['user_id']==u and r['typ']=='C' and r['path'].endswith('/Btn_Interaction'+str(layer))) for layer in [1,2,3]},ui_obtain_clicks=sum(r['n'] for r in tape if r['user_id']==u and r['typ']=='C' and r['path'].endswith('/InteractLockPanel/Btn_Obtain'))))
assert len(missing)==8 and all(all(r['versions_with_positive_controls'].values()) for r in missing)
assert not any(r['target_video_failure_users'] for r in missing)
out={'comparison':comparison,'delta_percentage_points':100*(comparison['bf']['layer_play_rate']-comparison['hw']['layer_play_rate']),'missing8':missing,'missing8_token_balances':dict(unknown=sum(r['latest_token_record'] is None for r in missing),zero=sum(r['latest_token_record'] is not None and r['latest_token_record']['balance']==0 for r in missing),one=sum(r['latest_token_record'] is not None and r['latest_token_record']['balance']==1 for r in missing),atleast2=sum(r['latest_token_record'] is not None and r['latest_token_record']['balance']>=2 for r in missing)),'root_cause_case_rank3':{'uid':'1687265','token_gain':'2026-11-15获得3枚','spent':'2026-11-21层2消耗1+层3消耗2，余额0；服务端日志确认用在英雄1036','new_skin_time':pid['1687265']['skin_times'][0],'attempt':'11/23点第二层5次、第三层3次、获取道具1次，按钮文案key为获取而非解锁','conclusion':'已确认道具条件阻断此玩家解锁；不能外推全部8人'},'limits':['版本上报与同版本成功对照不等于逐文件完整性证明；本轮未见8人的目标播放失败。','4人未见艾琳娜俱乐部展示；4人有展示，其中第3明确尝试锁定层，其余3未记录层按钮点击。UI窗口可能还包含其他英雄，必须结合目标视频/heroCfgID判断。','第14名4026到4023对应不同device_hash，不宣称同设备DLC回退；4023有本期QTE正对照。','万圣当时没有福箱QTE预览入口；第二/三层漏配解锁道具为0且有历史补偿记录，不能拿零与黑五9人做正常转化提升。','对比按两期结算日08–16时，BF水位max事件15:59:59.998。播放成功不等于完整观看或QTE完成。']}
(ROOT/'dlc_and_hw_comparison_summary.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['万圣对照与DLC原因核查','比较窗口：各自第一轮结算日08:00–16:00；黑五11/23，万圣10/26。',f"正式层互动播放：黑五{comparison['bf']['layer_play_users']}/{comparison['bf']['owners']}，万圣{comparison['hw']['layer_play_users']}/{comparison['hw']['owners']}；差{out['delta_percentage_points']:.1f}个百分点。",'排名 | 登录DLC | 获皮后艾琳娜展示 | 最新信物余额证据 | 层2/3点击 | 判定']
for r in missing:
    bal=r['latest_token_record']['balance'] if r['latest_token_record'] else '未知'
    desc='已确认锁定层/信物卡点' if r['rank']==3 else '有目标展示但未见层点击' if r['target_club_display'] else '未见目标角色展示'
    lines.append(f"{r['rank']} | {','.join(r['login_versions'])} | {r['target_club_display']} | {bal} | {r['ui_layer_clicks']['2']}/{r['ui_layer_clicks']['3']} | {desc}")
lines.extend(out['limits'])
if (ROOT/'all42_dlc_coverage_summary.json').exists():
    cov=load('all42_dlc_coverage_summary')
    lines.extend(['全42人DLC覆盖：'+str(cov['functional_version_users'])+'/42有活动期功能版本正对照；12位未记录入口者中'+str(cov['not_recorded_entry_functional_version_users'])+'位匹配。','第23名主要为WEB，DLC字段-1不适用移动端更新判定；其上报构建2026111302/source f9465a053552源码已有内联预览功能，线上资源和实际显示未核。不能把一次Android4615当作该玩家福箱主游玩端。'])
(ROOT/'万圣对比_DLC与原因核查.txt').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k not in ['missing8','comparison']},ensure_ascii=False,indent=2));print('\n'.join(lines))
