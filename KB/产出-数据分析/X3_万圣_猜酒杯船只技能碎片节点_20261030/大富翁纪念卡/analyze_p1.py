import json
d = json.load(open('p1_dice_hist.json', encoding='utf-8'))
nodes = {20:'52003×2',50:'52003×2',100:'52003×3',150:'52003×3',250:'52003×4',350:'★纪念卡×2',500:'52003×5',
         600:'52003×5',700:'★纪念卡×2',1000:'★纪念卡×2+52003×6',1500:'★纪念卡×2',1800:'52003×10'}
def reach(th, paid=None):
    return sum(r['users'] for r in d if r['b'] >= th and (paid is None or r['paid']==paid))
# 节点前后的「卡点密度」：落在 [th-50, th) 与 [th, th+50) 的人数，若卡在节点前冲刺则前段>后段
def band(lo, hi, paid=None):
    return sum(r['users'] for r in d if lo <= r['b'] < hi and (paid is None or r['paid']==paid))
out = []
prev = None
for th in [1] + sorted(nodes):
    a, ap, af = reach(th), reach(th,1), reach(th,0)
    row = dict(node=th, reward=nodes.get(th,'(参与)'), reach=a, reach_paid=ap, reach_free=af,
               keep=None if prev is None else round(a/prev[0],3),
               keep_paid=None if prev is None or prev[1]==0 else round(ap/prev[1],3),
               keep_free=None if prev is None or prev[2]==0 else round(af/prev[2],3),
               before50=band(th-50,th) if th>50 else None, after50=band(th,th+50) if th>50 else None)
    out.append(row); prev = (a, ap, af)
json.dump(out, open('p1_nodes.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
for r in out: print(r)
