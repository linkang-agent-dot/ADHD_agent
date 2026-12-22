"""Independent S4 delivery tranche; preserves the accepted 15-car delivery bytes."""
import json
from pathlib import Path
import lz_march_delivery_20261119 as enc
S4=enc.OUT/'S4恐龙3款'
enc.OUT=S4
rows=[]
for folder in sorted((enc.C/'s4_models').iterdir()):
 if not enc.evidence_path(folder).is_file():continue
 r=enc.finish(folder);r.update(default_acquisition=False,default_classification_basis='原decoration.type_gain=10、season=4；原常规默认获取车type_gain=1。S4专属行军外观，当前无付费/售卖证明。',acquisition_payment_status='未证，不推为付费皮肤')
 enc.write(S4/r['id']/(r['id']+'.json'),r);rows.append(r)
sheet=enc.batch_sheet(rows);target=sheet.with_name('LastZ_S4恐龙3款_首中帧_20261119.png');target.write_bytes(sheet.read_bytes())
enc.write(S4/'交付清单.json',{'records':rows,'count':len(rows),'default_acquisition':False,'source_type_gain':'10','season':'4','payment_status':'未证','contact_sheet':str(target),'leader_review':'pending','web_modified':False})
print(json.dumps({'count':len(rows),'sheet':str(target),'out':str(S4)},ensure_ascii=False))
