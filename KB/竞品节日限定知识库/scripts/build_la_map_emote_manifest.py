"""Join MapSkinInfo names to the exact MapEmoji world-prefab/clip declarations."""
import csv,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
p=Path(r'D:\gamelab_cache\_awm\20261119\la_core_three\source\lua\gamedata\basedb_f\basedata_jit\mapemoji.lua');text=p.read_text(encoding='utf-8')
body,defaults=text.split('local MapEmoji = {',1)[1].split('local __default_values = {',1)
default_spine=re.search(r'^  spine = "([^"]+)"',defaults,re.M)[1];default_animation=re.search(r'^  animation = "([^"]+)"',defaults,re.M)[1]
matches=list(re.finditer(r'^  \["(\d+)"\] = \{',body,re.M))
with Path(r'D:\gamelab_cache\last_asylum\probe_20261116\tables\mapskininfo.csv').open(encoding='utf-8-sig',newline='') as f:skins={int(r['id']):r for r in csv.DictReader(f)}
source=json.loads((ROOT/'美术资产/LA_地图表情_原世界资源入口_20261119.json').read_text(encoding='utf-8'))['rows'];rows=[];defaults_count=0
for i,m in enumerate(matches):
    block=body[m.end():matches[i+1].start() if i+1<len(matches) else len(body)]
    skin=re.search(r'^    MapSkinInfoId = (\d+)',block,re.M)
    if not skin:defaults_count+=1;continue
    skin_id=int(skin[1]);s=skins[skin_id];assert s['type']=='8'
    spine=re.search(r'^    spine = "([^"]+)"',block,re.M);spine=spine[1] if spine else default_spine
    animation=re.search(r'^    animation = "([^"]+)"',block,re.M);animation=animation[1] if animation else default_animation
    entries=[r for r in source if r['asset'].lower().endswith('/'+spine.lower())]
    assert len(entries)==1,(skin_id,spine)
    rows.append({'key':'last_asylum-skin-'+str(skin_id),'skin_id':skin_id,'name':s['name'],'mapemoji_id':int(m[1]),'source_kind':'地图表情','core_category':'march_emote','spine_prefab':spine,'animation':animation,'item_model':s['model'],'source_lua':str(p),'source_lua_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'original_bundle':entries[0],'status':'source_chain_confirmed_render_pending'})
assert len(rows)==11 and len({r['skin_id'] for r in rows})==11
out=ROOT/'美术资产/LA_行军表情_原链与候选_20261119.json';out.write_text(json.dumps({'scope':'MapSkinInfo type8 finite appearances; six base MapEmoji entries remain separate and are not counted as named limited appearances','base_emoji_entries':defaults_count,'source_version':'gamelab original 1.0.108 dataset; not asserted identical to current hot837','rows':rows},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'named_appearances':len(rows),'base_entries':defaults_count,'prefabs':len({r['spine_prefab'] for r in rows}),'rows':[{'name':r['name'],'clip':r['animation'],'prefab':Path(r['spine_prefab']).name} for r in rows],'output':str(out)},ensure_ascii=False))
