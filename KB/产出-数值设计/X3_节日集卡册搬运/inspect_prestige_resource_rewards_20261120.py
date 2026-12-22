import json
from pathlib import Path
import subprocess
root=Path(__file__).parent/'续册开发_20261120';p=root/'inspection.json';value=json.loads(p.read_text(encoding='utf-8'))
trees=json.loads((root/'festival-tree.json').read_text(encoding='utf-8'))
names={'GrandShowcase','award','CD','DailyCont','Plus','Decoration','DecorationModel'}
def walk(n,chain):
    path='/'.join(chain+[n['name']])
    if 'GrandShowcase' in path and n['name'] in names:
        value['nodes'].append({'path':path,'parent_chain':chain,'layout_owner':'Existing prefab RectTransform / CD HorizontalLayoutGroup; preserve original award position for furniture; center existing resource row when no furniture.',
          'layout':{k:v for k,v in n.items() if k!='children'},'binding_review':'Auto_UICardBookFestival binds award/CD/DailyCont. RefreshReward currently removes first resource into quantity-less decoration image. Fix: only furniture uses spotlight; every resource stays ItemUnitView with amount/time; hide Plus without two reward surfaces.'})
    for c in n.get('children',[]):walk(c,chain+[n['name']])
for t in trees:walk(t['tree'],[])
p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','check','--manifest',str(root/'gui-evidence.json'),'--phase','inspect'],check=True)
