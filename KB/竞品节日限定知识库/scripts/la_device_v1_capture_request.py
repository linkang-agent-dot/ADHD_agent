import json
from pathlib import Path
root=Path(r'D:\gamelab_cache\la_device_presentation_20261117')
source=root/'viewer_sources/b6680700745c04af_probe_no_request_a00aea759015/apk_original_config.json'
request=json.loads(source.read_text(encoding='utf-8-sig'));assert request['captureRequested'] is False
request['captureRequested']=True
out=root/'viewer_requests/v1_black_crow_world_dist100_single.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
print(out)
