import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r'D:\gamelab_cache\la_device_presentation_20261117')
KB = Path(r'C:\ADHD_agent\KB\竞品节日限定知识库\美术资产\LA_真机展示')
AWM = r'C:\Users\linkang\AppData\Local\awm\bin\awm.exe'
JOBS = [('probe', '20261117-141927-459fdb'), ('capture', '20261117-142302-5a9236')]
devices = json.loads(subprocess.check_output([AWM, 'devices', '--json'], text=True, encoding='utf-8'))
device = next(d for d in devices if d['serial'] == '5a6cd7d3')
assert device['status'] == 'ready' and not device.get('job'), device
(ROOT / 'viewer_v1_release_device.json').write_text(json.dumps(device, ensure_ascii=False, indent=2), encoding='utf-8')
report = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'package': 'com.tap4fun.competitorpreview', 'apk_sha256': 'b6680700745c04afd5676bd015d08057586b9b39b09e79aef5a66850aa47c01e', 'device_release': device, 'game_presentation_accepted': False, 'runs': []}
for mode, job in JOBS:
    out = ROOT / 'viewer_results' / job / 'out' / job
    data = {name: json.loads((out / name).read_text(encoding='utf-8-sig')) for name in ['session-report.json', 'final-completion.json', 'final-probe.json']}
    session, completion = data['session-report.json'], data['final-completion.json']
    assert session['automation_passed'] and session['new_viewer_uninstalled'] and session['other_package_paths_unchanged']
    assert completion['done'] is True and completion['ok'] is True
    images = []
    for p in out.rglob('*.png'):
        images.append({'path': str(p), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    report['runs'].append({'mode': mode, 'job_id': job, 'output': str(out), **data, 'images': images})
report['boundary'] = 'v1 single t=0 source-camera frame only; original terrain/world UI/postprocessing absent. No full-period/GIF or final game-display acceptance.'
(KB / 'viewer_v1_result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
summary = '''
## v1 真机闭环已完成（单帧诊断，非最终展示）

- Probe `20261117-141927-459fdb`、capture `20261117-142302-5a9236` 均 passed / exit 0，`awm verify matches=true`。
- 实际 APK SHA256 `b6680700745c04afd5676bd015d08057586b9b39b09e79aef5a66850aa47c01e`，独立包 0.1.0/code1、ARMv7；OpenGLES3 / Adreno740 / Gamma，22 bundles，5 粒子、1 Animator、1 Director，原 Timeline 10.666666666666 秒/Loop，errors 为空。
- Capture 仅把 APK 内完整配置的 captureRequested 改 true，保持原 dist100/fov10/angle44.375；实际生成一张 2048×2048 PNG，146,695 字节，SHA256 `8021a4fd348f45496a6c8da6838b3e0b794f11ce7ed64f35aac2d4d8522607b3`。
- 图路径：`D:\\gamelab_cache\\la_device_presentation_20261117\\viewer_results\\20261117-142302-5a9236\\out\\20261117-142302-5a9236\\runs\\20261118-022504-964\\frames\\black_crow_world_default\\frame_000000.png`。目视黑鸦堡垒正置、有源阴影、无粉材质；原 dist100 主体较小、蓝底。
- `mode=single_original_camera_frame`、`frames_written=1`、`game_presentation_accepted=false`。原地形、世界 UI、后处理未加载，t=0 不证明完整粒子/动画周期，不能把 capture_complete 当成完整 GIF 完成。
- 两次任务均回收后只卸本次新 viewer，原 LA 与其它包路径清单一致；新鲜设备清单确认 OnePlus ready/无 job，证据 D 盘 `viewer_v1_release_device.json`。原 LA guest/序章进度保留。
- 接管入口：[viewer_v1_result.json](viewer_v1_result.json)。主对话先看首帧，再决定独立 v2 完整周期；本条线不自行启动 v2，不跑任何 Editor，不修改共享图库。
'''
handoff = KB / 'handoff.md'
text = handoff.read_text(encoding='utf-8')
if '## v1 真机闭环已完成' not in text:
    handoff.write_text(text + summary, encoding='utf-8')
readme = KB / 'README.md'
text = readme.read_text(encoding='utf-8')
old = '**独立播放器后续入口：** [播放器运行协议与回收](播放器运行协议与回收.md)。运行脚本及离线检查已准备，尚无 viewer APK、尚未提交／安装；当前不能称 Shader／Timeline／目标帧已通过。'
new = '**独立播放器当前结果：** 原 Shader／Timeline 的 Android GLES3 probe 与黑鸦堡垒源镜头单帧已通过；两次任务已回收、verify、卸载新 viewer 并释放设备。只有 t=0 单帧，原地形／UI／后处理未加载，完整动画和最终游戏展示仍未验收。见 [机器结果](viewer_v1_result.json) 与 [运行协议](播放器运行协议与回收.md)。'
assert old in text
text = text.replace(old, new).replace('APK 尚未提供，本条线尚未安装或验证该播放器。', 'v1 已完成实际安装、probe 与单帧闭环；具体证据见上方机器结果，完整周期等待主对话审首帧后派发。')
readme.write_text(text, encoding='utf-8')
protocol = KB / '播放器运行协议与回收.md'
text = protocol.read_text(encoding='utf-8')
old = '**当前仅完成脚本准备和离线检查；没有提供／安装播放器 APK，也没有提交新的设备任务。**'
assert old in text
text = text.replace(old, '**当前 v1 已跑通真机 probe 和单帧回收，两次 passed/exit0、verify=true；只输出一张源镜头 t=0 图，未完成周期或游戏最终展示。**')
text = text.replace('尚未验证实际 viewer 安装、启动、Shader、Timeline、PNG 生成与清理；这些需要主对话给出已构建 APK 后跑真机。', '上述 preparation 报告是运行前历史记录；实际安装、启动、Shader/Timeline、PNG 与清理已由 v1 两次任务验证，最新事实见 viewer_v1_result.json。完整周期与游戏最终展示仍未验收。')
protocol.write_text(text, encoding='utf-8')
print(json.dumps({'report': str(KB / 'viewer_v1_result.json'), 'device_ready': True, 'probe_job': JOBS[0][1], 'capture_job': JOBS[1][1], 'game_presentation_accepted': False}, ensure_ascii=False))
