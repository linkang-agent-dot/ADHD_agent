import json,hashlib
from pathlib import Path
from PIL import Image
p=Path(r'D:\gamelab_cache\la_device_presentation_20261117\viewer_results\20261117-142302-5a9236\out\20261117-142302-5a9236')
for name in ['session-report.json','final-completion.json','final-probe.json']:
 d=json.loads((p/name).read_text(encoding='utf-8-sig'));print(name,json.dumps({k:d.get(k) for k in ['mode','automation_passed','errors','other_package_paths_unchanged','new_viewer_uninstalled','pulled_png_count','unique_png_sha256_count','done','ok','reason','run_id','capture_complete','capture_requested','game_presentation_accepted','frames_written','graphics_api','graphics_device','color_space','timeline_duration'] if k in d},ensure_ascii=False)[:3500])
for image in p.rglob('*.png'):
 with Image.open(image) as im:print('IMAGE',str(image),im.size,im.mode,image.stat().st_size);im.verify()
 print('SHA256',hashlib.sha256(image.read_bytes()).hexdigest())
print('verify',Path(r'D:\gamelab_cache\la_device_presentation_20261117\viewer_capture_verify_20261117-142302-5a9236.json').read_text(encoding='utf-8-sig'))
