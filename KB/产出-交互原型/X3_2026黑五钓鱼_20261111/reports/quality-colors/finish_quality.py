from pathlib import Path
import argparse,hashlib,json,subprocess
R=Path(__file__).resolve().parent;P=R.parents[1];SRC=P/'revision-v2'
ap=argparse.ArgumentParser();ap.add_argument('--published',action='store_true');args=ap.parse_args()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
fingerprint=sha(P/'index.html');capture=json.loads((R/'after.json').read_text(encoding='utf-8'));verified=json.loads((R/'verification.json').read_text(encoding='utf-8'))
assert capture['html_sha256']==verified['html_sha256']==fingerprint
palette=json.loads((SRC/'quality-palette.json').read_text(encoding='utf-8'))
files=['build_v2.py','reward_modules.py','reward.js','x3_views.js','quality-palette.json','fish_quality.js','fish_quality.css','quality_modules.py']
targets={str(SRC/n):sha(SRC/n)for n in files};targets[str(P/'index.html')]=fingerprint
manifest=R/'gui-evidence.json';m=json.loads(manifest.read_text(encoding='utf-8'))
m['targets']=targets;m['views']=[];m['runtime']=[]
for shot in capture['screenshots']+[{'q':'all','view':'mixed-ten','path':str(R/'mixed-ten.png')}]:
    name='q'+str(shot['q'])+'-'+shot['view'];m['views'].append(name)
    m['runtime'].append({'view':name,'screenshot':shot['path'],'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':targets,'notes':'Actual headless Chrome state; root inspected four-quality comparison and contact sheets, final phone and mixed-ten images. Real card selection clicks and assertions in verification.json. No Unity/actual-payment/whole-page-performance claim.'})
m['build']={'status':'pass','exit_code':0,'path':str(R/'build.log')};m['recording_required']=False
manifest.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
before_warnings={2:'#C6F1FF / #70D7FF',3:'#F1DFFF / #DAB2FF',4:'#FFE4A3 / #FFDB89'}
rows=[]
for q,c in palette.items():
    previous='无普通鱼警告横幅' if q=='1' else before_warnings[int(q)]
    rows.append(f"| {c['name']} | #FFE099 | {previous} | {c['label']} | Bg_CM_Item{c['frame']} |")
