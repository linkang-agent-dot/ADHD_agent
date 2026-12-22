from pathlib import Path
import json,hashlib,statistics,subprocess,shutil,re,io,base64,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;P=R.parent.parent;S=P/'revision-v2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
before=[load(R/'before-standard'/f'run-{i}.json') for i in range(1,4)]
after=[load(R/'after-single-layer'/f'run-{i}.json') for i in range(1,4)]
assert all(x['source_sha256']==sha(P/'index.html') for x in after)
assert all(x['source_sha256']==sha(R/'before_sources'/'index.html') for x in before)
qa=load(R/'regression'/'results.json');assert qa['sha256']==sha(P/'index.html') and not qa['errors']
def run(args,log):
 p=subprocess.run(args,capture_output=True);(R/log).write_bytes(p.stdout+p.stderr);assert p.returncode==0,(log,p.returncode);return p
run([shutil.which('node'),'--check',str(S/'native.js')],'javascript-check.log')
font=ImageFont.load_default(size=14)
for label,data in [('before-standard',before[0]),('after-single-layer',after[0])]:
 video=Path(data['video']);run([shutil.which('ffmpeg'),'-v','error','-i',str(video),'-f','null','-'],label+'/decode.log')
 run([shutil.which('ffprobe'),'-v','error','-show_format','-show_streams','-of','json',str(video)],label+'/video-probe.json')
 run([shutil.which('ffmpeg'),'-i',str(video),'-vf','blackdetect=d=0.04:pix_th=0.05:pic_th=0.99','-an','-f','null','-'],label+'/blackdetect.log')
 frames=R/label/'video-review';frames.mkdir(exist_ok=True)
 run([shutil.which('ffmpeg'),'-y','-i',str(video),'-vf','fps=2,scale=160:284',str(frames/'frame-%03d.png')],label+'/frames.log')
 files=sorted(frames.glob('frame-*.png'));sheet=Image.new('RGB',(6*168,math.ceil(len(files)/6)*310),'#111a24');draw=ImageDraw.Draw(sheet)
 for i,path in enumerate(files):
  x=i%6*168+4;y=i//6*310;draw.text((x,y+2),f'{i/2:.1f}s',font=font,fill='white');sheet.paste(Image.open(path).convert('RGB'),(x,y+23))
 sheet.save(R/label/'video-contact.png')
 public=video.parent/('before-one-cast.mp4' if label=='before-standard' else 'after-one-cast.mp4')
 run([shutil.which('ffmpeg'),'-y','-i',str(video),'-t','10','-c','copy','-movflags','+faststart',str(public)],label+'/public-trim.log')
 run([shutil.which('ffmpeg'),'-v','error','-i',str(public),'-f','null','-'],label+'/public-decode.log')
 data['raw_video']=data['video'];data['video']=str(public)
 if label=='after-single-layer':run([shutil.which('ffmpeg'),'-y','-ss','7.5','-i',str(video),'-frames:v','1',str(R/'regression'/'22-basket-video.png')],label+'/basket-frame.log')
shots=list(qa['screenshots'].items())
for start in range(0,len(shots),14):
 sheet=Image.new('RGB',(7*184,704),'#111a24');draw=ImageDraw.Draw(sheet)
 for i,(name,path) in enumerate(shots[start:start+14]):
  im=Image.open(path).convert('RGB');im.thumbnail((176,321));x=i%7*184+4;y=i//7*352;draw.text((x,y+3),name,font=font,fill='white');sheet.paste(im,(x,y+25))
 sheet.save(R/'regression'/f'contact-{start//14+1}.png')
