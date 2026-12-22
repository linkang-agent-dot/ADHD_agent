"""验证派单交付的源MR、双三秒媒体与浏览器对比产物。"""
from pathlib import Path
from datetime import datetime, timezone
import subprocess, json, urllib.request, os, hashlib

WT = Path(r'C:\x3p-wt-siren-puzzle-20261030')
ART = Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\海妖拼图纪念卡_20261030')
P = ART/'私密与剧情_v3_窗边'
CASE = Path(__file__).resolve().parent
EXPECTED = '8128d483f0a10c4c89ce24bc33da5b6c93d813d2'
req = urllib.request.Request('https://git.tap4fun.com/api/v4/projects/2859/merge_requests/4705', headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']})
with urllib.request.urlopen(req, timeout=30) as response:
    mr = json.load(response)
assert mr['sha'] == mr['diff_refs']['head_sha'] == EXPECTED
assert mr['state'] == 'opened' and mr['work_in_progress'] is True
assert mr['target_branch'] == 'dev_festival_11'
videos = []
for side in ['face1', 'face2']:
    f = WT/f'client/Assets/Res/Video/Memory/video_memorial_card_111_{side}.mp4'
    probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]))
    v = probe['streams'][0]
    assert len(probe['streams']) == 1 and v['codec_name'] == 'h264' and v['pix_fmt'] == 'yuv420p'
    assert v['nb_frames'] == '72' and v['r_frame_rate'] == '24/1' and float(probe['format']['duration']) == 3
    videos.append({'path':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'width':v['width'],'height':v['height'],'codec':v['codec_name'],'duration':3,'audio_streams':0,'frames':72,'fps':24})
report = {
    'verified_at_utc':datetime.now(timezone.utc).isoformat(),
    'source_commit':EXPECTED, 'mr_url':mr['web_url'], 'mr_source_sha':mr['sha'], 'mr_wip':mr['work_in_progress'],
    'target_merged':False, 'shared_runtime_updated':False, 'videos':videos,
    'user_authorization':'用户：你验收一下画风对比，OK就过；三张新静态已按委托验收通过，不重复询问',
    'comparison_html':str(P/'海妖纪念卡_新旧画风对比.html'),
    'comparison_screenshot':str(P/'浏览器画风对比_实显.png'),
    'comparison_render_review':'8 originals fully loaded; reference pair and three old/new pairs complete, equal CSS frame and contain; no cropped content or missing assets',
    'default_browser_open':'Start-Process final HTML succeeded; screenshot QA performed separately in Chrome headless',
    'scope':'本次leader派单的画风审核/源配置替换/MR更新/3秒媒体文件完成；未声称游戏完整验收或上线；用户暂停本会话录屏继续生效'
}
(CASE/'leader派单_20261030_1147回报证据.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
f = P/'浏览器画风对比_资源校验.json'
r = json.loads(f.read_text(encoding='utf-8'))
r.update(render_exit=0,screenshot=report['comparison_screenshot'],screenshot_sha256=hashlib.sha256((P/'浏览器画风对比_实显.png').read_bytes()).hexdigest(),render_review=report['comparison_render_review'],default_browser_open=report['default_browser_open'])
f.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
f = ART/'_目录说明.md'
old = f.read_text(encoding='utf-8')
if '## 新旧画风浏览器对比' not in old:
    line = '\n## 新旧画风浏览器对比\n\n[打开单文件对比页](私密与剧情_v3_窗边/海妖纪念卡_新旧画风对比.html)：上方人形v2与已定首面v5，下面私密/剧情1/剧情2各一组旧新同尺寸并排；8张完整原图内嵌，无外部资源。最终路径已真实渲染并逐组目视，截图和资源SHA校验位于同目录，默认浏览器打开请求已执行。leader派单回报证据在数值案的leader派单_20261030_1147回报证据.json；不代表游戏内验证。\n'
    assert f.read_text(encoding='utf-8') == old
    f.write_text(old+line,encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
