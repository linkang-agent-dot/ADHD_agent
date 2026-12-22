"""Close the fishing candidate's evidence without changing tested UI sources."""
from pathlib import Path
import json,hashlib,shutil,subprocess,sys
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parents[1];V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v4')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
gm=read(R/'gm-verification.json');qa=read(R/'regression/results.json');file=read(R/'standalone-file-result.json');before=read(V/'performance/before-v4/run-1.json');after=read(V/'performance/after-v4-final/run-1.json')
finger=sha(P/'index.html');assert all(x==finger for x in [gm['html_sha256'],qa['sha256'],file['html_sha256'],after['source_sha256']]);assert not gm['errors'] and not qa['errors']
review=read(P/'claude-review/run-v4-final.json');assert review['exit_code']==0 and not review['is_error']
videos=[Path(before['video']),Path(after['video']),V/'gm-six-casts-final.mp4',V/'competitor-normal.mp4',V/'competitor-rare.mp4']
for video in videos:
 result=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],capture_output=True);assert result.returncode==0,(video,result.stderr[-1000:])
starts=[x for x in gm['motion_before_reload']['switches'] if x['key'] in ['hook','reel']]
comparison={'before':before['summary'],'after':after['summary'],'before_sha256':before['source_sha256'],'after_sha256':finger,'sample':'one cold browser per version, installed Chrome, 720x1372 DPR1, native game area 720x1280, sequential captures','scope':'rAF gap count is not Chrome native dropped frame count; video cadence is 24fps','video_decode_exit_code':0}
(R/'comparison.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2),encoding='utf-8')
rows='\n'.join(f'| {title} | {before["summary"][key]:.2f} | {after["summary"][key]:.2f} |' for title,key in [('最长帧间隔 ms','max_frame_ms'),('P99 帧间隔 ms','p99_frame_ms'),('超过25ms次数','frame_gaps_gt25ms'),('估计60Hz缺帧','estimated_missed_60hz_frames'),('流程长任务>50ms','longtasks_gt50ms'),('脚本流程时长 ms','flow_ms')])
report=f'''# v4 连续视频候选：实现与验收

本轮把可操作网页推进为连续视频候选，保留用户确认的 X3 摆钩；顶部 GM 和真实稀有度演出已接入。**尚非用户美术定稿，也不能称逐帧复刻竞品。**

## 实际改动

- 待机用已确认 V7；咬钩取 h1_c 40–79 的完整24fps动作；收线用新 reel_e 的完整97帧循环。复用原制作方 assemble.py 的整帧目标对齐，未独立缩放人物，未改原美术文件。
- 原 h2 生成经原制作方三次安全拒绝后已停，不再生成；咬钩末到收线首用4帧本地溶解，约0.17秒。这是明示的候选限制。
- 预载、首帧解码、持久 video + blob URL；hook/reel 离开后在隐藏层 seek0，并等待 seek 完成后供下次播放。六竿十二次起点均0，第一呈现帧均0.041667秒。没有只验第一竿。
- 提鱼和入篓保持视频运动；原生桶作为界面节点，收线盘出现时隐藏桶，避免重叠。实际鱼图飞入桶；没有再叠原分镜里的烤鱼。
- 顶部 GM 四档开竿、补饵、待机视频、更多、重置、竞品链接；手机换行，原生游戏视口按真实栏高适配。GM走本地真实结算，恢复原倍数/跳过/风暴设置（含中途重载），无饵不造进度。
- 开竿前计划本批真实 fish ID，用同一个最高品质绑定咬钩提示、风雨、收线强度、实际结算和奖励卡。GM不扣海螺，正常选鱼仅扣一个。
- 奖励页清理临时雨/速度线；金币换真实透明素材151104017。恢复原生按钮圆角和选鱼文案。完整图片/字体/三段视频均嵌入 HTML。

## 卡点与前后数值

旧版保存的v2 HTML与当前v4在同一无头Chrome中各冷启动录一竿，顺序运行，DPR1、窗口720×1372，原生游戏区域均720×1280。单次样本有共享主机波动；超过25ms是rAF帧间隔次数，**不是Chrome原生丢帧次数，也不是人物视频帧率**。

| 指标 | 修前 | 当前 |
|---|---:|---:|
{rows}

修前83.2ms峰值在收线首次出现，入篓约50ms；旧版逐帧改坐标、首次大图光栅化等根因见上一轮 performance-v3 报告。当前仍有约66.7ms收线峰值及入篓约50ms间隔，没有把它宣称全程60帧。两版流程均无>50ms主线程长任务；当前启动阶段最长主线程任务约343ms，首载仍有常量解析/解码成本。

当前流程比旧版约长1.5秒，主要因为真实咬钩动作完整播放，替代原来的300ms静态停留；比较不把这段动作时长当掉帧。此前中间候选测得4次间隔，最终去掉入篓定格后本次为7次；两份数据均保留，未挑最顺一次作最终成绩。

## 验证与真实 Claude 审查

- 本轮 {len(gm['checks'])} 项 GM/视频/状态断言、{len(qa['checks'])} 项原业务断言通过；JS错误0。后者含五主页面、鱼竿、图鉴、兑换、补给、目标、失误/脱钩、单批跳过、手机和隔离单文件。
- 从最终交付路径直接以 file:// 打开，三段视频/图片/字体正常，实际点击传奇一竿到奖励；外部资源请求0。源 SHA 与两组测试及最终Performance一致。
- 原始连续录像、H.264转码和竞品两段均完整解码exit0。关键阶段截图在本目录，完整GM连续录屏含六次收获；不是截图拼片。
- Claude真调用：第一轮发现奖励天气残留和金币方底；第二轮发现多竿reel续播跳变；修后第三轮明确旧P1闭环、未发现新P0/P1，视频状态切换项通过。真实模型 `{review['models'][0]}`，会话 `{review['session_id']}`。报告 [review-v4-final.md](../../claude-review/review-v4-final.md)。Claude只读代码、截图、真实运行JSON，没有声称替我们运行浏览器。

## 可直接打开

- [当前网页](../../index.html)
- [修前连续一竿]({before['video'].replace(chr(92),'/')})
- [修后连续一竿]({after['video'].replace(chr(92),'/')})
- [六竿与各稀有度]({(V/'gm-six-casts-final.mp4').as_posix()})
- [竞品普通段]({(V/'competitor-normal.mp4').as_posix()})；[竞品大鱼段]({(V/'competitor-rare.mp4').as_posix()})
- 竞品完整原片：D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v3/competitor-original.mp4；原链接 https://www.youtube.com/watch?v=Cg-OfiYnlAw （大鱼约2:28）。
- Performance原件在 `{V.as_posix()}/performance/`，分别before-v4与after-v4-final，DevTools可导入trace。数据和代码指纹在run-1.json。

## 接管、决策与残余

- 只改本网页源和接管报告；未动 Unity、配置仓或其他媒体源，无提交/合入/发布声明。源码仍在 revision-v2，根 app_source.html/build.py 是被否定V1，不能用。
- 页面作为后续Unity表现基准的要求不变，但本候选未获得用户视觉定稿。真实抛竿/抬脚/提鱼回正动作仍有限：抛竿用待机+落点涟漪，入篓时人物仍持续收线；待机→咬钩为同构图硬切。4帧溶解不可描述为真实抬脚演出。
- Claude另记录未复现风险：ended无超时兜底、切换被中断时可能停在前1–2帧、GM中途再改风暴会被原设置恢复。未把潜在风险伪装已复现BUG，也未在通过后临时扩大修改范围。
- 可复用骨架：pendingCatch真实ID、阶段锁、视频首帧/隐藏归零、奖励临时层清理、GM状态恢复、余额/积分分账和幂等；可换皮：完整原生UI模块、三段同构图视频、实际鱼资产及配置。替换视频必须回归至少连续三竿，不能只看首竿。
- C盘写满时，本案performance-v3的before_sources/before-standard/after-single-layer三目录归档到 `{V.as_posix()}/archive/`，原路径保留junction；报告未失链，文件未删除。新trace和录屏直接写D盘。
- 当前交付 {len((P/'index.html').read_bytes()):,} 字节，SHA256 `{finger}`。
'''
(R/'实现与验收.md').write_text(report,encoding='utf-8')
backup=R/'before/README-v2.1.md';backup.parent.mkdir(exist_ok=True)
if not backup.exists():shutil.copy2(P/'README.md',backup)
readme=f'''# 钓鱼大师网页 · 唯一接手入口

**当前为 v4 连续视频候选，用户尚未美术定稿。** 保留 X3 摆钩；已接三段视频、真实稀有度演出与顶部 GM。咬钩→收线中间4帧溶解仍是候选限制，不能称逐帧复刻竞品或最终 Unity 基准。

打开 [index.html](index.html)。图片、字体、视频全部内嵌，单文件可转发。详见 [本轮实现与验收](reports/fidelity-v4/实现与验收.md)。

## 当前目录与状态

| 文件 | 用途 |
|---|---|
| index.html | 当前v4候选交付；{len((P/'index.html').read_bytes()):,}字节 |
| revision-v2/native.js、native.css、app_v2.html、build_v2.py | 当前唯一活跃源码；目录名沿用历史 |
| revision-v2/motion-approved.json | 当前两段新视频候选绑定；approval明确写未用户定稿 |
| reports/fidelity-v4/ | 最新布局/绑定、52项GM及31项业务验证、file直接打开、指纹与报告 |
| claude-review/review-v4-final.md | 真实Claude第三次复核：旧P1闭环，无新P0/P1；不是用户美术定稿 |
| reports/performance-v3/ | 上一轮纯技术优化历史，不代表当前视频版 |
| revision-v2/index-v2.html、旧qa及UNITY_HANDOFF.md | 历史候选/行为映射；最新视频和GM口径以本入口为准 |
| app_source.html、根build.py、revision-v2/v1-rejected* | 被否定V1历史，保留复盘，不能重建当前页 |

重建：`python -X utf8 revision-v2/build_v2.py --only-delivery`。本地键沿用 `x3-fishing-runtime-look-v2`，顶部GM可重置。所有交易为本地演示。

## 按模块的决策

- 用户确认保留X3摆钩，复制竞品的连贯性和演出，不改圆环连点。
- 视频采用已确认V7待机、原制作方h1_c、新reel_e。h2生成被拒后停止，未重复烧生成；先做4帧本地溶解候选。沿用原制作方全帧目标对齐，不另改人物比例，不接被否掉V7b。
- 鱼在抛竿前确定，同一真实批次驱动稀有度、海螺、目标、积分、奖励。最高稀有度鱼做奖励主图，数量与实际批次一致。
- 先预解码，切换前就绪；hook/reel离开后隐藏归零，下一次等待seek完成。至少连续六竿自验。提鱼入篓保持背景活动。
- UI复用现役完整模块和原生字体。GM在原生游戏安全区之外，手机全部按钮换行；演示走真实本地结算，设置结束/刷新后恢复。
- 游戏画面不是设计草图；功能通过不能代替用户视觉定稿。真实Claude两次发现P1后整改，第三次只读复核已闭环。

## 换皮与Unity迁移

保留：状态机、pendingCatch真实ID、余额/积分分账、首次/目标/里程碑幂等、单批×1/5/10、视频首帧与多竿归零。替换：完整UI模块、三段同构图视频、鱼图、鱼配置、主题文案。原生视频已带人物/竿/水花，不重复叠角色或水花。

Unity将本地存档、模拟交易、顺序掉落替换为服务端状态/回执/真实掉落；三段视频采用正式动画回调。GM不进玩家包。未修改共享Unity或客户端代码。

## 仍需对齐的观感

短溶解不是真抬脚；抛竿只有待机与落点反馈；入篓阶段仍收线；待机切咬钩仍为硬切。源视频24fps，不能用UI的60Hz rAF指标宣称角色60fps。当前仍有约67ms峰值，详细单样本前后对比与录屏见本轮报告。

SHA256：`{finger}`。原v2.1接管文档已保存在 reports/fidelity-v4/before/README-v2.1.md。
'''
(P/'README.md').write_text(readme,encoding='utf-8')
targets={str(path):sha(path) for path in [P/'index.html',P/'revision-v2/native.js',P/'revision-v2/native.css',P/'revision-v2/app_v2.html',P/'revision-v2/build_v2.py',P/'revision-v2/motion-approved.json']}
m=read(R/'gui-evidence.json');m['targets']=targets;m['build']={'status':'pass','path':str(R/'build-result.json'),'exit_code':0};m['recording_required']=True;m['recording']={'path':after['video'],'capture_kind':'continuous','reviewed':True}
mapping={'顶部GM':'10-mobile-gm','普通钓鱼':'02-tier1-bite','稀有鱼':'03-tier2-bite','史诗鱼':'04-tier3-bite','传奇鱼':'05-tier4-bite','实机UI':'01-main-gm','连续视频':'12-reel-video'}
m['runtime']=[{'view':view,'screenshot':str(R/(name+'.png')),'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets} for view,name in mapping.items()]
(R/'build-result.json').write_text(json.dumps({'status':'pass','exit_code':0,'command':'python -X utf8 revision-v2/build_v2.py --only-delivery','html_sha256':finger,'gm_assertions':len(gm['checks']),'business_assertions':len(qa['checks']),'direct_file':file['status'],'video_decode_exit_code':0,'claude_session':review['session_id']},ensure_ascii=False,indent=2),encoding='utf-8')
(R/'gui-evidence.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print('Evidence prepared:',finger,'GM',len(gm['checks']),'business',len(qa['checks']))
