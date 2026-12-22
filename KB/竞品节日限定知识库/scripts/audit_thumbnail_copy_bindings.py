"""List exact preview-model bindings and shared DW configuration fields for review."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
records=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
affected=[]
for r in records:
    p=r.get('preview_image') or {};model=p.get('source_model')
    if p.get('binding_role')!='actual_model_thumbnail' or not model or r.get('native_resource_key'):continue
    old=next((v for v in r.get('resource_keys',{}).values() if v),'')
    if old==model:continue
    assert model in r['resource_keys'].values() and any(a['name']==model for a in r.get('model_assets',[]))
    affected.append({'key':r['key'],'name':r['name'],'game':r['game'],'version':r['version'],'source':r['source'],'resource_keys':r['resource_keys'],'old_first_config_key':old,'preview_model_key':model,'preview_source':p.get('source_url'),'exact_asset_name_verified':True})
p=CACHE/'dark_war_survival/tables/decoration.csv'
with p.open(encoding='utf-8-sig',newline='') as f:rows={r['id']:r for r in csv.DictReader(f)}
pairs=[]
for left,right in [('40002','40016'),('40000','49900')]:
    a,b=rows[left],rows[right]
    pairs.append({'ids':[left,right],'source':str(p),'same_fields':{k:a[k] for k in a if a[k] and a[k]==b[k]},'different_fields':{k:{left:a[k],right:b[k]} for k in a if a[k]!=b[k]},'conclusion':'相同model_world为配置原值；仅凭同图不能判资源错绑，也不能证明最终游戏效果完全相同。沙虫type_gain=11且UI model不同，WorldTroop仅为当前配置世界根，不当作已还原沙虫。'})
out=ROOT/'美术资产/模型预览复制绑定核查_20261119.json'
out.write_text(json.dumps({'affected_count':len(affected),'affected':affected,'dw_shared_model_pairs':pairs},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'output':str(out),'affected_count':len(affected),'exact_model_verified':len(affected)},ensure_ascii=False))
