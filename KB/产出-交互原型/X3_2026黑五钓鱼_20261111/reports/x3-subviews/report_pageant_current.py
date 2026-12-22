import hashlib
import importlib.util
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

root = Path(__file__).resolve().parents[2]
reports = Path(__file__).resolve().parent
sid = '01a1ca97-f558-7391-a3b5-ec94c04db9cf'
html = root / 'index.html'
result = json.loads((reports / 'results.json').read_text(encoding='utf-8'))
sha = hashlib.sha256(html.read_bytes()).hexdigest()
assert sha == result['html_sha256'], '录屏对应版本与交付不符'
names = {'piggy':'存钱罐','world':'世界榜','daily':'每日榜（非每日补给）',
         'rank-reward':'排行奖励','rod':'鱼竿礼包（已按用户恢复原图）',
         'achievement':'成就礼包','baitpacks':'补饵礼包','basket':'鱼篓',
         'select':'选鱼','book':'图鉴','record':'纪录','info':'规则',
         'itemtips':'道具预览','confirm':'确认','target-before':'目标集满前',
         'skip-single-result':'单条结算','worldrecord':'世界纪录结算',
         'levelup':'升级解锁','target-after':'刷新后新目标可见'}
lines = [f"| {names.get(v['view'],v['view'])} | {v['video_seconds']:.3f}s |" for v in result['subviews']]
body = f'''# 选美参考标准：当前交付回执

17:45参考标准已经用于当前交付，本次核对并回报既有实现，不重复改界面。用户后来要求恢复鱼竿礼包原图的指令继续优先。

- 参考页：`{root / 'reports/reference-pageant-proto/index.html'}`；做法分析：[参考页做法要点](参考页做法要点.md)。可复用25项内嵌组件见 `pageant-reusable-assets.json`，原型使用九宫格弹窗、原生标题/关闭/按钮/道具切图；本地状态交互，不连接真实支付。参考字体为微软雅黑/PingFang，钓鱼继续用已嵌入P2Burbank。
- 大师范围子界面/数据差异已按此标准实现；[逐页参照和对比](子界面对齐总表.md)、[范围与工时](范围与工时_当前交付.md)。兑换/每日补给/战令/拼图范围外，代码素材保留；不要求Unity逐像素一致。
- 保留已批普通/传奇/NEW结算、V7d无鱼拉线、正式A猪、透明局部天气与甲板鱼篓。目标完成立即整组重抽，同批余鱼计入新组。礼包数值/限次/购买状态保留，鱼竿视觉按用户最新指令使用原图。
- 当前HTML：`{html}`，{html.stat().st_size:,}字节；SHA256 `{sha}`。两份GUI finish本次检查均通过；已存在的截图/录屏与当前源指纹一致。本次未改源码或追加用户已取消的检查项。
- 真实Claude独立复审：`{root / 'claude-review/review-rod-async-final.md'}`，无P0/P1；不据此宣称无卡顿或Unity已进包。

干净连续录屏：`{result['video']}`（73.60秒，无GM/说明，普通两竿＋传说一竿＋子界面）。以下为最新源版本时间点，替代早期74.20秒记录：

| 子界面/状态 | 出现时间 |
|---|---:|
{chr(10).join(lines)}

额外目标逻辑刷新发生65.803s；71.146s为结算/纪录/升级弹窗关闭后新组可见，不是延迟刷新。剩余本轮网页开发0小时；leader接手带登录发布。上游45002旧文案另列，切换仍有偶发帧峰值，未因参考标准扩大改动范围。
'''
out = reports / '选美参考标准_当前交付回执.md'
out.write_text(body, encoding='utf-8')
proc = subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py',
    'report','--session',sid,'--status','完成','--msg',body],capture_output=True,text=True,encoding='utf-8')
print(proc.stdout,proc.stderr)
proc.check_returncode()

# A late dispatch can clear the session pointer; re-associate only checked,
# unchanged evidence. Never create a new implementation or dispatcher exemption.
spec = importlib.util.spec_from_file_location('fishing_gui_sop',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py')
sop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sop)
manifest = reports / 'performance-recheck/gui-evidence.json'
assert not sop.check(manifest)
pointer = sop.session_path(sid)
state = sop.load_state(pointer)
if not state.get('manifest'):
    before = dict(state)
    state.update(manifest=str(manifest.resolve()),active=True,paused=False)
    sop.write(pointer,state)
    sop.write(reports / 'performance-recheck/pageant-report-ledger-resume.json',{
        'before':before,'after':state,'at':datetime.now(timezone.utc).isoformat(),
        'reason':'Late reference dispatch cleared pointer; existing evidence passed finish, no GUI changes.'})
subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py',
    'complete','--session-id',sid],check=True)
print('REPORT',out)
