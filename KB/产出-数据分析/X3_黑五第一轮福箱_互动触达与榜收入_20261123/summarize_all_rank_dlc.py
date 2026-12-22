import json,sys,subprocess,re
from query import ROOT,git
sys.stdout.reconfigure(encoding='utf-8')
def load(n):return json.loads((ROOT/(n+'.json')).read_text(encoding='utf-8'))
rs=load('rank_reach_summary')['rows'];logs=load('bf_all42_activity_login_dlc');func={r['res_version']:r for r in load('bf_qte_functional_versions') if r['res_version']}
out=[]
for r in rs:
    ls=[x for x in logs if x['user_id']==r['user_id']]
    match=[x for x in ls if x['patch_ver'] in func and x['last_t']>=func[x['patch_ver']]['first_t']]
    out.append(dict(rank=r['rank'],user_id=r['user_id'],entry_clicks=r['clicks'],login_variants=ls,functional_version_observed=bool(match),matched_versions=sorted({x['patch_ver'] for x in match}),first_matched_login=min((x['first_t'] for x in match),default=None)))
assert len(out)==42 and len({r['user_id'] for r in out})==42
web_events=load('rank23_application_dlc');excerpt=next(r['attrs'] for r in web_events if r['event_name']=='Video_PlaySuccess' and r['res_version']=='-1')
webattrs={k:re.search('"'+k+'"\\s*:\\s*"([^"]+)"',excerpt).group(1) for k in ['web_source_commit','web_build']}
ref=webattrs['web_source_commit']
code=git('client/Assets/Scripts/UI/Actv/UIActvCrafting.InteractPreview.cs',ref)
web={'rank':23,'user_id':'2105947','platform':'WEB','reported_dlc':'-1','build':webattrs['web_build'],'source_commit':ref,'preview_implemented_in_reported_source':all(s in code for s in ['BtnInteractPreview','RefreshInteractPreviewEntry','HeroClubQtePreviewPopup']),'crafting_telemetry':load('rank23_crafting_tape_dlc'),'meaning':'WEB的-1不等于未更新；该上报构建源码已有预览实现，线上资源包与入口是否显示未核。不能仅凭新的helper文件缺失判断功能缺失。'}
result=dict(functional_version_users=sum(r['functional_version_observed'] for r in out),not_recorded_entry_users=sum(not r['entry_clicks'] for r in out),not_recorded_entry_functional_version_users=sum(not r['entry_clicks'] and r['functional_version_observed'] for r in out),web_unresolved=web,rows=out)
(ROOT/'all42_dlc_coverage_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False,indent=2))
