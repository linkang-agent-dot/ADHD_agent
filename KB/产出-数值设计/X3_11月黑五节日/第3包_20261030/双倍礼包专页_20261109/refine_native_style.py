"""Atomic native-style corrections after visually reviewing all first-pass candidates."""
from pathlib import Path
import datetime
import json
import secrets

ROOT=Path(__file__).resolve().parent
SKILL=Path(r'C:\Users\linkang\.agents\skills\x3-media')
jobs=[
('01_双倍礼包专区_首屏_原生收敛',ROOT/'candidates/01_双倍礼包专区_首屏/01_双倍礼包专区_首屏_2.png'),
('02_双倍礼包专区_下滑_原生收敛',ROOT/'candidates/02_双倍礼包专区_下滑/02_双倍礼包专区_下滑.png'),
('03_原入口购买引导_原生收敛',ROOT/'candidates/03_原礼包购买引导_有可用券/03_原礼包购买引导_有可用券_1.png'),
]
prompt='''Edit IMAGE 1, a draft screenshot. KEEP THE ENTIRE layout and content EXACTLY: same card count and positions, all true item identities/icons, all titles, every price, every original→double quantity, and every 切换档位 button. Make a NARROW native-UI correction using IMAGE 2, the REAL existing X3 gift UI. The user explicitly requires reusing the live game's fonts, purchase button and close button, not inventing new style. Replace the heavy metallic embossed/chiseled/3D gold title lettering with the exact conventional flat 2D creamy game font + restrained dark outline visible in IMAGE 2's 异国美酒 title. Remove excess bevels, sparkles, raised facets and exaggerated shiny border thickness from the draft panels, returning to the simpler native cream/brown/gold surfaces from IMAGE 2. Keep backgrounds and all icons in their existing position. All gold purchase buttons MUST copy IMAGE 2's existing native gold rectangular purchase button: same border treatment and cream-white price lettering with dark outline, not black lettering on an invented bevel button. Text and label meanings stay EXACTLY. The 切换档位 secondary controls can reuse the same native secondary/cream treatment; don't add controls. Close control should copy IMAGE 2's actual circular brown/gold close with cream X (for the modal, replace only the new modal's plain brown X with that native close; the underlying original gift close stays dimmed, as it is background content). Do not move, add or delete a single card, item, price tier or text sentence. Do not add R-level numbers, SKU IDs, new currency, VIP or diamonds. Do not change any 10→20/120→240 values or purchase prices. Chinese text required. ONE SINGLE full portrait screenshot, no collage, no annotations, no phone frame. This is a restrained practical native game interface, not ornate luxury fantasy concept art.'''
manifest=[]
for title,source in jobs:
    assert source.is_file()
    tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
    task=dict(schema_version=1,task_id=tid,status='pending',type='general',user_prompt='仅收敛字体、按钮、关闭键至真实X3原生样式，布局与内容不改。',
        goal='修正首轮金框浮雕/按钮字色/关闭键偏离原生的问题，保留全部已确认数量和交互内容供用户评审。',
        params=dict(model='gpt',aspect_ratio='9:16',reference_images=[str(source),str(ROOT/'refs/native_gift.webp')],prompt=prompt,
                    output_dir=str(ROOT/'candidates'/title),output_filename=title+'.png',postprocess='none'),
        started_at=None,finished_at=None,result=dict(saved_to=[],candidates=[],history_lines_appended=0,backend=None),error=None,retry_count=0,created_by='main-agent')
    (SKILL/'state/tasks'/f'{tid}.json').write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8')
    manifest.append(dict(task_id=tid,title=title))
(ROOT/'native_refine_tasks.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False))
