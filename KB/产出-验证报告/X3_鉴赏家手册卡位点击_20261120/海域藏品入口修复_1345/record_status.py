import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
check=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',str(ROOT/'gui-evidence.json'),'--phase','finish'],capture_output=True,encoding='utf-8')
data=json.loads(check.stdout)
assert data['passed'] is False and len(data['errors'])==2 and all(x.startswith('runtime:') for x in data['errors']),data
(ROOT/'gui-finish-check.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
note='''> **13:45批准后最新交付：海域藏品入口已按最小方案提交；新MR master !5953 / df !5954 均Draft，双支全量离线编译0错，未实机。**
>
> [本轮交付与待实机入口](C:/ADHD_agent/KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/海域藏品入口修复_1345/README.md)。master `227cef01aac`（含撤旧3行）、df `ee59aedd4b0`；功能分支已核远端SHA相同、未推提交0，未合主线。AO106113节日入口后仍可进手册，按leader新判据，17行仍必须保留，!5944 / !5941 **已去Draft恢复审查**，不再沿用此前“不并17行”的建议。master撤旧代码与手册修复资源AB须同批DLC。
>
> 已向leader申请B之后共享Unity交接及本次临时入口C#叠加/重编专项授权，尚未获交接；本轮未动共享Unity/主仓源码。GUI inspect过、finish仅缺2类新鲜运行证据，未complete。下面暂停和技术验证内容均保留为历史，状态以本段及本轮README为准。

'''
for p in [ROOT.parent/'README.md',Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498.md')]:
    old=p.read_text(encoding='utf-8')
    if '13:45批准后最新交付' not in old:p.write_text(note+old,encoding='utf-8')
memory=Path('C:/ADHD_agent/CodexMemory/MEMORY.md')
line='''
- [海域藏品入口已提交13:45批准版11-20](../KB/产出-验证报告/X3_鉴赏家手册卡位点击_20261120/海域藏品入口修复_1345/README.md)：新Draft master!5953/227cef01aac、df!5954/ee59aedd4b0，2入口C#复用原普通册筛选，master另删!5940旧3行；冻结全量7724/7729源均0错308警告，正常push且远端一致。重要覆盖：leader以全部保留入口是否还进手册为判据，AO106113→Festival点章/Nav/DailyPack仍进Handbook，所以17行仍必需，!5944/!5941已去Draft审查，旧“不并”结论作废。撤旧代码须和17行资源AB同批DLC；不能单发撤旧。新入口未实机，GUI finish仅缺两类runtime、未complete；Unity B占用，已申请后续交接与临时入口CS叠加重编专项授权，未获即不碰共享。master交zhangli/df交leader，本窗未合未发DLC。
'''
if '海域藏品入口已提交13:45批准版11-20' not in memory.read_text(encoding='utf-8'):
    with memory.open('a',encoding='utf-8') as f:f.write(line)
print(json.dumps({'gui':data,'report_updated':True,'runtime':'未实机'},ensure_ascii=False))
