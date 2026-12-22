from pathlib import Path
import re
import subprocess
p = Path(__file__).parent
s = (p / 'prototype.template.html').read_text(encoding='utf-8')
guild_screen_overlay = '<div class="guildScreenshotHome"><img src="assets/guild-main-reference.png" alt="公会主界面截图"><button class="guildRouteHotspot" data-nav="map" aria-label="进入联盟总动员">进入联盟总动员</button></div>'
s = s.replace('<section class="screen" id="gardenScreen">', '<section class="screen" id="gardenScreen">' + guild_screen_overlay, 1)
s = re.sub(r'<nav class="reviewTabs".*?</nav>', '', s, flags=re.S)
s = s.replace('<!--ROUTE_SCREEN-->', (p / 'route-screen.html').read_text(encoding='utf-8'))
s = s.replace('<section class="screen" id="loadoutScreen"', (p / 'competitor-screen.html').read_text(encoding='utf-8') + '\n<section class="screen" id="loadoutScreen"', 1)
s = s.replace('<section class="stage">', '<section class="stage"><nav class="reviewTabs" aria-label="原型视图切换"><button data-nav="map">航道主界面</button><button data-nav="board">我们的任务池</button><button data-nav="competitor">竞品参考</button></nav>', 1)
s = s.replace('</style>', (p / 'visual.css').read_text(encoding='utf-8') + '\n' + (p / 'route.css').read_text(encoding='utf-8') + '</style>', 1)
s = s.replace('联盟总动员 · UI 拼装交互原型', '联盟总动员 · X3 UI交互稿')
s = s.replace('参考既有 AIDocs 的层级、弹窗、反馈和响应式规则；公会主屏参考视频截图拼装；航道采用现有帆船成品图与可操作 UI，手机画布会随容器缩放。', '任务框架参考竞品三列连续任务池，视觉使用 X3 深海金属、金色描边与青蓝高亮组件；手机画布会随容器缩放。')
s = s.replace('<div class="boardTitle">联盟任务中心</div>', '<div class="boardTitle">任务</div>')
s = s.replace('<div class="boardBg"></div><button class="boardBack"', '<img class="boardBg boardSkin" src="assets/x3ui/panel-body-fixed.png"><div class="boardBg boardShade"></div><button class="boardBack"')
s = s.replace('<button data-board="log">记录</button><button data-board="merit">荣誉</button>', '<button data-board="log">日志</button><button data-board="merit">功勋</button>')
s = s.replace('任务、排名、记录、荣誉页签分别展示独立内容；任务仅在完成后可领取，前往会先进入可验证的模拟完成步骤。', '任务区按竞品参考采用三列连续任务池，包含可接取、进行中、完成、放弃冷却和过期清理状态；排名、日志、功勋页签分别展示独立内容。')

def replace_placeholder_icons(html: str) -> str:
    replacements = {
        '◈ 16.2万': '<i class="x3Icon honor miniIcon"></i>16.2万',
        '✦ 1076': '<i class="x3Icon gem miniIcon"></i>1076',
        '◉<br>航道': '<i class="x3Icon rank"></i><br>航道',
        '✦<br>荣誉': '<i class="x3Icon honor"></i><br>荣誉',
        '🎁<br>奖励': '<i class="x3Icon chest"></i><br>奖励',
        '🏆<br>排名': '<i class="x3Icon rank"></i><br>排名',
        '<b>⚔</b>任务': '<b class="x3Icon task"></b>任务',
        '<b>🎁</b>奖励': '<b class="x3Icon chest"></b>奖励',
        '<b>⚓</b>舰队': '<b class="x3Icon pack"></b>舰队',
        '<b>✦</b>荣誉': '<b class="x3Icon honor"></b>荣誉',
        '<span class="avatar">♟</span>': '<span class="avatar"><i class="x3Icon task"></i></span>',
        '<span class="avatar">✿</span>': '<span class="avatar"><i class="x3Icon honor"></i></span>',
        "content:'✷'": "content:''",
        "content:'◈ '": "content:''",
    }
    for old, new in replacements.items():
        html = html.replace(old, new)
    return html

