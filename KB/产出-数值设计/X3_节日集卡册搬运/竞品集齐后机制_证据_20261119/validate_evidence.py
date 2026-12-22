"""Check cited local paths and decisive rule keys, without new API calls."""
import csv,datetime,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent; REPORT=ROOT.parent/'竞品集齐后机制调研_20261119.md'
text=REPORT.read_text(encoding='utf-8'); checks={}; errors=[]
checks['opening_five_lines']=all(text.splitlines()[i].startswith(str(i+1)+'. ') for i in range(5))
paths=[]
for label,target in re.findall(r'\[([^\]]+)\]\(([^)]+)\)',text):
    if target.startswith(('https:','http:','#')):continue
    p=Path(target) if re.match(r'^[A-Za-z]:',target) else REPORT.parent/target
    paths.append(str(p))
    if not p.exists():errors.append('Missing reference: '+str(p))
checks['cited_local_paths_exist']=not errors
lw=json.loads((ROOT/'last_war/all_languages_hits.json').read_text(encoding='utf-8'));rule=next(r for r in lw if r['key']=='battle_card_collect_info')
checks['last_war_season_reset']='每赛季重置' in rule['zh_CN']
ks=json.loads((ROOT/'kinshot/album_hits.json').read_text(encoding='utf-8'));rule=next(r for r in ks if r['key']=='fishing_ui_89')
checks['kingshot_progress_permanent']='永久保留' in rule['cn'] and '不会随着季节重置' in rule['cn']
ss=list(csv.DictReader((ROOT/'State_of_Survival/selected/souvenir_card_collection.csv').open(encoding='utf-8-sig')))
checks['ss_three_distinct_collection_targets']={r['Rarity'] for r in ss if r['TypeParam']=='souvenir_card_sub_series_101'}=={'1','2','3'}
lua=(ROOT/'State_of_Survival/selected/souvenircardmodule.lua').read_text(encoding='utf-8')
checks['ss_client_claim_guard']='dbCell.is_gain == 1' in lua and 'if self:IsCollectionItemRewardClaimed(collectionId) then return end' in lua
pn=[json.loads(l) for l in (ROOT/'puzzles_and_survival/selected/treasuercollection.jsonl').open(encoding='utf-8')]
rule=next(r for r in pn if r['key']=='tipsDescStr')
checks['pns_duplicate_upgrade_not_reset']='升级需消耗相同藏品' in rule['zh-cn'] and '最低藏品等级' in rule['zh-cn']
checks['seven_targets_and_one_non_slg']=all(n in text for n in ['WOS','Last War','State of Survival','Top War','P&S','Kingshot','Age of Origins','Monopoly GO'])
checks['no_apk_downloads']=not any(p.suffix.lower() in {'.apk','.apks','.xapk'} for p in ROOT.rglob('*') if p.is_file())
result={'checked_at':datetime.datetime.now().isoformat(),'report':str(REPORT),'checks':checks,'errors':errors,'passed':all(checks.values()) and not errors,'local_reference_count':len(paths),'limit':'Local evidence consistency audit; not gameplay verification or independent source certification.'}
(ROOT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
assert result['passed']
cn=json.loads((ROOT/'kinshot/selected/game_languages_local_zh_cn.json').read_text(encoding='utf-8'))
pay=[{'key':k,'cn':v} for k,v in cn.items() if k.startswith('fishing_') and any(s in str(v) for s in ['礼包','通行证'])]
(ROOT/'kinshot/fishing_paid_hits.json').write_text(json.dumps(pay,ensure_ascii=False,indent=2),encoding='utf-8')
print('Kingshot fishing paid-related entries',len(pay))
