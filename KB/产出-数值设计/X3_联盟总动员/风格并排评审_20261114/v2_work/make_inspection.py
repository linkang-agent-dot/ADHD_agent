import json,hashlib
from pathlib import Path
W=Path(__file__).parent;R=W.parent
def parse(fn):
    rows=[]
    for line in (W/fn).read_text(encoding='utf-8',errors='ignore').splitlines():
        p=line.split()
        if len(p)>=6 and '/' in p[-1] and 'x' in p[1]:
            rows.append({'anchorMin':p[0],'size':p[1],'pos':p[2],'anchorMax':p[3],'pivot':p[4],'path':p[-1]})
    return rows
reg=parse('inspect_regatta_rects.txt')
def node(path,owner,binding):
    r=next(x for x in reg if x['path'].endswith(path))
    return {'path':r['path'],'parent_chain':r['path'].split('/')[:-1],'layout_owner':owner,'layout':r,'binding_review':binding}
nodes=[node('Root/TabBar','RectTransform 拉伸锚点(0,0)-(1,0)，高177；子页签各自锚底居中，无 LayoutGroup','UIActvGuildRegatta.cs 页签点击切页；v2 只换 sprite，不动绑定'),
 node('Root/TabBar/BtnBack','RectTransform 左中锚 114x104','返回点击；v2 改为 IPO 150 命中框，实装时核对不与 Tab_Race 重叠（Race 左边 200，返回框右边 160）'),
 node('Root/TabBar/Tab_Race','RectTransform 锚底居中 144x159','选中态由代码切 Img_On/Img_Off；v2 用 fenye/fenye2 分别挂 On/Off'),
 node('Root/TopNav_Task','RectTransform 锚顶居中 191x132','UIActvGuildRegatta.cs:43 点击 OnTabTaskTrigger；FitNavLabel 动态缩字号（:76）'),
 node('Root/TopNav_Task/Img_LabelBg','父 TopNav_Task，173x41 @y-45','无绑定，纯 sprite；v2 换 Common_frame_blackBg')]
for r in reg:
    if 'Board' in r['path']:
        nodes.append({'path':r['path'],'parent_chain':r['path'].split('/')[:-1],'layout_owner':'RectTransform 锚顶居中（Board Root）','layout':r,'binding_review':'UIActvGuildRegattaBoard 刷新/次数文案由代码写 Txt；v2 只换底图 sprite'})
insp={'references':[str(R/'v2预审_子代理_20261116.md')]+[str(W/f) for f in ('inspect_ipo_sprites.txt','inspect_bottomtab_sprites.txt','inspect_board_sprites.txt','inspect_regatta_sprites.txt','inspect_ipo_tabpage_rects.txt')],
 'targets':[str(R/'build_effects_v2.py')],'nodes':nodes,
 'note':'效果图阶段不改 prefab；节点数据来自 x3_prefab_rect_dump.py / unity_prefab_sprites.py 对 x3-project client（local/df-20261114）实测'}
(W/'inspection.json').write_text(json.dumps(insp,ensure_ascii=False,indent=1),encoding='utf-8')
m=json.loads((W/'gui-evidence.json').read_text(encoding='utf-8'))
m['inspection']=str(W/'inspection.json')
m['targets']={str(R/'build_effects_v2.py'):hashlib.sha256((R/'build_effects_v2.py').read_bytes()).hexdigest()}
(W/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=1),encoding='utf-8')
print(len(nodes))