analyses={label:[load(R/label/f'run-{i}-analysis.json') for i in range(1,4)] for label in ['before-standard','after-single-layer']}
def decode_max(label):return max(row['max_ms'] for a in analyses[label] for row in a['phase_costs'] if row['event']=='ImageDecodeTask')
gaps=lambda xs:[x['summary']['frame_gaps_gt25ms'] for x in xs]
layouts=lambda xs:[x['cdp_metrics_delta']['LayoutCount'] for x in xs]
peak=lambda xs:[round(x['summary']['max_frame_ms'],1) for x in xs]
startup=lambda xs:[max((e['ms'] for e in x['summary']['startup_longtasks']),default=0) for x in xs]
comparison={'before_sha256':before[0]['source_sha256'],'after_sha256':sha(P/'index.html'),'before_bytes':(R/'before_sources'/'index.html').stat().st_size,'after_bytes':(P/'index.html').stat().st_size,'before_frame_gaps_gt25ms':gaps(before),'after_frame_gaps_gt25ms':gaps(after),'before_max_frame_ms':peak(before),'after_max_frame_ms':peak(after),'before_layout_counts':layouts(before),'after_layout_counts':layouts(after),'before_decode_max_ms':decode_max('before-standard'),'after_decode_max_ms':decode_max('after-single-layer'),'before_video':before[0]['video'],'after_video':after[0]['video'],'qa_checks':len(qa['checks']),'qa_errors':qa['errors'],'all_images_checked_each_view':True,'previous_index_v2_unchanged':sha(S/'index-v2.html')==sha(R/'before_sources'/'index.html'),'remaining':'Still-image storyboard holds and occasional GPU frame spikes remain; no seamless-video claim.'}
(R/'comparison.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2),encoding='utf-8')
for label,xs in [('before-standard',before),('after-single-layer',after)]:
 (R/label/'summary.json').write_text(json.dumps([x['summary'] for x in xs],ensure_ascii=False,indent=2),encoding='utf-8')
reduction=(1-sum(gaps(after))/sum(gaps(before)))*100
rows='\n'.join(f'| {i+1} | {peak(before)[i]} → {peak(after)[i]} | {gaps(before)[i]} → {gaps(after)[i]} | {layouts(before)[i]} → {layouts(after)[i]} | {before[i]["summary"]["longtasks_gt50ms"]} → {after[i]["summary"]["longtasks_gt50ms"]} |' for i in range(3))
report=f'''# 黑五钓鱼网页 v3：卡点、修改与前后验证

当前页面已更新，资源/布局/首次解码负担下降；**不能宣称全程无掉帧，人物连续动作仍未接入。** 正式比较使用同机 Chrome、同一输入脚本、720×1280、DPR1，前后各3次冷浏览器；第1轮均连续录屏，其余2轮不录屏。当前视频节点数=0，页面是静态分镜切换，不存在可供修复的 video new/seek/循环接缝。

## 前后数值

“帧间隔次数”=rAF间隔>25ms的次数；不是Chrome原生丢帧计数。原始每帧数据和60Hz估计缺帧数均在run JSON。共享主机/无头Chrome有波动，不能把这里的数字冒充手机或前台Unity帧率。

| 轮次 | 最长帧间隔 ms（前→后） | >25ms次数（前→后） | Layout次数（前→后） | 一竿主线程长任务>50ms（前→后） |
|---|---|---|---|---|
{rows}

- 三轮合计帧间隔次数：{sum(gaps(before))} → {sum(gaps(after))}（下降{reduction:.1f}%）；中位数 {statistics.median(gaps(before))} → {statistics.median(gaps(after))}。
- 三轮最坏帧间隔：{max(peak(before))} → {max(peak(after))}ms；但最长帧中位数 {statistics.median(peak(before))} → {statistics.median(peak(after))}ms，**并非每轮都改善，第三轮仍有约67ms峰值**。
- Layout中位数：{statistics.median(layouts(before))} → {statistics.median(layouts(after))}；流程内ImageDecodeTask最大：{decode_max('before-standard'):.3f} → {decode_max('after-single-layer'):.3f}ms（解码提前到加载阶段，不是说浏览器再无decode事件）。
- 首次加载最长主线程任务：{startup(before)} → {startup(after)}ms。加载与一竿的统计分开，预解码的成本没有隐去。
- HTML：{comparison['before_bytes']/1e6:.2f}MB → {comparison['after_bytes']/1e6:.2f}MB（十进制），仍全图片/字体内嵌；旧index-v2镜像未改={comparison['previous_index_v2_unchanged']}。

## 卡在哪一步、多少ms、原因

详查原始trace=`before/run-1.trace.json`，定位摘要=`before/run-1-analysis.json`；下列为同一时间窗关联，GPU Flush是等待/光栅化墙钟时间，不能当JS执行耗时相加。

| 步骤 | 修前实测 | 机制与处理 |
|---|---|---|
| 首次进入 | 详查3轮有221～398ms主线程长任务；标准采样另见上表 | 37.8MB常量/旧资源解析与首解码；剔除204个未用导出/旧图鉴页等资源，保留动态字典引用与状态家族 |
| 抛竿/等待/咬钩/出鱼/入篓切图 | 标准trace各阶段首ImageDecodeTask约11～24ms | 先前换src后才解码；加载屏内await decode并保留资源引用；同状态不重复写同一data URI |
| 收线盘首次显示 | 详查83.4ms帧间隔，同窗RasterWorker 86.17ms，GPU Flush85.69ms | 原盘2039×1135，仅显示390×208；网页内嵌导出为747×416，保留2倍密度，原PNG不改 |
| 收线指针循环 | 一竿Layout约171～175次 | rAF逐帧写left/top；改translate3d，进度width改scaleX，控件独立绘制边界 |
| 奖励卡首次出现 | 详查ImageDecodeTask34.50ms；标准采样result约16～23ms | 纸卡/光晕/鱼图提前decode，当前正式流程最大解码见上表 |
| 镜头与震屏 | 代码中两者都覆盖camera.transform | 改WAAPI additive transform，震动叠加在推拉之上，保留单场景合成表面 |
| 人物停拍与姿态跳切 | 当前video=0，每阶段只有一张分镜图 | **本轮没有伪造连续视频。** 静态姿态保持仍会有“顿”的观感，需美术线确认的咬钩/收线连续片与循环片 |

## 改了什么 / 没采用什么

交付：decode预加载与缓存、HUD绑定去重、transform指针/进度、单场景加法震屏、按显示密度嵌入收线盘、未使用资源裁剪。玩法窗口、鱼饵/积分/领奖、原图/配色/人物大小均不改。

试过但**未交付**：双全屏图层淡入、全组GPU预热、额外场景合成层。它们未稳定改善峰值，候选中曾出现20次>25ms间隔或99.9ms最长间隔，已撤去；排查数据保留在after-final / after-verified / after-stable等目录，不作为当前版结果。只保留可控负担下降的单表面方案，未通过挑选最顺的一次隐藏波动。

当前仍可能出现50～67ms GPU/调度峰值，最大卡顿未彻底消除；P95/P99及每帧事件看原始run JSON。Loop无缝目前无从验收（video=0）。新动作视频由既有美术线生产，本窗口未改其他媒体或Unity。

## 录屏与证据

- 修前一竿：[{Path(before[0]['video']).name}]({before[0]['video'].replace(chr(92),'/')})
- 修后一竿：[{Path(after[0]['video']).name}]({after[0]['video'].replace(chr(92),'/')})
- 两条均为真实Chrome连续录制，交付版仅从完整原片连续保留0～10秒（已包含返回待机），没有拼帧；全片H.264可解码。原始完整录像仍见各run JSON；时间片联系表：before-standard/video-contact.png、after-single-layer/video-contact.png。
- 正式Chrome Performance文件：before-standard/run-1.trace.json、after-single-layer/run-1.trace.json，可导入DevTools Performance。3轮原始数据/源码SHA在各自run-1/2/3.json；机器对比=comparison.json。
- 整页回归：{len(qa['checks'])}项通过，JS错误0，{len(qa['screenshots'])}张状态截图，逐页检查全部图片内嵌且完成解码；包括普通/高级/脱钩/十连/购买/图鉴/兑换/手机/隔离单文件。regression/results.json 与 contact-1/2.png。
- 当前网页SHA：`{sha(P/'index.html')}`；修前SHA：`{before[0]['source_sha256']}`。

## 接管与范围

生产改动仅当前index.html及revision-v2内构建/JS/CSS源码；app_v2.html已回到原单场景结构。root README、旧index-v2、旧QA、美术源文件、配置仓与共享Unity不改。修前完整HTML及源码保存在before_sources。无提交/MR/部署声明。

重建：`python -X utf8 revision-v2/build_v2.py --only-delivery`；回归：本目录regression_v3.py；性能：profile_cast.py（正式类别--trace-profile standard）。不要并行跑性能录制与转码/回归。重测必须关联当前HTML的SHA，详细GPU诊断类别比标准类别扰动更大，二者不可混作单组统计。

下一步：leader直接看前后两条录像；若反馈主要是人物停拍，接美术线已确认的视频后再做视频首帧就绪/预解码/循环接缝验收，不能用这份静态分镜的技术优化冒充最终实机视觉已通过。
'''
(R/'性能优化报告.md').write_text(report,encoding='utf-8')
(R/'build-result.json').write_text(json.dumps({'status':'pass','exit_code':0,'sha256':sha(P/'index.html'),'checks':len(qa['checks']),'errors':qa['errors'],'before_video':before[0]['video'],'after_video':after[0]['video'],'video_decode_exit_code':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(comparison,ensure_ascii=False,indent=2))
