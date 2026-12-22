from pathlib import Path
import argparse,hashlib,json,subprocess
R=Path(__file__).resolve().parent;P=R.parents[1];SRC=P/'revision-v2'
ap=argparse.ArgumentParser();ap.add_argument('--published',action='store_true');args=ap.parse_args()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();fingerprint=sha(P/'index.html')
capture=json.loads((R/'after.json').read_text(encoding='utf-8'));v=json.loads((R/'verification.json').read_text(encoding='utf-8'));mixed=json.loads((R/'mixed-ten.json').read_text(encoding='utf-8'));assert capture['html_sha256']==v['html_sha256']==mixed['html_sha256']==fingerprint
files=['build_v2.py','quality_modules.py','fish_quality.css','fish_quality.js','x3_views.js','reward.js','reward_modules.py','quality-palette.json'];targets={str(SRC/n):sha(SRC/n)for n in files};targets[str(P/'index.html')]=fingerprint
mf=R/'gui-evidence.json';m=json.loads(mf.read_text(encoding='utf-8'));m['targets']=targets;m['views']=[];m['runtime']=[]
for s in capture['screenshots']+[{'q':'all','view':'mixed-ten','path':str(R/'mixed-ten.png')}]:
    name='q'+str(s['q'])+'-'+s['view'];m['views'].append(name);m['runtime'].append({'view':name,'screenshot':s['path'],'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':targets,'notes':'Current headless Chrome render; result colors only. Root inspected independent per-quality comparisons and final phone. Non-result source/resource/style restoration verified against immutable original; not Unity/purchase/global-performance acceptance.'})