s = replace_placeholder_icons(s)
s = s.replace('<!--RUNTIME-->', '<script>\n' + (p / 'prototype.js').read_text(encoding='utf-8') + '\n</script>')
(p / '联盟总动员-UI交互稿_src.html').write_text(s, encoding='utf-8')

# The deliverable is intentionally self-contained. Keep the committed asset-inlined
# shell, then refresh only the runtime and review CSS from the source pieces.
base = subprocess.check_output([
    'git', 'show', 'HEAD:AIDocs/alliance/mobilization/联盟总动员-UI交互稿.html'
], cwd=p.parent.parent.parent, text=True, encoding='utf-8')
base = base.replace('<section class="screen" id="gardenScreen">', '<section class="screen" id="gardenScreen">' + guild_screen_overlay, 1)
base = re.sub(r'<nav class="reviewTabs".*?</nav>', '', base, flags=re.S)
base = base.replace('联盟总动员 · X3 UI交互稿', '联盟总动员 · 可交互原型 + 落地结构')
base = base.replace(
    '任务框架保留竞品九宫格逻辑，视觉使用 X3 深海金属、金色描边与青蓝高亮组件；手机画布会随容器缩放。',
    '原型覆盖主城入口、活动航道、三列连续任务池、双门槛奖励、排名、日志、功勋、宝箱与联盟编队；顶部可在 X3 方案与竞品原图间直接对比，右侧控制台可复现权限、失败、领取和装备状态。'
)
# Keep the self-contained deliverable in lockstep with the editable route source.
# The committed HTML is the asset-inlined shell, so replace only the route section
# before the final pass inlines its current image references.
route_start = base.find('<section class="screen raceScreen" id="mapScreen"')
route_end = base.find('<section class="screen"', route_start + 1) if route_start >= 0 else -1
if route_start >= 0 and route_end >= 0:
    base = base[:route_start] + (p / 'route-screen.html').read_text(encoding='utf-8') + '\n' + base[route_end:]
base = base.replace('任务区按竞品参考采用九宫格槽位', '任务区按竞品参考采用三列连续任务池')
base = base.replace('<section class="screen" id="loadoutScreen"', (p / 'competitor-screen.html').read_text(encoding='utf-8') + '\n<section class="screen" id="loadoutScreen"', 1)
base = base.replace('<section class="stage">', '<section class="stage"><nav class="reviewTabs" aria-label="原型视图切换"><button data-nav="map">航道主界面</button><button data-nav="board">我们的任务池</button><button data-nav="competitor">竞品参考</button></nav>', 1)
base = replace_placeholder_icons(base)
runtime = (p / 'prototype.js').read_text(encoding='utf-8')
visual = (p / 'visual.css').read_text(encoding='utf-8')
route_css = (p / 'route.css').read_text(encoding='utf-8')
final = base.replace('</style>', visual + '\n' + route_css + '\n</style>', 1)
final = re.sub(r'<script>.*?</script>', '<script>\n' + runtime + '\n</script>', final, count=1, flags=re.S)
final = replace_placeholder_icons(final)

def inline_css_asset(match: re.Match[str]) -> str:
    rel = match.group(2)
    asset = p / rel
    if not asset.is_file():
        return match.group(0)
    mime = 'image/webp' if asset.suffix.lower() == '.webp' else 'image/png'
    import base64
    encoded = base64.b64encode(asset.read_bytes()).decode('ascii')
    return f'url("data:{mime};base64,{encoded}")'

final = re.sub(r'url\((["\']?)(assets/[^)"\']+)\1\)', inline_css_asset, final)

def inline_html_asset(match: re.Match[str]) -> str:
    rel = match.group(1)
    asset = p / rel
    if not asset.is_file():
        return match.group(0)
    suffix = asset.suffix.lower()
    mime = {'.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png'}.get(suffix, 'application/octet-stream')
    import base64
    encoded = base64.b64encode(asset.read_bytes()).decode('ascii')
    return f'src="data:{mime};base64,{encoded}"'

final = re.sub(r'src="(assets/[^"]+)"', inline_html_asset, final)
(p / '联盟总动员-UI交互稿.html').write_text(final, encoding='utf-8')
print('Source and self-contained deliverable generated')
