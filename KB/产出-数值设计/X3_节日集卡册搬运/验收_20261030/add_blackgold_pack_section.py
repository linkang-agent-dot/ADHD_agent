# 在 1904 版分享 HTML 的 08 节前插入「黑金皮肤礼包 UI 验收（10-31）」，图片内嵌；不重跑数值生成器、不改原文件。
import base64, hashlib, json, os, sys, io
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, '分享版', '节日集卡册_验收_20261030_1904版.html')
DST = os.path.join(D, '分享版', '节日集卡册_验收_20261031_黑金礼包版.html')
K = os.path.join(os.path.dirname(os.path.dirname(D)), '..', '产出-本地化与美术', 'X3', '节日黑金皮肤礼包_20261031')
K = os.path.normpath(K)
V = os.path.join(K, 'Claude_UI包装_20261031', '第7版', '录屏')
MP4 = os.path.join(V, '黑金礼包_UI第7版_验收录屏_FINAL.mp4')
shots = [('弹窗版 · 中文', 'popup_cn.jpg'), ('弹窗版 · 德语', 'popup_de.jpg'), ('弹窗版 · 俄语', 'popup_ru.jpg'),
         ('活动页签 · 中文', 'tab_cn.jpg'), ('活动页签 · 德语', 'tab_de.jpg'), ('活动页签 · 俄语', 'tab_ru.jpg')]
def uri(p): return 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
figs = ''.join(f'<figure><img class="evidence-image" loading="lazy" src="{uri(os.path.join(V, f))}" alt="{t}"><figcaption><b>{t}</b><span class="small">11-01 10:5x 本地服实机（Editor），UI 第7版，取自连续录屏同一轮</span></figcaption></figure>' for t, f in shots)
rows = [
 ('页签与弹窗布局', '通过', '两处同一套排布（视频＋头像＋三格加赠＋购买）。弹窗是居中卡片；活动页签铺满顶栏与页签栏之间的内容区（用户 10-31「活动内应填充满」），不缩小。'),
 ('UI 包装', '通过（待用户复看）', '弹窗加集卡册黑金九宫格外框（四角金饰），金线压在底板边上贴住（用户 10-31「边框没有UI」、11-01「框体没贴住」）；底板＝黑金大厅（裁切铺满不拉伸）；视频垫卷草金框；加赠区金框长条；皇冠横幅标题。'),
 ('染色标签', '通过（待用户复看）', '改为英雄卡片页的黑金皮肤标签（img_heros_card_skin_title7），香槟金字。'),
 ('预览入口 / 鉴赏证', '通过', '圆形皮肤头像放在加赠金框内，点开现役皮肤预览（用户 11-01：去掉「皮肤预览」文字，避免超框）；鉴赏证为金色品质底，与另两格同一套。'),
 ('多语言', '通过', '中/德/俄六态由录屏脚本断言：标题、染色、额外加赠均单行且不超框；俄语染色已收进标签内口。'),
 ('预览 / 播放', '通过（录屏）', '105.3 秒连续录屏：换装视频播完停末帧；弹窗与页签各一次真实射线首命中头像 → 皮肤预览 → 返回。'),
 ('购买 / 发奖', '沿用第4轮证据', '本轮不购买；第4轮连续录屏＋服务端日志已验：调试购买发奖、永久解锁、售罄移除、重登保留、已持证重计21天。'),
 ('皮肤本体', '通过', 'MR !4797：103603 属性同原皮、5303603 永久；三件套尺寸与原皮一致、无绿边；实机换装页正确。'),
 ('尚未完成', '待办', '改动未提交（礼包 MR !4801 仍 WIP）；正式赠品数量为 ×1 占位；生产活动 ID、累充白名单、GSheet 同步、真实支付、DLC 未做；'),
]
tbl = '<div class="scroll"><table><thead><tr><th>验收项</th><th>结论</th><th>依据</th></tr></thead><tbody>' + ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows) + '</tbody></table></div>'
sec = ('<section>\n<h2 class="serif">07b / 黑金皮肤礼包：界面验收（10-31）</h2>\n<div id="blackgold-pack" class="anchor"></div>'
       '<p class="warning"><b>这一节是 10-31 新增，只覆盖黑金皮肤礼包的界面。</b><br>上面 01~07 的数值、录屏与集卡册截图保持 19:04 版原样，没有重新生成。</p>'
       + '<div class="video-shell"><video controls preload="metadata" src="data:video/mp4;base64,' + base64.b64encode(open(MP4, 'rb').read()).decode() + '"></video><p>黑金礼包 UI 第7版连续实机录屏（105.3 秒，左游戏、右步骤说明；不是截图拼接）。本地 3080 服，只验界面与预览，不购买。</p></div>'
       + tbl + '<div class="figuregrid">' + figs + '</div></section>\n')
s = io.open(SRC, encoding='utf-8').read()
anchor = '<section>\n<h2 class="serif">08 / '
assert s.count(anchor) == 1, 'anchor not unique'
s = s.replace(anchor, sec + anchor, 1)
navold = '<a href="#evidence">'
assert s.count(navold) == 1
s = s.replace(navold, '<a href="#blackgold-pack">黑金礼包</a>' + navold, 1)
io.open(DST, 'w', encoding='utf-8').write(s)
out = {'source': SRC, 'source_sha256': hashlib.sha256(open(SRC, 'rb').read()).hexdigest(), 'output': DST,
       'output_sha256': hashlib.sha256(open(DST, 'rb').read()).hexdigest(), 'bytes': os.path.getsize(DST),
       'inserted_images': [f for _, f in shots], 'inserted_video': MP4, 'video_sha256': hashlib.sha256(open(MP4, 'rb').read()).hexdigest(), 'note': '只插入 07b 一节与目录链接；其余字节与 1904 版一致'}
json.dump(out, open(os.path.join(D, '黑金礼包版_生成记录.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
