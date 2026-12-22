import json,hashlib
from pathlib import Path
from datetime import datetime
from PIL import Image
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f=A/'批量原生作业.json';reg=read(f)
for g,j,i in [('006','20261120-012903-4596d7','ss_bulk_encode_006_0932_py39'),('007','20261120-012925-9f09fd','ss_bulk_encode_007_0933'),('008','20261120-012947-907ade','ss_bulk_encode_008_0935'),('009','20261120-013013-0f27fe','ss_bulk_encode_009_0936_py39')]:reg['jobs'][g].update(encode_job=j,encode_input=i)
f.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding='utf-8')
notes=read(A/'批量逐组自验.json')
for g,held,warn in [('002',['29201288','29201388'],['29201257','29201258']),('004',['29201189','29201190','29201052'],['29201178'])]:
 O=E/'导出作业'/reg['jobs'][g]['encode_job']/'out';m=read(O/'manifest.json')
 notes[g]={'reviewed_at':datetime.now().astimezone().isoformat(),'verdict':'self_visual_pass','accepted_ids':[r['id'] for r in m['records'] if r['id'] not in held],'held_ids':{sid:'封面主体极小或主要为粒子，待核源/改善取景，不计合格' for sid in held},'native_contact_sha256':sha(O/'native_contact.png'),'cover_contact_sha256':sha(O/'cover_decoded_contact.png'),'note':'已实际查看原区间五点及GIF解码四点全部分段；选定款主体完整，原动态/特效可辨，背景干净；极小或疑似仅粒子款不放行；接触表保留全组并以精确accepted_ids为准。','warnings':{sid:['主体偏小·待重取景'] for sid in warn}}
(A/'批量逐组自验.json').write_text(json.dumps(notes,ensure_ascii=False,indent=2),encoding='utf-8')
D=E/'审图分段_0931';D.mkdir(exist_ok=True)
for g in ['003','005']:
 O=E/'导出作业'/reg['jobs'][g]['encode_job']/'out';m=read(O/'manifest.json');print(g,'ids',[r['id'] for r in m['records']],'held',[r['id'] for r in m['blocked']])
 for stem,rowh in [('native_contact',225),('cover_decoded_contact',270)]:
  with Image.open(O/(stem+'.png')) as im:
   for n in range(0,10,3):im.crop((0,n*rowh,im.width,min(im.height,(n+3)*rowh))).save(D/(g+'_'+stem+'_'+str(n)+'.png'))
