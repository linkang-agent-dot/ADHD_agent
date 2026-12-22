"""Print existing original first-ten controller evidence without altering source playback."""
import argparse,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--id',required=True);args=ap.parse_args()
ROOT=Path(__file__).resolve().parent.parent;p=ROOT/'美术资产/主城皮肤_批次_20261119/LastWar/前10款_原控制器与Timeline周期核查.json';data=json.loads(p.read_text(encoding='utf-8-sig'));row=next(r for r in data['records'] if r['id']==args.id)
for c in row['controllers']:
    graph=c['controller_graph'];print(json.dumps({'id':args.id,'controller':c['name'],'source':c['source'],'clips':c['clips'],'graph_keys':list(graph),'layers':graph.get('m_LayerArray'),'parameters':graph.get('m_Values')},ensure_ascii=False))
    for m in graph['m_StateMachineArray']:
        machine=m['data'];print(json.dumps({'machine':{k:v for k,v in machine.items() if k!='m_StateConstantArray'},'states':machine['m_StateConstantArray']},ensure_ascii=False))
