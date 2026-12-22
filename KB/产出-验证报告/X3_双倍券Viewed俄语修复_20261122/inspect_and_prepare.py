import re,json,pathlib,hashlib,datetime,csv,io
ROOT=pathlib.Path(__file__).parent
PREFAB=pathlib.Path('C:/x3-project/client/Assets/Res/UI/Prefab/Activity/UIActvGiftCouponShop.prefab')
TSV=pathlib.Path('C:/x3p-wt-coupon-viewed-ru-20261122/gdconfig/tsv/i18n/Text__Text.tsv')
KEY='TXT_GiftCoupon_ViewedPack_3740'
docs={b.splitlines()[0]:b for b in re.split(r'^--- !u!\d+ &',PREFAB.read_text(encoding='utf-8'),flags=re.M)[1:]}
gos={};rects={};gids={}
for fid,b in docs.items():
    if b.splitlines()[1].startswith('GameObject:'):
        n=re.search(r'^  m_Name: (.*)$',b,re.M);gos[fid]=n.group(1) if n else '?';gids[fid]=re.findall(r'component: \{fileID: (\d+)\}',b)
    if b.splitlines()[1].startswith('RectTransform:'):
        g=re.search(r'm_GameObject: \{fileID: (\d+)\}',b);f=re.search(r'm_Father: \{fileID: (\d+)\}',b)
        if g:rects[fid]=(g.group(1),f.group(1),b)
def chain(fid):
    names=[]
    while fid in rects:
        g,f,b=rects[fid];names.append(gos.get(g,g));fid=f
    return list(reversed(names))
nodes=[];count=0
for fid,(g,f,b) in rects.items():
    c=chain(fid)
    if gos.get(g)=='Viewed':
        count+=1
        if count>1:continue
        comp='\n'.join(docs[x] for x in gids[g])
        props={k:re.search(r'^  '+k+r': (.*)$',b,re.M).group(1) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot']}
        props.update({k:re.search(r'^    '+k+r': (.*)$',comp,re.M).group(1) for k in ['m_FontSize','m_BestFit','m_MinSize','m_MaxSize','m_HorizontalOverflow','m_VerticalOverflow']})
        nodes.append({'path':'/'.join(c),'parent_chain':c[:-1],'layout_owner':'Viewed RectTransform fixed210x42 over ViewedBg in card; Content VerticalLayoutGroup owns card positions, no auto-size parent; text wraps with vertical overflow enabled','layout':props,'binding_review':f'Existing TFWText languageKey={KEY}; UI only toggles marker for original-pack location, no text override. Same key reused by ten coupon cards. Original RU27 chars wraps3 lines; new Вы смотрели retains viewed-card meaning and is expected one line without font/layout changes.'})
rows=list(csv.reader(io.StringIO(TSV.read_text(encoding='utf-8-sig')),delimiter='\t')); matches=[(i,row) for i,row in enumerate(rows) if row and KEY in row[0].split('|')];assert len(matches)==1
idx,row=matches[0];assert row[0]==KEY
baseline={'row_index':idx,'row':row,'header':rows[0],'tsv_sha256':hashlib.sha256(TSV.read_bytes()).hexdigest(),'key':KEY,'new_ru':'Вы смотрели','reuse_count':count}
(ROOT/'baseline.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2),encoding='utf-8')
report={'observed_at':datetime.datetime.now().isoformat(),'references':[str(PREFAB),str(TSV)],'targets':[str(TSV)],'nodes':nodes,'reuse_count':count,'prefab_sha256':hashlib.sha256(PREFAB.read_bytes()).hexdigest()}
ip=ROOT/'inspection.json';ip.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
mp=ROOT/'gui-evidence.json';m=json.loads(mp.read_text(encoding='utf-8'));m['inspection']=str(ip);mp.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'translation.json').write_text(json.dumps([{'key':KEY,'ru':'Вы смотрели'}],ensure_ascii=False,indent=2),encoding='utf-8')
print('key',KEY,'rows',len(matches),'card_reuse',count,'CN',row[3],'EN',row[4],'RU',row[11]);print(json.dumps(nodes,ensure_ascii=False))
