import re,json,pathlib,hashlib,datetime
out=pathlib.Path(__file__).parent
p=pathlib.Path('C:/x3-project/client/Assets/Res/UI/Prefab/Activity/UIActvGiftCouponShop.prefab')
docs={b.splitlines()[0]:b for b in re.split(r'^--- !u!\d+ &',p.read_text(encoding='utf-8'),flags=re.M)[1:]}
gos={};rects={}
for fid,b in docs.items():
    if b.splitlines()[1].startswith('GameObject:'):
        n=re.search(r'^  m_Name: (.*)$',b,re.M);gos[fid]=n.group(1) if n else '?'
    if b.splitlines()[1].startswith('RectTransform:'):
        g=re.search(r'm_GameObject: \{fileID: (\d+)\}',b);f=re.search(r'm_Father: \{fileID: (\d+)\}',b)
        if g:rects[fid]=(g.group(1),f.group(1),b)
def chain(fid):
    names=[]
    while fid in rects:
        g,f,b=rects[fid];names.append(gos.get(g,g));fid=f
    return list(reversed(names))
nodes=[]
for fid,(g,f,b) in rects.items():
    c=chain(fid)
    if gos.get(g) in ('Content','Card1','Rewards','Purchase') and ('Card1' in c or gos.get(g)=='Content'):
        props={k:re.search(r'^  '+k+r': (.*)$',b,re.M).group(1) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot']}
        nodes.append({'path':'/'.join(c),'parent_chain':c[:-1],'layout_owner':'Content VerticalLayoutGroup positions card rows; Card RectTransform owns height, Rewards HorizontalLayoutGroup owns slots; new original text positioned by exact MR6017 BindRewards/CouponCard only','layout':props,'binding_review':'Current main and exact MR6017 read: OriginalPackID originalRewards, itemType/itemID matched; core and final>original activates original count/green. Final amount and price remain Pack values; small x2 unchanged. Excludes optional CoreCompare candidate.'})
target='C:/x3-project/client/Assets/Scripts/UI/Actv/UIActvGiftCouponShop.cs'
report={'observed_at':datetime.datetime.now().isoformat(),'references':[str(p),str(out/'before.UIActvGiftCouponShop.cs'),str(out/'target.UIActvGiftCouponShop.cs')],'targets':[target],'prefab_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'nodes':nodes}
ip=out/'chaoge-inspection.json';ip.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
mp=out/'chaoge-gui-evidence.json';m=json.loads(mp.read_text(encoding='utf-8'));m['inspection']=str(ip);mp.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(nodes,ensure_ascii=False))
