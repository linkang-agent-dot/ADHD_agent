import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).parent
PREV=ROOT.parent/'海域藏品入口修复_1345'
files=['UI/Player/UIPlayerInfo.cs','UI/CardBook/UICardBookEntrance.cs','UI/CardBook/CardGroupItem.cs','UI/CardBook/UICardBook.cs']
targets=[];versions={}
for tag in ('master','df'):
    wt=Path(f'D:/X3Worktrees/cardbook-sea-entry-{tag}-20261120')
    def git(*a):return subprocess.check_output(['git','-C',str(wt),*a]).decode('utf-8-sig').strip()
    assert not git('status','--porcelain')
    versions[tag]={'worktree':str(wt),'head_before':git('rev-parse','HEAD'),'branch':git('branch','--show-current')}
    for rel in files:
        f=wt/'client/Assets/Scripts'/rel;targets.append(str(f));out=ROOT/'before'/tag/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(f.read_bytes())
inspection={'references':[str(PREV/'inspection.json'),str(ROOT.parent/'入口原界面_只读核查_20261120/核查报告.md'),'C:/ADHD_agent/KB/_自动流水/BUG排查/20261116_集卡册节日册进普通界面/mr_desc.md','D:/SeaEntryRuntime_20261120_1412/screens/02_海域藏品_原大收藏家主书架.png','D:/SeaEntryRuntime_20261120_1412/screens/03_原卡册_章节详情.png'],'targets':targets,'nodes':[{'path':'UIPlayerInfo/Root/BgDown/BtnGroup/Btn_CardBook → UICardBookEntranceData','parent_chain':['UIPlayerInfo','Root','BgDown','BtnGroup'],'layout_owner':'Existing player-info button layout unchanged; pass original-view context through UIData.','layout':{'button_binding':'Auto_UIPlayerInfo:77 OnBtnCardBookTrigger','entry_ui':'UICardBookEntrance','detail_ui':'UICardBook'},'binding_review':'Keep original view must also guard TryRedirectToFestival on SelectNewCard, not just choose ordinary default.'},{'path':'UICardBookEntrance/Content/ContTop/BtnSwitchRoot/Layout/Title1','parent_chain':['UICardBookEntrance','Content','ContTop','BtnSwitchRoot','Layout'],'layout_owner':'Existing title RectTransform; fit measured single-line text within its actual width, do not guess coordinates.','layout':{'text_binding':'m_TitleText=LocalizationMgr.Get(bookCfg.LcName)','theme_binding':'bookCfg.DisplayKey2/3','known_failure':'11-16 festival title wrapped and black group text on dark theme'},'binding_review':'Use existing ordinary-book presentation resources only for original-view context while keeping actual selected book IDs/rewards/card images.'},{'path':'UICardBookEntrance/CardGroupItem → UICardBookData → UICardBook','parent_chain':['UICardBookEntrance','Content','Bg','MiniGame_Bg_book2','ScrollRectEntrance','ViewPort','Content'],'layout_owner':'Existing original chapter/grid/detail prefabs; keep group art/data, take readable original background styles from ordinary presentation book.','layout':{'group_art':'actual group DisplayKey','group_background':'DisplayKey1/2','detail_background':'book DisplayKey2/3'},'binding_review':'CardGroupItem default opens UICardBook; carry original-view flag and preserve other callers default false. No edits to Festival or Handbook.'}]}
(ROOT/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'versions.json').write_text(json.dumps(versions,ensure_ascii=False,indent=2),encoding='utf-8')
m=json.loads((ROOT/'gui-evidence.json').read_text(encoding='utf-8'));m['inspection']=str(ROOT/'inspection.json');m['targets']={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in targets};m['build']={'status':'pending'};m['runtime_status']='new scope not tested; shared Unity returned to leader';(ROOT/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'files':len(targets),'shared_unity_touched':False}))