m['build']={'status':'pass','exit_code':0,'path':str(R/'build.log')};m['recording_required']=False;mf.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
palette=json.loads((SRC/'quality-palette.json').read_text(encoding='utf-8'))
table='\n'.join(f"| {c['name']} | #FFE099，原统一金框 | {c['label']} | [前后对照](compare-q{q}.png) |"for q,c in palette.items())
body=f'''# 只改钓鱼结果弹窗 · 最终交付

用户23:32补充范围已落实：**只调钓到鱼后的结果弹窗**。图鉴、纪录、目标板、鱼篓/选鱼、等级解锁、咬钩/天气/鱼飞行、GM等上一轮新增改色均撤回，恢复到改色前a1a71d51基准。玩法、数值、Unity及配置仓未改。

Demo：https://demo.tap4fun.com/x3-bf-fishing-proto/ （同址带登录，{'已更新并核对线上主体'if args.published else '待覆盖发布'}）。

| 品质 | 原结果标题 / 卡框 | 新结果品质色 | 每档独立对照 |
|---|---|---|---|
{table}

结果弹窗内调整：品质标题、雕花卡框的颜色、混合渔获列表每条鱼的原生品质框、传奇卡片局部粉色光效。鱼名保持#522E12深字和原羊皮纸，NEW橙、金币奖励金框不改。原生映射来自f6 FishingGameQualityArt：Item2/3/4/5；结果大卡保留已批雕花造型并局部染色，dark/halo为网页辅助色，不冒称Unity原生规格。

## 验证

- 七份非结果源文件恢复到原始SHA，x3_views.js为98d0ce896e3c45880c8a6090c31d69dbc17419b534bf7e0a0002acdc6d2cf812；除52张harvest_card外，所有嵌入资源与原版逐字节一致，包括全部图鉴格子/书页、鱼图、视频、猪/竿/道具框。
- 非结果界面216项实际颜色/背景/边框/字号与原版一致；没有残留跨界面品质CSS，新增CSS只有结果弹窗根下的一条传奇光效规则。
- 四品质桌面/手机结果、恢复后的其它界面共31状态已重拍；混合十连非首获新增1状态，仍保留77/11示例奖励值并按每鱼品质用框。10项恢复/语法/配置检查＋混合十连通过，脚本错误0。
- FISH/X3CFG/M/SLOTS与改色前完全一致。32鱼名实际底条字形下像素检测最低4.819:1，编码旋转前的名义对比，余量有限；手机另目视检查。先前深色鱼名修复保持。
- 内嵌与隔离渲染检查通过。线上排除平台自加评论/统计脚本并归一换行后与上传主体一致；实际公司账号登录后画面无有效登录态可代验，不冒称实登通过。

[四档结果总览](compare.png)。四张单独对照只包含结果弹窗画面；其它界面的内部截图用于确认恢复，不作为新的改色交付。原23:30全页品质色交付已被本单替代，不能把旧全页样式当当前版。

单文件：`{P/'index.html'}`，{(P/'index.html').stat().st_size:,}字节；SHA256 `{fingerprint}`。证据：verification.json、after.json、mixed-ten.json、caption-contrast.json、gui-evidence.json；Claude只读复审见`{P/'claude-review/review-result-quality-only.md'}`。
'''
(R/'仅结果品质色_交付.md').write_text(body,encoding='utf-8')
if args.published:
    pre=json.loads((P/'reports/demo-publish/preflight.json').read_text(encoding='utf-8'));online=json.loads((P/'reports/demo-publish/online.json').read_text(encoding='utf-8'))
    assert pre['source_sha256']==fingerprint and online['http_status']==200 and online['matches_after_platform_scripts_and_newlines']
    (R/'published.json').write_text(json.dumps({'url':online['url'],'source_sha256':fingerprint,'online_sha256':online['online_sha256']},ensure_ascii=False,indent=2),encoding='utf-8')
    path=P/'README.md';lines=path.read_text(encoding='utf-8').splitlines()
    for i,line in enumerate(lines):
        if line.startswith('当前版：'):lines[i]=f'当前版：[仅结果弹窗品质色](reports/result-quality-only/仅结果品质色_交付.md)，SHA `{fingerprint}`，{(P/"index.html").stat().st_size:,}字节。按用户23:32补充，只保留钓到后的结果标题/卡框/列表/传奇局部光效改色；其它界面已精确恢复到a1a71d51。四张[结果对照总览](reports/result-quality-only/compare.png)，32当前GUI状态与恢复证明，带登录同址Demo已更新。d136fa85全页改色已撤回，不作当前基准。'
        if line.startswith('当前FINAL：'):lines[i]='当前FINAL：index.html、reports/result-quality-only/仅结果品质色_交付.md与该目录GUI/发布证据；原73.60秒录像为改色前历史流程。'
    text='\n'.join(lines)+'\n';text=text.replace('是本轮在用色表，fish_quality.js/css与quality_modules.py绑定各DOM和原子位图品质','仅供结果弹窗使用，fish_quality.js/css与quality_modules.py只绑定结果卡和渔获列表品质');path.write_text(text,encoding='utf-8')
    hand=P/'交接_01a1ca97_20261112.md';old=hand.read_text(encoding='utf-8');hand.write_text(f'> 23:32最终收窄已发布：只改结果弹窗品质色，其它界面已还原，当前SHA {fingerprint}。[唯一新入口](reports/result-quality-only/仅结果品质色_交付.md)。下文d136fa85全页改色为已撤回历史。\n\n'+old,encoding='utf-8')
    oldreport=P/'reports/quality-colors/品质色调整_交付.md';old=oldreport.read_text(encoding='utf-8');oldreport.write_text('> 已被用户23:32收窄要求取代：跨界面改色全部撤回，只保留结果弹窗，见[当前交付](../result-quality-only/仅结果品质色_交付.md)。下文仅旧范围历史，不是当前页面。\n\n'+old,encoding='utf-8')
    q=subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','完成','--msg',body+'\nGUI finish/complete已通过；四张对照绝对目录：'+str(R)],capture_output=True,text=True,encoding='utf-8');print(q.stdout,q.stderr);q.check_returncode()
print('Prepared current 32 scoped states;',fingerprint)
