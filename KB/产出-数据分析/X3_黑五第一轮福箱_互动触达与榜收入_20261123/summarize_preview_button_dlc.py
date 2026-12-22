import json,sys,subprocess
from query import ROOT,git
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
rank=load('rank_reach_summary')['rows']
raw=load('bf_rank_button_dlc');positive=load('bf_button_positive_versions')
pv={r['res_version']:r for r in positive if r['res_version'] not in (None,'','-1')}
out=[]
for r in rank:
    obs=[x for x in raw if x['user_id']==r['user_id']]
    match=[x for x in obs if x['res_version'] in pv and x['last_t']>=pv[x['res_version']]['first_t']]
    assert sum(x['clicks'] for x in obs)==(r['clicks'] or 0)
    assert bool(obs)==r['observed']
    out.append(dict(rank=r['rank'],user_id=r['user_id'],clicks=r['clicks'],tape_observed=bool(obs),
                    button_positive_version_observed=bool(match),
                    observed_versions=[dict(version=x['res_version'],first_t=x['first_t'],last_t=x['last_t'],clicks=x['clicks']) for x in obs],
                    matched_versions=sorted({x['res_version'] for x in match})))
summary=dict(scope='黑五第一轮积分>=2500的42人；2026-11-13 08:00至2026-11-23 08:00；仅福箱UIActvCrafting/BtnInteractPreview。',
             clicks=sum(x['clicks'] or 0 for x in out),clickers=sum((x['clicks'] or 0)>0 for x in out),observed=sum(x['tape_observed'] for x in out),
             actual_button_version_matched=sum(x['button_positive_version_observed'] for x in out),
             no_click_observed=sum(x['tape_observed'] and x['clicks']==0 for x in out),
             no_click_observed_matched=sum(x['tape_observed'] and x['clicks']==0 and x['button_positive_version_observed'] for x in out),
             positive_versions=positive,rows=out,
             limitations=['版本对照只证明同版本有实际福箱按钮点击，不证明每名玩家按钮曝光或资源完整。','未知版本-1不判未更新；第31名无福箱ui_tape，不能套用登录版本代替实际福箱访问。','此前QTE播放版本41/42不能替代按钮可用版本覆盖。','俱乐部信物不足不属于福箱预览按钮显示或点击的原因。'])
assert summary['clickers']==30 and summary['clicks']==92 and summary['observed']==41
(ROOT/'preview_button_dlc_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
for path in ['client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs','client/Assets/Scripts/UI/Actv/UIActvCraftingFrostPreview.cs','client/Assets/Scripts/UI/Club/HeroClubQtePreviewEntry.cs','client/Assets/Scripts/UI/Club/HeroClubQtePreviewPopup.cs','client/Assets/Scripts/UI/Club/HeroClubQteLoader.cs']:
    (ROOT/('button_source_'+path.rsplit('/',1)[-1]+'.txt')).write_text(git(path),encoding='utf-8')
print(json.dumps({k:v for k,v in summary.items() if k not in ['rows','positive_versions']},ensure_ascii=False,indent=2))
print('未记录按钮点击的人：')
for x in out:
    if not x['clicks']:print(json.dumps(x,ensure_ascii=False))
