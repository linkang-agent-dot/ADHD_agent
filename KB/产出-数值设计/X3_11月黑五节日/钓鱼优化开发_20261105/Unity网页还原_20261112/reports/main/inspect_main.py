"""Extract the real prefab anchors and current layout/bindings before changes."""
from pathlib import Path
import json, re, hashlib

ROOT = Path(r'E:/x3p-wt-fishing-web-restore-20261112')
OUT = Path(__file__).parent
PREFAB = ROOT/'client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab'
SCRIPTS = ROOT/'client/Assets/Scripts/UI/Actv/FishingGame'
WEB = Path(r'C:/ADHD_agent/KB/产出-交互原型/X3_2026黑五钓鱼_20261111/revision-v2')
docs = {}
for block in re.split(r'(?m)^--- ', PREFAB.read_text(encoding='utf-8')):
    match = re.match(r'!u!(\d+) &(\d+)', block)
    if match:
        docs[match[2]] = (int(match[1]), block)
gos, rects, components = {}, {}, {}
for key, (kind, block) in docs.items():
    def scalar(name):
        m = re.search(r'^  '+name+r': (.*)$', block, re.M)
        return m.group(1) if m else None
    if kind == 1:
        gos[key] = {'name': scalar('m_Name'), 'active': scalar('m_IsActive')}
    go = scalar('m_GameObject')
    if go:
        goid = re.search(r'fileID: (\d+)', go).group(1)
        components.setdefault(goid, []).append({'classID':kind,'script':scalar('m_Script'),'enabled':scalar('m_Enabled')})
    if kind == 224 and go:
        father = scalar('m_Father')
        rects[key] = {'goid':goid,'father':re.search(r'fileID: (\d+)',father).group(1),
                      'layout':{x:scalar(x) for x in ['m_AnchorMin','m_AnchorMax','m_Pivot','m_AnchoredPosition','m_SizeDelta','m_LocalScale']}}

def chain(key):
    rect = rects[key]
    return (chain(rect['father']) if rect['father'] in rects else []) + [gos.get(rect['goid'],{}).get('name','?')]

wanted = ('ActivityInfo','BtnBook','BtnPkg','BtnGift','BtnPiggyBank','FIshBasket','VideoBackground','Content2','LeftPanel','FishingBtn1','FishingBtn2','FishingBtn3','DeckProgress')
nodes=[]
for key, rect in rects.items():
    names=chain(key)
    if any(x in names for x in wanted):
        nodes.append({'path':'/'.join(names), 'parent_chain':names[:-1],
                      'layout_owner':'Prefab RectTransform; runtime overrides in ActivityLayout/BottomBar/RankColumn. Content/BG Animation owns transition transforms until Stop().',
                      'layout':rect['layout']|{'active':gos.get(rect['goid'],{}).get('active'),'components':components.get(rect['goid'],[])},
                      'binding_review':'Auto_UIActivityFishGame.OnAutoLoad binds the original paths once. Reparenting must occur after binding; current manual partials retain those references.'})

names=['UIActivityFishGame.cs','UIActivityFishGame.ActivityLayout.cs','UIActivityFishGame.BottomBar.cs','UIActivityFishGame.MultiplierLayout.cs','UIActivityFishGame.RankColumn.cs','UIActivityFishGame.Reeling.cs','UIActivityFishGame.SurfEffect.cs','UIActivityFishGame.WebLayout.cs','UIActivityFishGame.CatchFlow.cs']
data={'references':[str(PREFAB),str(WEB/'native.js'),str(WEB/'native.css'),str(WEB/'x3_views.js'),str(SCRIPTS.parent.parent/'Gen/Auto_UIActivityFishGame.cs')],
      'targets':[str(SCRIPTS/n) for n in names], 'nodes':nodes,
      'prefab_sha256':hashlib.sha256(PREFAB.read_bytes()).hexdigest(),
      'capture_phase':'before_main_layout_edits',
      'code_owners':{'target':'RankColumn.BuildTargetColumn / PlaceSideButtons','safearea':'ActivityLayout.FitActivityContent','bottom':'BottomBar.LayoutBottomBar','video':'UIActivityFishGame.PlayFishingVideo/PlayFishingVideoClip','result':'OnReward immediately switches idle and ShowResult (missing lift/flight)'},
      'web_reference':{'canvas':[720,1280],'target':[606,184,108,466],'book':[500,700,100,133.333],'piggy':[16,858,112,126],'cast':[204,1052,300,82],'multi':[514,1066,54,54],'select':[612,944,105,125],'basket_ground':[474,1000],'basket_size':[182,169],'basket_scale':1.3,'basket_mouth':[474,924.7421875]}}
OUT.mkdir(parents=True,exist_ok=True)
(OUT/'inspection.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'nodes':len(nodes),'inspection':str(OUT/'inspection.json'),'prefab_sha256':data['prefab_sha256']},ensure_ascii=False))
