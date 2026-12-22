"""Keep the handover entry and Codex index aligned with immutable delivery receipts."""
import json
from pathlib import Path
from datetime import datetime
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));progress=read(A/'批量303_范围与进度.json');n=progress['self_verified_count'];reg=read(A/'批量原生作业.json')
for g,j,i in [('R001','20261120-014138-b2c470','ss_bulk_encode_R001_0942_py39'),('010','20261120-014402-f68f28','ss_bulk_encode_010_0945_py39')]:reg['jobs'][g].update(encode_job=j,encode_input=i)
(A/'批量原生作业.json').write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
p=A/'README.md';text=p.read_text(encoding='utf-8-sig');marker='<!-- SS_BULK_CURRENT_BEGIN -->';end='<!-- SS_BULK_CURRENT_END -->';block=marker+'\n\n## 当前批量进展（'+datetime.now().astimezone().isoformat()+'）\n\n首10已获07:54批准；余303中当前新增自验'+str(n)+'，未自验'+str(303-n)+'，不把原生任务完成或编码candidate计为合格。精确ID/SHA与批准状态取总manifest、批量303_范围与进度及各冻结报审目录。首批84根全跑：57自验、11视觉暂扣、16源材质/原Animator时钟/单帧诊断阻塞（后续救回另记，不改此历史）。新定位29201111/29201112已补原DLC并全PPtr闭合，原生job20261120-014122-887121；29200957/29201472/29201368全原区间复验job20261120-013902-435289，仅取消首帧诊断前置，源与宿主/材质/边缘/时钟/最终像素门禁不变。\n\n其余217的原根结构/脚本依赖证据在E盘批量303/其余219_原根结构总账.json与原脚本运行依赖审计.json。1890个NightElement SpriteRenderer的原m_Sprite为0，另119个无本地renderer引用；原ARM64 OnEnable调用AssetManager.LoadAsset(SpriteName,isSprite=true)，需原精灵索引及脚本宿主恢复，不能删脚本/造sprite/靠离线默认状态冒充。当前未宣称这217合格。\n\n接管执行工具：ss_bulk_submit_native（fresh设备/worker门禁）→ss_bulk_encode_stage（1..10原区间）→ss_bulk_collect（仅回传编码原PNG ZIP，避免重复原帧占盘）→ss_bulk_review_images（原表分段便于看清）→实际目视后ss_bulk_visual_note→ss_bulk_publish（精确接受子集，held不计）。每轮新输入/冻结报审不原地覆盖；正式批准另出SHA回执。\n\n所有新媒体E盘，D≥5GiB；未改网页，未下载/安装游戏APK。Nova首10于08:27已批，余10自验+16079 G5已合并剩余11_合并报审_0922，仍待leader。\n\n'+end
if marker in text:text=text[:text.index(marker)]+block+text[text.index(end)+len(end):]
else:text=text.split('\n',1)[0]+'\n\n'+block+'\n'+text.split('\n',1)[1]
p.write_text(text,encoding='utf-8')
M=Path('C:/ADHD_agent/CodexMemory/MEMORY.md');lines=M.read_text(encoding='utf-8-sig').splitlines()
for k,line in enumerate(lines):
 if line.startswith('- [SS314主城世界映射'):
  lines[k]='- [SS314主城原DLC与303批量11-20](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/SS_01a1f316/README.md)：07:54首10已批ready=true；303范围另计，当前新增自验'+str(n)+'待leader，逐批精确ID/SHA与接触表在冻结目录，原生/编码完成不等于合格。v4原45/45 Sprite平面/Gamma/GLES3，原源不改、无游戏APK、工具卸载。新MechaDragon三键是唯一casefold索引匹配，不是缺源。217原脚本分支仍需恢复，Night原Sprite为空/运行时按名加载，禁删MB冒充；大媒体E，D≥5GiB，仅夜班写网页。'
 if line.startswith('- [LW原Nova21重试'):
  lines[k]='- [LW原Nova21重试及批准11-20](../KB/竞品节日限定知识库/美术资产/交付暂存/A主城_20261119/LW_Nova重试_01a1f316/README.md)：20自验+16079单点G5待判；08:27精确首10已获leader通过，正式leader已批_批01_0827/manifest.json，16035/16218小主体标签保留。余10自验+16079已合并剩余11_合并报审_0922，仍待批；批准不重复计A。V23原Nova程序集/UVapply/64像素原生背景，16088 V25保原空根Director+原自动子Timeline，不能泛套；全部工具卸载归还、媒体E、不改网页。'
M.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(json.dumps({'SS_bulk_self_verified':n,'SS_pending':303-n,'README':str(p),'index_updated':True}))
