"""Package A-city artifacts and per-item receipts for the sole gallery writer.
No shared gallery, HTML or source index writes. Existing staged artifacts are byte-checked.
"""
import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
ART=ROOT/'美术资产';BATCH=ART/'主城皮肤_批次_20261119'
OUT=ART/'交付暂存/A主城_20261119'
CONTACT=ART/'审查接触表/20261119/A主城_01a1f32a'
OUT.mkdir(parents=True,exist_ok=True);CONTACT.mkdir(parents=True,exist_ok=True)
(OUT/'逐款JSON').mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def copy(src,dst):
    src=Path(src);dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():assert sha(src)==sha(dst),dst
    else:shutil.copyfile(src,dst)
    assert sha(src)==sha(dst)
    return str(dst)
source=json.loads((BATCH/'P&S/batch_reviewed.json').read_text(encoding='utf-8'))
rows=[]
for r in source['records']:
    if not r.get('image') or not r['static_preview_review']['approved']:continue
    media=copy(r['image'],OUT/'静图/P&S'/Path(r['image']).name)
    row={'key':r['key'],'game':'P&S','id':r['id'],'name':r['name'],'media':media,'media_sha256':sha(media),
         'media_type':'静图','original_source':r['source_image'],'configuration':r['configuration'],
         'sprite':r['sprite'],'has_dynamic':'否','dynamic_evidence':r['dynamic_review'],
         'source_manifest':str(BATCH/'P&S/batch_reviewed.json'),'source_manifest_sha256':sha(BATCH/'P&S/batch_reviewed.json'),
         'quality':{'executor_approved':True,'leader_approved':False,'criteria':'原世界玩家视角，透明底，完整主体，原尺寸RGBA铺底逐张审看','gaps':[]},
         'gallery_slot':'cover_candidate','file_source':'原件复制，未改像素/构图'}
    rows.append(row)
la=json.loads((BATCH/'LA/batch.json').read_text(encoding='utf-8'))
for r in la['records']:
    media=copy(r['gif'],OUT/'真机GIF/LA'/Path(r['gif']).name)
    receipt=Path(r['source_receipt']);original=json.loads(receipt.read_text(encoding='utf-8'))
    video=copy(r['source_video'],OUT/'原MP4/LA'/Path(r['source_video']).name)
    screen=Path(original['screenshot']);screen_path=copy(screen,OUT/'原截图/LA'/f'{r["id"]}.png')
    row={'key':r['key'],'game':'Last Asylum','id':r['id'],'name':r['name'],'media':media,'media_sha256':sha(media),
         'media_type':'原客户端真机GIF','original_source':{'path':video,'sha256':sha(video),'capture_receipt':str(receipt),'receipt_sha256':sha(receipt),
             'screenshot':screen_path,'screenshot_sha256':sha(screen_path),'serial':r['capture_serial'],'version':r['capture_version']},
         'has_dynamic':'是','dynamic_evidence':r['dynamic_components'],'native_resource_key':r['native_resource_key'],
         'frames':r['frames'],'duration_seconds':r['duration_seconds'],'dimensions':r['dimensions'],
         'quality':{'executor_approved':True,'leader_approved':False,'criteria':'按本次leader真机口径：原录像已审，整屏首中帧复核、GIF全帧解码，主体/动态可见',
             'gaps':['保留UI/地形；旧G2/G6封面标准不适用，能否直接换封面由leader按最新授权接库','约20秒观察段，不宣称零相位完整原循环']},
         'gallery_slot':'native_client_media_candidate','file_source':'已有原真机录像转GIF；本轮未新增拍摄'}
    rows.append(row)
