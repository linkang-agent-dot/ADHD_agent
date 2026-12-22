"""Read-only source audit; does not change the delivered HTML or evidence."""
import hashlib
import importlib.util
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

r = Path(__file__).resolve().parent
p = r.parents[1]
sid = '01a1ca97-f558-7391-a3b5-ec94c04db9cf'
sha = 'f6c7136e730eebc837eb6152f41d4e798a064cd2'
audit = r / 'book-icon-audit'
audit.mkdir(exist_ok=True)
for leaf in ['UIActivityFishGame.cs','UIActivityFishGame.ActivityLayout.cs']:
    path = 'client/Assets/Scripts/UI/Actv/FishingGame/' + leaf
    data = subprocess.check_output(['git','-C','C:/x3-project','show',sha+':'+path])
    (audit / (leaf+'.txt')).write_bytes(data)
proof = json.loads((r/'book-entry-proof.json').read_text(encoding='utf-8'))
nodes = {n['path'].split('/')[-1]:n for n in proof['nodes']}
html_sha = hashlib.sha256((p/'index.html').read_bytes()).hexdigest()
record = json.loads((r/'results.json').read_text(encoding='utf-8'))
assert html_sha == record['html_sha256']
times = {v['view']:v['video_seconds'] for v in record['subviews']}
body = f'''# 图鉴入口：f6真源核对与尚未对齐项

本轮只读定位，没有改网页，也没有将“查到资源”冒充“位置/红点已对齐”。当前HTML SHA256 `{html_sha}`。

## 真源

冻结提交 `{sha}`；`client/Assets/Res/UI/Prefab/FishingGame/UIActivityFishGame.prefab`。完整节点/资源证据见 `../book-entry-proof.json`。

| 项 | f6序列化真源 | 网页当前 | 结论 |
|---|---|---|---|
| 主图 | prefab Icon组件6718行，Sprite GUID `3ea63485cd9134b4f90d56dd640a689a`，`FishingFeedback20261019Round27/atlas-icon.png`；72×72 | x3_view_modules.py合成模块使用同一路径；data URI内嵌，未生图 | 资源已换 |
| 底框 | DeckBacking组件18245行，GUID `b8be898a334814a4cba4513b3a05795b`，`Common/Shared/img_cm_bg_icon_touxiangkuang1.png`；120×130 | 同图、同相对比例 | 已有 |
| 文字 | Text节点11169行，矩形136×72，居中x0/y−38；ActivityLayout.cs:25/33–77设置实际本地化、24号字、136宽 | 模块已有“图鉴”，P2Burbank24号字，整体等比缩放 | 中文标签已有；不能称运行时文字逐像素一致 |
| 根尺寸/锚点 | BtnBook节点16494行，150×200；anchor(1,1)，pivot(.5,.5)，anchoredPosition(−216,−292) | 720×1280画布，100×133.333，同缩放；left500/top700 | 尺寸已对齐，绝对位置未照搬 |
| 静态全画布坐标 | 忽略安全区运行时变化时，1080×1920下左上(789,192)，换网页坐标(526,128) | (500,700)是V7构图位，不是实机位置 | 明确未对齐；实际安全区位置实机未核 |
| 图鉴页签/入口可见性 | 原始UIActivityFishGame.cs:345–357：有关联图鉴页签10072120时隐藏BtnBook，否则保留；38行绑定UiFishingAtlas | 按用户“只留钓鱼大师”保留主界面图鉴入口，可点击打开 | 两种布局分支不能混为一谈 |
| 红点 | Tip节点8815行默认inactive；子BG9791行使用RedDot.png；主代码357行按Atlas红点刷新 | 当前合成入口未接Atlas动态Tip | 尚未接，不得报完全一致 |

位置不能单凭Prefab静态绝对坐标冒充实机：`UIActivityFishGame.ActivityLayout.cs:142–168` 的 FitActivityContent 会依活动中心顶部/底部改SafeArea；又有入场动画和有无页签分支。静态坐标(526,128)直接移到当前V7版，会接近现有顶部排名/右侧等级板；本轮没有擅自整体移动已批布局。

**回报leader的待裁定点**：网页只保留钓鱼大师、图鉴仍从主界面进的前提下，是继续已批V7入口位置，还是按无图鉴页签的f6回退布局连同相邻控件一起对齐？请提供该分支实机画面或明确采用回退布局；未收到前不宣称绝对位置和红点完整通过。建议保留V7场景构图，只对齐入口组件及按实际奖励状态补红点；严格跟随实机位置则需整组布局一起核对，不能只搬一个图标。

## 现有视觉与交互证据

- 改前/改后同位置主界面对比：`{r/'compare-before-after-main.jpg'}`；旧入口为蓝色书整图，改后为上述atlas-icon＋DeckBacking＋图鉴字样。当前主界面截图：`{r/'after-main.png'}`。
- 图鉴子界面对比：`{r/'compare-native-book.jpg'}`（X3组件参考，不是Unity运行截图）；网页保留原子书页，翻页/已发现/未发现/首获/里程碑/同源纪录等已有状态与交互验收。
- 现有干净连续录屏 `{record['video']}`：图鉴打开{times['book']:.3f}s、纪录{times['record']:.3f}s；三竿和所有子页已包含。由于本轮未改源码，不重复录制或把旧视频称为新修改验收。

本单状态：切图/底框/中文标签/入口点击与子页已实现；实机绝对位置未核、Atlas红点未接。此前“网页开发剩余0小时”只指已批V7交付范围，不能覆盖本单要求的严格位置/红点核对。
'''
out = audit/'图鉴入口_核对与差异.md'
out.write_text(body,encoding='utf-8')
msg = '17:55图鉴ICON核对回报（已定位；严格位置/红点尚未完成）：\n'+body
q = subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report',
    '--session',sid,'--status','已改未验','--msg',msg],capture_output=True,text=True,encoding='utf-8')
print(q.stdout,q.stderr)
q.check_returncode()
spec=importlib.util.spec_from_file_location('book_audit_gui_sop',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py')
sop=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sop)
manifest=r/'performance-recheck/gui-evidence.json'
assert not sop.check(manifest)
pointer=sop.session_path(sid)
state=sop.load_state(pointer)
if not state.get('manifest'):
    before=dict(state)
    state.update(manifest=str(manifest.resolve()),active=True,paused=False)
    sop.write(pointer,state)
    sop.write(audit/'existing-ledger-relink.json',{'before':before,'after':state,
        'at':datetime.now(timezone.utc).isoformat(),'reason':'Read-only audit, unchanged source and valid existing GUI evidence; no claim for unimplemented position/redpoint.'})
subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\gui_sop.py','complete','--session-id',sid],check=True)
print('REPORT',out)
