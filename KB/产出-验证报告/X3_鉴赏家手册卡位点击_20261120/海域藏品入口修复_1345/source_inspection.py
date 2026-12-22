import hashlib,json,re,subprocess
from pathlib import Path
if __name__ != '__main__':
    raise ImportError('source_inspection is a standalone evidence CLI')
ROOT=Path(__file__).parent
refs=ROOT.parent/'入口原界面_只读核查_20261120'
targets=[];nodes=[];versions={};routes={}
def git(wt,*args):return subprocess.check_output(['git','-C',str(wt),*args]).decode('utf-8-sig')
for tag,target in [('master','master'),('df','dev_festival')]:
    wt=Path(f'D:/X3Worktrees/cardbook-sea-entry-{tag}-20261120')
    assert not git(wt,'status','--porcelain').strip()
    sha=git(wt,'rev-parse','HEAD^').strip();versions[tag]={'base':sha,'target':target,'worktree':str(wt)}
    paths=['client/Assets/Scripts/UI/Player/UIPlayerInfo.cs','client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs']
    if tag=='master':paths.append('client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs')
    for p in paths:
        f=wt/p;targets.append(str(f));dest=ROOT/'before'/tag/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(subprocess.check_output(['git','-C',str(wt),'show',sha+':'+p]))
    snapshot=ROOT/'source'/tag;snapshot.mkdir(parents=True,exist_ok=True)
    for p in ['client/Assets/Res/UI/Prefab/Player/UIPlayerInfo.prefab','client/Assets/Scripts/UI/Actv/UIActvCardBookFestivalEntry.cs','client/Assets/Scripts/UI/CardBook/UICardBookFestival.cs','client/Assets/Scripts/UI/CardBook/FestivalAlbumNavigation.cs','client/Assets/Scripts/UI/CardBook/UICardBookDailyPack.cs']:
        t=git(wt,'show',sha+':'+p);(snapshot/Path(p).name).write_text(t,encoding='utf-8')
    prefab=(snapshot/'UIPlayerInfo.prefab').read_text(encoding='utf-8')
    docs={m.group(1):m.group(0) for m in re.finditer(r'^--- !u!\d+ &(-?\d+)[^\n]*\n(?:(?!^--- !u!).*\n?)*',prefab,re.M)}
    go=next((i,d) for i,d in docs.items() if re.search(r'^  m_Name: Btn_CardBook$',d,re.M))
    rect=next(d for d in docs.values() if d.startswith('--- !u!224 ') and f'  m_GameObject: {{fileID: {go[0]}}}\n' in d)
    layout={k:v for k,v in re.findall(r'^  (m_AnchorMin|m_AnchorMax|m_AnchoredPosition|m_SizeDelta|m_Pivot): (.+)$',rect,re.M)}
    gen=(wt/'client/Assets/Scripts/UI/Gen/Auto_UIPlayerInfo.cs').read_text(encoding='utf-8-sig')
    binding=next(l.strip() for l in gen.splitlines() if '"Root/BgDown/BtnGroup/Btn_CardBook"' in l)
    nodes.append({'path':f'{tag}: UIPlayerInfo/Root/BgDown/BtnGroup/Btn_CardBook','parent_chain':['UIPlayerInfo','Root','BgDown','BtnGroup'],'layout_owner':'Existing prefab RectTransform; this change only filters the book ID passed by the bound click handler.','layout':layout,'binding_review':binding+'; OnBtnCardBookTrigger passes automatic selection as an explicit BookId; Entrance only filters missing/invalid BookId.'})
    route=[]
    for p,needle in [('UIActvCardBookFestivalEntry.cs','Show<UICardBookFestival>'),('UICardBookFestival.cs','Show<UICardBookHandbook>'),('FestivalAlbumNavigation.cs','Show<UICardBookHandbook>'),('UICardBookDailyPack.cs','Show<UICardBookHandbook>')]:
        text=(snapshot/p).read_text(encoding='utf-8');hits=[{'line':i,'code':l.strip()} for i,l in enumerate(text.splitlines(),1) if needle in l]
        assert hits,(p,needle)
        route.append({'file':p,'sha256':hashlib.sha256((snapshot/p).read_bytes()).hexdigest(),'hits':hits})
    routes[tag]=route
(ROOT/'versions.json').write_text(json.dumps(versions,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'手册仍可达_静态证据.json').write_text(json.dumps(routes,ensure_ascii=False,indent=2),encoding='utf-8')
nodes.append({'path':'master: UICardBookHandbook.OnLoad legacy 3-line fallback','parent_chain':['UICardBookHandbook','OnLoad','Slot','Card'],'layout_owner':'No layout change; remove the superseded runtime field assignment, serialize the listener in the separate handbook prefab MR.','layout':{'change_kind':'code only','existing_resource_binding_evidence':str(ROOT.parent/'runtime/v2-all-nine-listeners.json')},'binding_review':'Old OnLoad assignment is too late for the original Slot template Start; new master entry MR removes it as explicitly authorized; !5944 already contains the equivalent removal.'})
inspection={'references':[str(refs/'核查报告.md'),str(refs/'原详情卡位绑定静态核实.json'),str(ROOT.parent/'runtime/coverage.json')],'targets':targets,'nodes':nodes}
(ROOT/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((ROOT/'gui-evidence.json').read_text(encoding='utf-8'));m['inspection']=str(ROOT/'inspection.json');m['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in targets};m['build']={'status':'pending','reason':'Implementation not yet compiled'};m['runtime_status']='pending: shared Unity B owns; request sent to leader';(ROOT/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'versions':versions,'target_count':len(targets),'handbook_still_reachable':True},ensure_ascii=False))
