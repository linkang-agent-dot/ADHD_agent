import json
d = json.load(open('p1_dice_hist5_paid.json', encoding='utf-8'))
nodes = {20:'52003x2',50:'52003x2',100:'52003x3',150:'52003x3',250:'52003x4',350:'CARD x2',500:'52003x5',
         600:'52003x5',700:'CARD x2',1000:'CARD x2 + 52003x6',1500:'CARD x2',1800:'52003x10'}
def reach(th, p=None): return sum(r['users'] for r in d if r['b'] >= th and (p is None or r['paid']==p))
def band(lo, hi, p=None): return sum(r['users'] for r in d if lo <= r['b'] < hi and (p is None or r['paid']==p))
out=[]; prev=None
for th in [1]+sorted(nodes):
    v=(reach(th),reach(th,1),reach(th,0))
    k=lambda i: None if prev is None or prev[i]==0 else round(v[i]/prev[i],3)
    # 停在节点前 25 格内 vs 刚过节点 25 格内的人数比；>1 = 有人卡在节点前没冲过去，<1 = 过节点后才停（冲刺）
    pre, post = band(th-25,th), band(th,th+25)
    out.append(dict(node=th,reward=nodes.get(th,'participate'),reach=v[0],reach_pack_buyer=v[1],reach_non_buyer=v[2],
        keep=k(0),keep_buyer=k(1),keep_non=k(2),stop_pre25=pre,stop_post25=post,
        pre_post=round(pre/post,2) if post else None))
    prev=v
json.dump(out, open('p1_nodes.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
for r in out: print(r)
