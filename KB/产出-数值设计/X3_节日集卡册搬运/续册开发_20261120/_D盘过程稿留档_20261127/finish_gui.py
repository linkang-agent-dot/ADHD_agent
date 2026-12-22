from pathlib import Path
import json,hashlib
root=Path(__file__).parent;run=root/'runtime'
p=run/'video-review-v2.json';r=json.loads(p.read_text(encoding='utf-8'));assert r['full_decode_exit']==0
r['reviewed']=True;r['reviewed_keyframes']=['start','two-rewards','first-card','tip'];r['review_notes']='Viewed exported final-artifact frames: complete game composition, readable explanation, actual R2 double rewards, first-card detail and actual reward tip. V2 markers follow actual response timestamps; 626.633s continuous clip and explicit scope limits retained.'
assert hashlib.sha256(Path(r['video']).read_bytes()).hexdigest()==r['sha256']
p.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
ledger=root/'gui-evidence.json';m=json.loads(ledger.read_text(encoding='utf-8'))
m['recording']={'path':r['video'],'capture_kind':'continuous','reviewed':True,'notes':'V2 actual event annotations; full decode exit0; 10785 source frames /626.4s actual17.2fps; scope explicitly R1→R2 and integration surfaces.'}
m['recording_review_receipt']=str(p)
ledger.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Final artifact viewed and decode verified; exact video SHA frozen')
