import collections,csv,io,json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent/'CardBookJump_CertPreview_重做5416';inv=json.loads((HERE/'inventory.json').read_text(encoding='utf-8'));repo=r'C:\x3-project';base=inv['base'];csv.field_size_limit(2147483647)
def git(*args):return subprocess.check_output(['git','-C',repo,*args])
def table(name):
    rows=list(csv.reader(io.StringIO(git('show',base+':gdconfig/tsv/'+name+'.tsv').decode('utf-8-sig')),delimiter='\t'));return {r[0]:dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]}
books=table('CardGallaryBook__CardGallaryBook');groups=table('CardGallaryGroup__CardGallaryGroup');cards=table('CardGallary__CardGallary');rewards=table('Reward__Reward')
groupids=json.loads(books['1081002']['GroupID']);cardids=[str(c) for g in groupids for c in json.loads(groups[str(g)]['CardID'])];assert len(cardids)==len(set(cardids))==54
byreward=collections.defaultdict(list)
for r in rewards.values():byreward[r['RewardID']].append(r)
totals=collections.Counter();links=[]
def preview(rid,seen=()):
    assert rid not in seen and rid in byreward,(rid,seen)
    rr=byreward[rid];preview_ids={int(r.get('PreviewItem') or 0) for r in rr}-{0}
    if preview_ids:
        assert len(preview_ids)==1;return [(preview_ids.pop(),1)]
    result=[]
    for r in rr:
        assert r['DropType']=='1' and (not r.get('MaxNum') or r['MaxNum']==r['MinNum']),r
        if r['ItemType']=='3':
            assert r['MinNum']=='1';result+=preview(r['ItemID'],seen+(rid,))
        else:
            assert r['ItemType']=='1',r;result.append((int(r['ItemID']),int(r['MinNum'])))
    return result
for cid in cardids:
    rid=cards[cid]['BpFirstGotRewards'];assert int(rid)>0 and rid in byreward
    for item,num in preview(rid):totals[item]+=num
    links.append({'card':cid,'reward':rid})
ordered=[(x,totals[x]) for x in [52003,230017,230020,230019,7001,11004] if totals[x]]
assert len(ordered)==len(totals)==6
(HERE/'config_preview_proof.json').write_text(json.dumps({'base':base,'book':1081002,'groups':groupids,'card_count':54,'preview_order_totals':ordered,'links':links,'semantic':'Read all group cards regardless of ownership, sum BpFirstGotRewards; no cache object mutation'},ensure_ascii=False,indent=2),encoding='utf-8')
nodes=[];prefabs=['client/Assets/Res/UI/Prefab/Activity/UIActvMainPanel.prefab','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'];references=[]
for prefab in prefabs:
    raw=git('show',base+':'+prefab).decode('utf-8-sig');saved=HERE/Path(prefab).name;saved.write_text(raw,encoding='utf-8');references.append(str(saved))
    objects={};rects={};monos=[];instances=[]
    for m in re.finditer(r'^--- !u!(\d+) &(-?\d+)(?: stripped)?\r?\n(.*?)(?=^--- !u!|\Z)',raw,re.M|re.S):
        kind,ident,b=m.groups()
        if kind=='1':
            mm=re.search(r'^  m_Name: (.*)$',b,re.M)
            if mm:objects[ident]=mm.group(1)
        if kind=='224':
            go=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',b);parent=re.search(r'm_Father: \{fileID: (-?\d+)\}',b)
            if go and parent:rects[ident]={'go':go.group(1),'parent':parent.group(1),'block':b}
        if kind=='114':monos.append(b)
        if kind=='1001':instances.append(b)
    def names(ident):
        r=rects[ident];return (names(r['parent']) if r['parent'] in rects else [])+[objects.get(r['go'],r['go'])]
    for ident,r in rects.items():
        chain=names(ident);path='/'.join(chain)
        wanted=(Path(prefab).name=='UIActvMainPanel.prefab' and path.endswith('/Content')) or path.endswith('/Content/CertPanel/Paper/Rewards')
        if not wanted:continue
        layout={k:re.search(r'^  '+k+r': (.*)$',r['block'],re.M).group(1) for k in ['m_AnchorMin','m_AnchorMax','m_AnchoredPosition','m_SizeDelta','m_Pivot'] if re.search(r'^  '+k+r': (.*)$',r['block'],re.M)}
        children=[(cid,c) for cid,c in rects.items() if c['parent']==ident]
        child_block=re.search(r'^  m_Children:\r?\n((?:  - .*\r?\n)*)',r['block'],re.M)
        child_ids=re.findall(r'fileID: (-?\d+)',child_block.group(1)) if child_block else []
        layout['initial_child_count']=len(child_ids)
        layout['child_transform_ids']=child_ids
        layout['child_rects']=[{'name':objects.get(c['go']),'size_delta':re.search(r'^  m_SizeDelta: (.*)$',c['block'],re.M).group(1)} for _,c in children]
        layout['nested_prefab_overrides']=[dict(re.findall(r'propertyPath: (.*?)\r?\n      value: (.*?)\r?\n',b)) for b in instances if f'm_TransformParent: {{fileID: {ident}}}' in b]
        for b in monos:
            if f'm_GameObject: {{fileID: {r["go"]}}}' in b:
                for k in ['m_Enabled','m_Spacing','m_ChildAlignment','m_ChildControlWidth','m_ChildControlHeight','m_ChildForceExpandWidth','m_ChildScaleWidth']:
                    mm=re.search(r'^  '+k+r': (.*)$',b,re.M)
                    if mm:layout[k]=mm.group(1)
        nodes.append({'path':path,'parent_chain':chain[:-1],'layout_owner':'Existing prefab RectTransform '+ident,'layout':layout,'binding_review':'Handbook OnLoad binds Content/CertPanel, OpenCert reads Paper/Rewards; MainPanel OnLoad registers OnClickActivityTab, ShowActivityInfos marks automatic RefreshChildCount/SwitchTab. Source call chain statically inspected.'})
assert any('/CertPanel/Paper/Rewards' in x['path'] for x in nodes)
wt=Path(r'D:\x3p-wt-cardbook-jump-certpreview-df-20261112')
inspection={'references':references+[str(HERE/'df_UIActvMainPanel.cs'),str(HERE/'df_UICardBookHandbook.cs'),str(HERE/'config_preview_proof.json')],'targets':[str(wt/f) for f in inv['files']],'nodes':nodes,'root_causes':['Direct-window callback ignores mAutoSwitchingTab even during RefreshChildCount.SwitchTempTab','CertPreview remains four hardcoded prototype item totals despite black-page per-card config rewards'],'success_criteria':['Automatic direct-window callbacks do not open a full-screen window; manual direct clicks remain','Certificate reads actual book black first-got rewards and displays all kinds','Latest df fishing branch and purchasing/privilege paths retained','Offline compilation0, new nonDraft df MR with close/reopen; runtime explicitly unverified']}
(HERE/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=json.loads((HERE/'gui-evidence.json').read_text(encoding='utf-8'));ledger['inspection']=str(HERE/'inspection.json');ledger['acceptance_scope']='Implementation and offline MR delivery; runtime shared Unity not used, no GUI completion claimed.';(HERE/'gui-evidence.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=2),encoding='utf-8')
print('preview totals',ordered,'inspected nodes',len(nodes))
for n in nodes:print(n['path'],n['layout'])