font=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',18)
contacts=[]
for kind in ['静图','原客户端真机GIF']:
    selected=[r for r in rows if r['media_type']==kind]
    for page in range((len(selected)+9)//10):
        subset=selected[page*10:(page+1)*10]
        cw,ch=(500,465) if kind=='静图' else (310,400)
        sheet=Image.new('RGB',(cw*5,ch*2),(23,33,46));draw=ImageDraw.Draw(sheet)
        for j,r in enumerate(subset):
            x=j%5*cw;y=j//5*ch
            with Image.open(r['media']) as im:
                if kind=='静图':
                    piece=im.convert('RGBA');assert piece.width<cw and piece.height<ch-45
                    sheet.paste(piece,(x+(cw-piece.width)//2,y+4),piece)
                else:
                    for k,frame in enumerate([0,im.n_frames//2]):
                        im.seek(frame);piece=im.convert('RGB');piece.thumbnail((150,340))
                        sheet.paste(piece,(x+k*155,y+34))
            label=r['id']+' '+r['name']
            draw.text((x+6,y+(ch-40 if kind=='静图' else 4)),label,font=font,fill='white')
            draw.rectangle((x,y,x+cw-1,y+ch-1),outline=(65,80,100))
            r['contact_sheet']=str(CONTACT/f'{"PNS静图" if kind=="静图" else "LA真机GIF"}_{page+1:02}.png')
        p=Path(subset[0]['contact_sheet']);sheet.save(p);contacts.append({'path':str(p),'sha256':sha(p),'items':len(subset),'type':kind})
for row in rows:
    p=OUT/'逐款JSON'/(row['key']+'.json')
    p.write_text(json.dumps(row,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert len(rows)==73
verdict=copy(BATCH/'主城判定总账.json',OUT/'主城判定总账.json')
manifest={'at':datetime.now().astimezone().isoformat(),'session':'01a1f32a-4bea-7b42-981d-5548556a8442',
          'goal':'主城有无动态逐条取证，静图优先，动态GIF，单网页写者接库。',
          'status':'执行窗口审过，待leader审查/通知唯一网页写者',
          'authority':'本次LEADER_DISPATCH补充允许真机静图/GIF；不使用AWM Editor、不写网页数据',
          'counts':{'static':61,'native_client_gifs':12,'gif_unique_appearances':11,'new_captures':0},
          'excluded':[{'key':'puzzles_and_survival-skin-city-1059','name':'龙腾阁','reason':'G6：右侧紫碎片；不在本交付静图清单'}],
          'verdicts':verdict,'source_entry':str(BATCH/'README.md'),'contacts':contacts,'records':rows,'published':False}
(OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md='''# A主城交付暂存（2026-11-19）

主城Codex②：01a1f32a-4bea-7b42-981d-5548556a8442。只交A类，唯一网页写者仍为夜班。

已产：P&S61款原世界静图；LA12条真机GIF、11外观。LA为已有真机录像转码，本轮新增拍摄0；按本次leader授权交候选，保留整屏UI/地形与约20秒观察范围，不冒称隔离原资源完整周期。

入口为 `manifest.json`，逐款JSON在 `逐款JSON/`；每款附游戏/ID/名称、媒体、原源、SHA、动态证据、执行窗口合格结论和缺口。`原MP4/`、`原截图/`保留LA原证据；静图均原件字节复制。所有媒体复制后SHA与原件一致，GIF完整解码验证在原批台账。

接触表：`美术资产/审查接触表/20261119/A主城_01a1f32a/`，每10款一张，不满10的尾批也另存。61静图共7张，12GIF共2张。leader_verdict尚未填写，不能把执行窗口过审写成leader已验。

P&S1059龙腾阁因右边紫碎片剔除，原件仍在原批目录。判定总账927配置=动态83/静态62/待判782；本轮新判133=静62/动71。代码方法、原始JSON与后续清单见 `美术资产/主城皮肤_批次_20261119/README.md`。网页、索引及旧矩阵未改；通知夜班按key接库。
'''
(OUT/'README.md').write_text(md,encoding='utf-8')
validation={'at':manifest['at'],'media_files':len(rows),'per_item_json':len(list((OUT/'逐款JSON').glob('*.json'))),
            'static':61,'native_gifs':12,'contact_sheets':len(contacts),'copied_source_bytes_match':True,
            'original_mp4_preserved':12,'original_screens_preserved':12,'published':False}
(OUT/'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'delivery':str(OUT),'validation':validation,'contacts':str(CONTACT)},ensure_ascii=False))
