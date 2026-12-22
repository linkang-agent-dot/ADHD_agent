"""Two narrow edits of known-good source layouts; no broad restyling."""
from pathlib import Path
import datetime,json,secrets
ROOT=Path(__file__).resolve().parent
SKILL=Path(r'C:\Users\linkang\.agents\skills\x3-media')
jobs=[
('02_下滑_保留三处切档',ROOT/'candidates/02_双倍礼包专区_下滑/02_双倍礼包专区_下滑.png',
 ROOT/'candidates/01_双倍礼包专区_首屏_原生收敛/01_双倍礼包专区_首屏_原生收敛_1.png',
 '''Image 1 is the correct FOUR-card scrolled page. Keep EVERYTHING in image 1: all four cards, icons, numbers, prices and exact button count. Image 2 is the SAME page's first viewport, only for the simpler native panel/font style. Make image 1 match image 2's flat cream-gold/brown panel style and flat outlined heading font, with white outlined dollar prices on the existing gold purchase buttons. Do NOT copy image 2's six-card layout. CRITICAL: 船只养成礼包 has ONLY ONE purchase button and NO 切换档位 button. There must be EXACTLY THREE 切换档位 buttons total: 海妖驯养, 异国美酒, 地牢药水. Never add a fourth. Keep the existing four prices $19.99 / $4.99 / $19.99 / $0.99. Preserve every original→double quantity and non-doubled diamond/VIP count. Do not move panels or change background, do not add or remove text. One full portrait screen, no collage.'''),
('03_引导弹窗_仅原生关闭键',ROOT/'candidates/03_原礼包购买引导_有可用券/03_原礼包购买引导_有可用券_1.png',ROOT/'refs/native_gift.webp',
 '''Make ONE TINY edit to image 1 and keep the ENTIRE rest of that screenshot exactly as is. At the UPPER RIGHT CORNER OF THE NEW FOREGROUND CREAM MODAL, replace its small plain brown X with the existing native ROUND BROWN/GOLD CLOSE BUTTON with cream X shown in image 2. This new modal close must be clearly visible. Do not confuse it with the original gift's underlying close near the screen top-right, which stays dimmed as background. Keep the dark translucent modal MASK exactly as it is in image 1. KEEP all original text, all art, every panel and button position, all colors, $19.99, 10→20, 双倍购买, 原价购买, and 跳转不扣费，购买成功后扣券 exactly unchanged. Do not remove the foreground close. Do not brighten the background. Do not restyle anything else. Output one full portrait screenshot.''')]
out=[]
for title,source,style,prompt in jobs:
    assert source.is_file() and style.is_file()
    tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
    task=dict(schema_version=1,task_id=tid,status='pending',type='general',user_prompt=title,
       goal='保留已核对正确的内容与按钮数量，仅修正指定原生样式差异，供用户评审新增两界面。',
       params=dict(model='gpt',aspect_ratio='9:16',reference_images=[str(source),str(style)],prompt=prompt,
                   output_dir=str(ROOT/'candidates'/title),output_filename=title+'.png',postprocess='none'),
       started_at=None,finished_at=None,result=dict(saved_to=[],candidates=[],history_lines_appended=0,backend=None),error=None,retry_count=0,created_by='main-agent')
    (SKILL/'state/tasks'/f'{tid}.json').write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8');out.append(dict(task_id=tid,title=title))
(ROOT/'final_touch_tasks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
