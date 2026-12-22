import hashlib,json,math,subprocess
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
kb=Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示')
awm=r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
job='20261117-144940-633701';runid='20261118-025143-529'
source=root/'viewer_sources/b9d243aba635ec89_capture_460ee45710ee_8a7d91d81b3a'
out=root/'viewer_results'/job/'out'/job;run=out/'runs'/runid
verify=json.loads(subprocess.check_output([awm,'verify',job,'--json'],cwd=source,text=True,encoding='utf-8'))
assert verify['matches'] is True
(root/'viewer_v2_verify.json').write_text(json.dumps(verify,indent=2),encoding='utf-8')
devices=json.loads(subprocess.check_output([awm,'devices','--json'],text=True,encoding='utf-8'))
device=next(d for d in devices if d['serial']=='5a6cd7d3')
assert device['status']=='ready' and not device.get('job'),device
(root/'viewer_v2_release_device.json').write_text(json.dumps(device,ensure_ascii=False,indent=2),encoding='utf-8')
session=json.loads((out/'session-report.json').read_text(encoding='utf-8'))
completion=json.loads((out/'final-completion.json').read_text(encoding='utf-8-sig'))
probe=json.loads((out/'final-probe.json').read_text(encoding='utf-8-sig'))
assert session['automation_passed'] and session['new_viewer_uninstalled'] and session['other_package_paths_unchanged'] and not session['errors']
rows=[json.loads(line) for line in (run/'frames.jsonl').read_text(encoding='utf-8-sig').splitlines() if line.strip()]
assert len(rows)==128 and completion['mode']=='full_original_timeline' and completion['capture_complete'] is True
assert math.isclose(sum(r['duration_seconds'] for r in rows),10.666666666666,abs_tol=1e-10)
images=[]
for index,row in enumerate(rows):
    p=run/'frames'/'black_crow_world_default'/row['file']
    assert row['index']==index
    with Image.open(p) as im:assert im.size==(2048,2048);im.verify()
    images.append({'index':index,'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
assert len({i['sha256'] for i in images})==128
report={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'job_id':job,'run_id':runid,'source':str(source),'output':str(out),'run_directory':str(run),'verify':verify,'device_release':device,'session':session,'completion':completion,'probe':probe,'images':images,'game_presentation_accepted':False,'boundary':'Full original world Timeline sampled; terrain/world UI/postprocessing absent. Dynamic visual acceptance and derivative GIF remain parent review.'}
(kb/'viewer_v2_result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
summary='''
## v2 黑鸦原 Timeline 全周期已真机回收

- 任务 `20261117-144940-633701`：passed / exit 0，54.7 秒，`awm verify matches=true`；输入指纹 `db564c703208677ba7932ae554b8ad9acf4ca616395d8b57289b72bd1391aee9`。
- 实际 APK 0.2.0/code2、ARMv7，70,033,829 字节，SHA256 `b9d243aba635ec895b005da201d5e91dad1be9283a85239b5d30333b0e41495b`。完整内嵌配置只改授权五字段：captureRequested=true、captureMode=cycle、fps12、2048、dist50；保留22原包/root字段/原时长。
- 同任务先 probe，后新 run `20261118-025143-529` 采样。mode=full_original_timeline，128/128 PNG、128 行 frames.jsonl；全图2048方形且128个不同SHA。hold总和10.666666666666秒，末采样10.583333333333334、末hold0.08333333333266602秒。完整PNG已本地逐件verify。
- 当前任务输出：`D:\\gamelab_cache\\la_device_presentation_20261117\\viewer_results\\20261117-144940-633701\\out\\20261117-144940-633701\\`。run内有frames.jsonl、frame_metadata.json、frames/black_crow_world_default；本进程日志、probe/completion与包清单在任务根。
- runner最小补充全周期mode、PNG与JSONL数量、逐帧时刻/正hold、hold总时长核验；未扩测试框架，未改APK/Unity工程。中帧000064目视模型正置、阴影和底部粒子可见，无粉材质；完整动态目视与GIF派生交主对话。
- 取齐后只卸本次新viewer；other_package_paths_unchanged=true。fresh核OnePlus ready/无job，证据D盘viewer_v2_release_device.json。未启动Editor，未改原LA进度/账号，未开手机录屏。
- game_presentation_accepted仍false：原地形/世界UI/后处理未加载，不冒称完整游戏实景。主对话下一步：按真实逐帧hold生成可看动效，目视全周期、审模型与特效是否完整，再决定图库呈现；原LA实机四款入口仍0/4。
- 机器接管入口：[viewer_v2_result.json](viewer_v2_result.json)。
'''
handoff=kb/'handoff.md';text=handoff.read_text(encoding='utf-8')
if '## v2 黑鸦原 Timeline 全周期已真机回收' not in text:handoff.write_text(text+summary,encoding='utf-8')
readme=kb/'README.md';text=readme.read_text(encoding='utf-8')
start=text.index('**独立播放器当前结果：**');end=text.index('\n',start)
text=text[:start]+'**独立播放器当前结果：** v2 黑鸦原 Timeline 完整周期已回收：128帧、12fps、2048、10.666666666666秒，逐帧时刻/hold与全量PNG核验通过。任务passed/exit0、verify=true，新viewer已卸、设备已释放。原地形／UI／后处理未加载，最终游戏展示与动态目视仍待主对话验收。见 [v2机器结果](viewer_v2_result.json)、[运行协议](播放器运行协议与回收.md)，[v1首帧记录](viewer_v1_result.json)保留。'+text[end:]
text=text.replace('v1 已完成实际安装、probe 与单帧闭环；具体证据见上方机器结果，完整周期等待主对话审首帧后派发。','v1 首帧与 v2 完整 Timeline 周期均已回收；具体证据见上方机器结果，下一步由主对话目视及生成动效。')
readme.write_text(text,encoding='utf-8')
protocol=kb/'播放器运行协议与回收.md';text=protocol.read_text(encoding='utf-8')
if '## v2 本轮实际结果' not in text:protocol.write_text(text+'\n## v2 本轮实际结果\n\nv2 0.2.0/code2 已真机运行，任务20261117-144940-633701 passed/exit0、verify=true。full_original_timeline，128帧/12fps/2048，逐帧JSONL与hold总时长10.666666666666秒已验；使用完整原配置授权近景dist50。新viewer回收后卸载、设备ready无job。以 [viewer_v2_result.json](viewer_v2_result.json) 为最新机器证据；本文前述v1/准备阶段文字是历史边界。最终游戏展示仍未验收。\n',encoding='utf-8')
print(json.dumps({'report':str(kb/'viewer_v2_result.json'),'device_ready':True,'png_count':len(images),'duration':completion['captured_duration_seconds'],'frame64':images[64]['path']},ensure_ascii=False))
