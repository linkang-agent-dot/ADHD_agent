"""Extend the existing GUI evidence inspection for the current correction scope."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
folder=ROOT/'美术资产/网页验收_八款全量'
p=folder/'inspection.json';data=json.loads(p.read_text(encoding='utf-8'))
for target in [ROOT/'scripts/enrich_skin_catalog.py',Path(r'D:\gamelab_cache\skin_catalog_8games_20261117\demo\index.html')]:
    if str(target) not in data['targets']:data['targets'].append(str(target))
data['nodes'].append({'path':'main/toolbar/theme + scope/special + dialog/members/milestones',
 'parent_chain':['html','body','main'],'layout_owner':'existing responsive CSS grid and native dialog',
 'layout':{'toolbar_desktop_columns':'search + game + theme + status + reset','mobile':'search full width, selects wrap in two columns','preview':'contain, never cover','specials':'explicit set references and VIP18 advanced paths'},
 'binding_review':'Current row binds generic VIP18 giftbox to 314 advanced skins. Exclude fallback preview for advanced appearances; city effects bind only original VFX preview.gif, with exporter problems visible. Add exact SS suit -> collection -> dress and reward IDs; keyword themes keep unknowns pending. Company login authorized by user; deploy a single embedded index.html.'})
p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
m=folder/'gui-evidence.json';ledger=json.loads(m.read_text(encoding='utf-8'))
for view in ['themes','specials','effects','placeholder','demo','login']:
    if view not in ledger['views']:ledger['views'].append(view)
m.write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print('Inspection extended for themes, special sets, original VFX GIFs and authorized company-login demo.')