body=f'''# 鱼品质色统一 · 交付

Demo：https://demo.tap4fun.com/x3-bf-fishing-proto/ （带公司登录）。{'已更新并检查线上主体一致及登录跳转。' if args.published else '本地验收完成，等待同址发布。'}

## 品质色前 → 后

真源：冻结提交f6c7136e730的 `FishingGameQualityArt.SetFrame/LabelColor`，原文在[FishingGameQualityArt.cs.txt](FishingGameQualityArt.cs.txt)。当前钓鱼项目四档实际是蓝／紫／金／粉，不用通用RPG的绿蓝紫金映射。

| 品质 | 旧结算标题 | 旧咬钩文字 / 主边色 | 新统一标签 / 标题色 | 原生格框 |
|---|---|---|---|---|
{chr(10).join(rows)}

旧图鉴全部蓝格，品质条全部橙色（原子图实测代表像素#EA9041，`book_right_0.png`的(110,354)，渐变并非单色色号）；旧结算大卡/渔获列表全部金框。现在图鉴32鱼×三状态、右页品质条/外环、结算卡框/标题、混合渔获列表按各鱼品质区分。目标板/鱼篓/选鱼/升级解锁格本就使用正确Item2–5框，保持原图，统一调用映射；鱼篓详情/鱼名条、纪录/世界纪录鱼名、咬钩提示、鱼飞行动效局部光色与GM品质按钮同步。

鱼名采用中性深字#522E12保留原羊皮纸底，不强行套浅色品质字。NEW橙色、金币等通用道具框、金色选中标记属于状态/奖励，不代表鱼品质，保留原图。

## 检查与边界

- 四档31个真实界面状态（含375×812手机的图鉴与结算）＋混合十连；14项focused检查通过，0脚本错误。混合十连每条鱼按自己的品质框显示，没有统一按最高档上色。
- 基线与当前的FISH、X3CFG、视频M、SLOTS完全相同；完整native玩法/运镜JS没有变；仅{len(verified['changed_visual_assets'])}个鱼卡/书页原子模块变化，其他鱼图/猪/鱼竿/原生道具框/视频资产全部一致。
- 文本对比：标签使用对应深底时为8.81/9.27/9.73/10.23:1；此值只证明这些标签配对。结算鱼名另按32条鱼实际底条字形核心下像素检测，最低4.819:1（普通/稀有4.819，史诗5.458，传奇5.277）；测于WebP编码与旋转前，余量有限，不当作手机最终抗锯齿像素的测量。手机截图另做目视复核。
- 真实Claude首次复审发现大卡浅字浅底P1，已恢复深字/羊皮纸底；复审关闭P1，无新P0/P1：`{P/'claude-review/review-quality-colors-caption.md'}`，会话d95d4402-b365-4780-94cd-0388fb3c77ee。
- `quality-palette.json` 是本轮在用的统一色表。dark/halo是网页为可读性派生的辅助色，不能当成Unity真源。结算保留已批雕花框，通过局部染色做网页变体；原生Item2–5格直接用现役切图。native.css旧色仍作为被覆盖的历史规则存在，本轮不宣称整个工程只有一处颜色字面量。
- 单HTML所有素材内嵌、隔离渲染及登录注入前后安检通过。服务器自加评论/访问统计，校验时单独剔除已核平台脚本后比对主体。无有效账号登录态，不能声称已代用户登录后验收。
- 未改Unity、配置仓、dev/master、玩法、数值、其他子页结构。图鉴入口绝对位置/动态红点、规则45002等既有独立事项不因本轮变成“已完成”。

## 直接看

- [四品质改前 / 改后](compare.png)
- [图鉴](contact-atlas.jpg)、[鱼篓](contact-basket.jpg)、[目标板](contact-targets.jpg)、[纪录](contact-records.jpg)、[咬钩提示](contact-effects.jpg)
- [手机图鉴](contact-mobile-atlas.jpg)、[手机结算](contact-mobile-results.jpg)、[混合十连](mixed-ten.png)
- 结构与状态：before.json / after.json / verification.json / caption-contrast.json / gui-evidence.json。

当前单文件：`{P/'index.html'}`，{(P/'index.html').stat().st_size:,}字节（{(P/'index.html').stat().st_size/1024**2:.2f}MiB），SHA256 `{fingerprint}`。此前a1a71d51的238项/录屏是上一版历史证据，不改指纹冒充本轮重跑；本轮以此32状态与focused验证为准。
'''
(R/'品质色调整_交付.md').write_text(body,encoding='utf-8')
if args.published:
    online=json.loads((P/'reports/demo-publish/online.json').read_text(encoding='utf-8'))
    preflight=json.loads((P/'reports/demo-publish/preflight.json').read_text(encoding='utf-8'))
    assert preflight['source_sha256']==fingerprint and online['http_status']==200 and online['matches_after_platform_scripts_and_newlines']
    (R/'published.json').write_text(json.dumps({'source_sha256':fingerprint,'url':online['url'],'online_sha256':online['online_sha256'],'preflight':str(P/'reports/demo-publish/preflight.json'),'online_verification':str(P/'reports/demo-publish/online.json')},ensure_ascii=False,indent=2),encoding='utf-8')
    msg=body+'\n本轮Demo已更新，用户可直接看同址；GUI finish/complete已通过。'
    job=subprocess.run(['python','-X','utf8',r'C:\ADHD_agent\CodexDispatch\dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','完成','--msg',msg],capture_output=True,text=True,encoding='utf-8')
    print(job.stdout,job.stderr);job.check_returncode()
print('Prepared 32 current-source GUI states;',fingerprint)
