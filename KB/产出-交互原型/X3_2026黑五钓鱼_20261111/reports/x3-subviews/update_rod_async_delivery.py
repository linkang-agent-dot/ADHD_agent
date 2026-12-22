from pathlib import Path
import json,hashlib
R=Path(__file__).parent;P=R.parents[1];E=R/'performance-recheck';sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest();v=json.loads((R/'video-review-data.json').read_text(encoding='utf-8'));res=json.loads((R/'results.json').read_text(encoding='utf-8'));assert res['html_sha256']==sha
rows=[]
for n in [1,2]:
 a=json.loads((E/f'async-fix/before/run-{n}.json').read_text(encoding='utf-8'));b=json.loads((E/f'async-fix/after/run-{n}.json').read_text(encoding='utf-8'));rows.append(f"| {n} | {a['summary']['max_longtask_ms']:.0f} → 0 | 1 → 0 | {a['summary']['max_frame_ms']:.1f} → {b['summary']['max_frame_ms']:.1f} | {a['summary']['frame_gaps_gt25ms']} → {b['summary']['frame_gaps_gt25ms']} |")
final=[]
for n in [11,12]:
 d=json.loads((E/f'final-current/after/run-{n}.json').read_text(encoding='utf-8'));assert d['source_sha256']==sha;gap=max(d['frames'],key=lambda x:x['ms']);final.append(f"| {n-10} | {d['summary']['longtasks_gt50ms']} | {d['summary']['max_frame_ms']:.1f}ms | {d['summary']['frame_gaps_gt25ms']} | {gap['phase']}，整竿开始后{(gap['t']-d['startTime'])/1000:.3f}s |")
txt=f'''# 用户鱼竿回退与性能复测收口

最终入口[网页](../../../index.html)，SHA `{sha}`。用户最新截图否定灰色三列鱼竿面板，已只恢复鱼竿原整页美术：上方阿米娜场景，下方蓝紫金权益柱；原native_rod0..3图片继续整张使用。购买数据、顺买、单买确认、全购资格互斥不回滚。单买后原图的全购灰态保留，操作热区移除，不能再全购。其它子界面不扩大回退。

[用户误改截图 vs 恢复后网页](rod-revert-compare.jpg)。未购/中档/已购见rod-restored-tier0..3.png，手机见../mobile-rod.png，4档真实状态检查见rod-restore-checks.json。

## 性能：已定位并移除结算编码长任务，不能宣称全程更流畅

沿用既有Chrome CDP Performance驱动，同一普通鱼、720×1280/DPR1、相同真实收线输入。先前master-only vs X3子页的4次记录在before/after；此后只比较异步编码前后各2轮（async-fix目录），第1轮有连续原始录屏，第2轮无录屏。源SHA、每帧间隔、主线程长任务和视频解码丢帧分开保存，未混称同一指标。

卡点=落篓→结算。只读native-call探针测到目标板toDataURL约12.9ms，奖励图toDataURL约37.5ms，合计约50ms；原trace同窗有50–63ms任务。修改仅将这两次同步PNG编码换成toBlob+FileReader异步PNG，并在目标图编码后复核单调token，结算保留原serial过期保护。没有改变待机/咬钩/收线/出鱼视频，也没有向c6派片。

| 轮 | 观察器最长长任务ms（前→后） | 长任务次数（前→后） | 最长rAF间隔ms（前→后） | >25ms间隔数（前→后） |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

结论仅为“去掉结算同步编码的主线程长任务”。rAF间隔没有稳定改善，不能写成整体无掉帧。基于最终鱼竿回退后的同一HTML再做2次冷浏览器无录屏验证，源码指纹已核：

| 轮 | 长任务次数 | 最长rAF间隔 | >25ms间隔数 | 最长间隔位置 |
|---|---:|---:|---:|---|
{chr(10).join(final)}

仍有收线初显附近约67–100ms间隔峰值，尚未取得明确的单一JS归因，不能冒称已达到竞品60fps。视频原片是24fps，录屏25fps，不用录屏帧率推断UI帧率。首次加载仍有数百ms长任务，和已预加载后的整竿分开统计，未隐去。

编码外观验证：4个固定fixture逐RGBA通道检查，尺寸/alpha完全相同；透明边缘RGB最多1/255舍入差。黑白合成差0，海蓝合成最多1级，均方量极小。原整图/文字/位置没有重绘；不声称原PNG字节或原始RGB绝对零差。20次快速目标刷新最后结果正确，重置取消异步结算不晚弹。

## 新鲜验收与录像

238项原范围检查重新通过，新增4档鱼竿状态及4组固定图像/快速刷新检查。上一级34状态GUI finish通过，本任务11状态finish/complete通过。所有最终运行JSON指纹均为上方SHA。

最终干净连续MP4：`{res['video']}`，{v['duration']:.2f}秒，普通2竿+传奇1竿+全部子页+目标刷新/升级/纪录；全片解码0，无GM/说明/同步点。时间点以../results.json的video_seconds为准。当前录屏鱼竿页已经是恢复的原图，不再用此前灰三列录像证明恢复。

真实Claude专项复审：../../../claude-review/review-rod-async-final.md；会话2ad4c85e-7081-40c1-aaff-e8455826933b，未发现P0/P1。它只看源码、截图、JSON和抽帧图，没有播放MP4，不把它写成完整视频人工验收。

## 当前剩余口径

- 抛竿及待机→咬钩连续演出：用户明确不做，保持现状，不找c6。
- 鱼竿恢复、异步编码和性能复测：本轮已交付；没有把收线初显峰值说成已消除。
- 规则45002文案过时：仍是上游文案待办；本轮不改配置/Unity。
- 当前网页/录像供后续Unity复刻，不声明Unity像素/接服/真付款已经验证。
'''
(E/'收口报告.md').write_text(txt,encoding='utf-8')
for f in [P/'README.md',P/'交接_01a1ca97_20261112.md',R/'交付与剩余清单.md']:
 s=f.read_text(encoding='utf-8');s='> 最新用户修正：鱼竿已恢复原整页美术，性能只修两处同步PNG编码。当前SHA `'+sha+'`，新干净片'+f'{v["duration"]:.2f}'+'秒。以[性能与鱼竿收口](performance-recheck/收口报告.md)为准（根目录文件请按reports/x3-subviews/performance-recheck/收口报告.md定位）；下文旧SHA/时长仅历史。\n\n'+s;f.write_text(s,encoding='utf-8')
f=R/'子界面对齐总表.md';s=f.read_text(encoding='utf-8');lines=s.splitlines();lines=[('| 鱼竿礼包 | 用户否定灰色通用三列 | 用户要求恢复原native_rod0..3整页美术 | 已恢复阿米娜+蓝紫金权益柱；真实配置/顺买/确认/全购互斥保留 | 已复验；[恢复前后](performance-recheck/rod-revert-compare.jpg) |'if line.startswith('| 鱼竿礼包 |')else line)for line in lines];f.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Delivery updated for latest user instruction and final performance limitations')
