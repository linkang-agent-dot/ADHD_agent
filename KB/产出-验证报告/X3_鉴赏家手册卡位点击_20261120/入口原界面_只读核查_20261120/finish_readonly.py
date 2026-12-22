import json, sys
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).parent
CASE=ROOT.parent
sys.path.insert(0,str(CASE))
from mr_ops import request

expected={5944:'4245483e4d9d5500edec6cf119bcd7f9551603e2',5941:'440cb1102fcec3840a00fd91bd4de0ecce872cfb'}
checks=[]
for iid,sha in expected.items():
    m=request('GET',f'/projects/2859/merge_requests/{iid}')
    check={'iid':iid,'state':m['state'],'draft':m.get('draft',m.get('work_in_progress')),'sha':m['sha']}
    assert check['state']=='opened' and check['draft'] is True and check['sha']==sha,check
    checks.append(check)
(ROOT/'MR最终只读回执.json').write_text(json.dumps({'checked_at':datetime.now().isoformat(),'mrs':checks},ensure_ascii=False,indent=2),encoding='utf-8')

note='''> **最新状态 2026-11-20 11:53：按用户“从海域藏品进入、走原界面”的新意见，!5944 / !5941 已恢复 Draft，停止推送，旧点击补丁暂缓。**
>
> 只读核查已完成：[入口与原界面核查报告](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/入口原界面_只读核查_20261120/核查报告.md)。玩家信息“海域藏品”的显式BookId可绕过51ee自动选册过滤；已列原主书架/原章节详情的最小改动点、其他入口影响及两张实机对照。待leader转用户确认界面层级与黑金功能去向后再实施。本轮未动Unity/游戏代码/配置。
>
> 以下为此前点击修复的技术验证历史，不代表新业务方案已获确认，也不代表当前MR可合并。

'''
for path in [CASE/'README.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:
    old=path.read_text(encoding='utf-8')
    if '最新状态 2026-11-20 11:53' not in old:
        path.write_text(note+old,encoding='utf-8')

memory=Path('C:/ADHD_agent/CodexMemory/MEMORY.md')
entry='''
- [海域藏品入口/原界面只读核查11-20](../KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/入口原界面_只读核查_20261120/核查报告.md)：用户改口“从海域藏品进、走原界面”，覆盖此前手册点击交审状态；!5944/!5941恢复Draft，禁止续推/合入，待leader转用户确认。海域藏品在UIPlayerInfo下方按钮，421行GetCardBookIdAuto后显式传册号，绕过51ee无参自动过滤；原主书架Entrance与原章详情UICardBook须分清。Festival345–350覆盖旧详情回调开手册；Nav136及DailyPack299(缺黑金资格的一键全买)仍可进手册，不能盲替换。AO106113组168与解锁actvstart106911不同；保留HUD组宿主和51ee本地化/大奖预览修复。现状11-20实机黑金手册/原10-26大收藏家主界面两图已归档，非同层级截图；未新占Unity/改游戏代码。
'''
if '海域藏品入口/原界面只读核查11-20' not in memory.read_text(encoding='utf-8'):
    with memory.open('a',encoding='utf-8') as f:f.write(entry)

report=(ROOT/'核查报告.md').read_text(encoding='utf-8')
for required in ['51ee824242c','UIPlayerInfo.cs:421','UICardBookFestival.cs:345','UICardBookDailyPack.cs:290','AO106113','未改游戏代码']:
    assert required in report,required
for pic in json.loads((ROOT/'截图来源.json').read_text(encoding='utf-8')):
    assert (ROOT/pic['file']).read_bytes()==Path(pic['source']).read_bytes()
print(json.dumps({'mrs':checks,'report':str(ROOT/'核查报告.md'),'screenshots':2,'unity_calls_this_investigation':0,'game_code_changes_this_investigation':0},ensure_ascii=False))
