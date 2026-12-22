"""Reuse the existing coupon item candidate; generate only the missing on-pack mark."""
from pathlib import Path
import datetime,json,secrets,shutil
ROOT=Path(__file__).resolve().parent
SKILL=Path(r'C:\Users\linkang\.agents\skills\x3-media')
OLD=ROOT.parent.parent/'多倍券效果图_20261106'
icon=OLD/'candidates/05B_券图标/05B_礼包双倍券_图标候选.png'
base=OLD/'refs/pack_11600_原生实机.webp'
assert icon.is_file() and base.is_file()
refs=ROOT/'refs';refs.mkdir(exist_ok=True)
shutil.copy2(icon,refs/'双倍券道具_蓝金x2_v1.png')
shutil.copy2(base,refs/'原礼包_异国美酒_原生.webp')
tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
prompt='''Edit ONLY IMAGE 1, the REAL existing X3 异国美酒 gift screenshot. Keep the ENTIRE screenshot exactly as it is: same gift artwork, native title/font, countdown, original circular close, gold $19.99 price button, 200 purchase points, red 300% badge, wine quantity x10, lower reward x1 and existing GM marker. ONLY ADD ONE SMALL ELIGIBILITY MARK near the existing purchase button: a miniature of the SAME BLUE-AND-GOLD x2 COUPON in IMAGE 2 plus the short native brown text 可用双倍券. Put this compact cue directly above the existing price button in the gift footer without covering price, reward, timer or other text. The icon is an eligibility cue, NOT a new button. Reuse the existing screenshot typography and cream/brown/gold native treatment; the blue ticket is the ONLY blue accent. The x2 denotes the coupon multiplier; do NOT add an inventory count to this mark. Do NOT change shelf reward x10 to x20. Do NOT add another purchase button, close button, modal, navigation, new currency or standalone frame. The existing full gift screen stays visible and legible. ONE full portrait screenshot only, no side-by-side comparison, no collage, no caption outside the game screen. This is a coupon AVAILABLE state after claiming a usable coupon.'''
task=dict(schema_version=1,task_id=tid,status='pending',type='general',
 user_prompt='补出原礼包可用双倍券标识；用同款蓝金×2券+原生短提示，不改变原价和基础数量。',
 goal='玩家在原礼包界面一眼识别当前可用双倍券；和券道具同一视觉，保留真实现役购买界面。',
 params=dict(model='gpt',aspect_ratio='9:16',reference_images=[str(refs/'原礼包_异国美酒_原生.webp'),str(refs/'双倍券道具_蓝金x2_v1.png')],prompt=prompt,
             output_dir=str(ROOT/'candidates'),output_filename='原礼包_可用双倍券标识_v1.png',postprocess='none'),
 started_at=None,finished_at=None,result=dict(saved_to=[],candidates=[],history_lines_appended=0,backend=None),error=None,retry_count=0,created_by='main-agent')
(SKILL/'state/tasks'/f'{tid}.json').write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'task.json').write_text(json.dumps(dict(task_id=tid,reused_icon=str(icon),scope='只补道具与原礼包标识；专区交leader用Claude优化'),ensure_ascii=False,indent=2),encoding='utf-8')
print(tid)
