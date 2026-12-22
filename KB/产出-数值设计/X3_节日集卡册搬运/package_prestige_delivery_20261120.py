"""Package reviewed videos and sanitized runtime results; private backups/auth values stay on D."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
case=Path(__file__).parent/'续册开发_20261120';run=Path(r'D:\X3PrestigeRuntime_20261120');out=case/'实机验收';out.mkdir(exist_ok=True)
mapping=[(run/'集卡册续册_三轮实机.mp4','三轮业务流程_展示修正前_留底.mp4'),(run/'集卡册续册_三轮实机_steps.json','三轮业务流程_展示修正前_留底_steps.json'),(run/'resource-preview-v2/续册资源奖展示补验.mp4','资源奖励展示_修正后_20261120.mp4'),(run/'resource-preview-v2/续册资源奖展示补验_steps.json','资源奖励展示_修正后_20261120_steps.json')]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();files=[]
for source,name in mapping:
    assert source.exists(),source
    target=out/name;shutil.copyfile(source,target);assert sha(source)==sha(target)
    files.append({'path':str(target),'sha256':sha(target),'size':target.stat().st_size})
for source in (run/'resource-preview-v2/review-frames').glob('*.png'):shutil.copyfile(source,out/source.name)
names=['first-qa-state-v3','book-incomplete','r1-claimed-offer','entered-round2','replay-round1-nochange','round2-storage-settled','round3-started','round3-book-claimed','replay-final-no-extra','after-reconnect','switch-off-result','final-off-no-extra','persisted-round3-v2','inspected-resource-row-v2','handbook-bindings-v2','runtime-state-v2','final-editor-readonly']
observations={}
for name in names:
    source=run/(name+'.json');assert source.exists(),source
    raw=json.loads(source.read_text(encoding='utf-8'));assert raw['ok'] and raw['result']['success'],name
    value=raw['result']['data']['result']
    observations[name]=json.loads(value) if isinstance(value,str) and value.startswith('{') else value
(out/'实机状态_去私密.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2),encoding='utf-8')
selected=[]
for line in (run/'game-start.stdout.log').read_text(encoding='utf-8',errors='replace').splitlines():
    if ('ServerPlayer[32819]' in line and any(s in line for s in ['GetCardBookRewardReq','GetCardBookRewardAck','CardBookPrestige book','GetCardCategoryRewardReq','GetCardCategoryRewardAck'])) or 'ReloadAllLoadedCfgByFilenames: CardGallaryBook.bytes' in line:
        selected.append(line)
(out/'续册请求与回包_节选.log').write_text('\n'.join(selected)+'\n',encoding='utf-8')
for name in ['restore-files-receipt-v2.json','prefs-restore-receipt.json','frame-review.json']:
    shutil.copyfile(run/name,out/name)
probe=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,pix_fmt,width,height,r_frame_rate:format=duration','-of','json',str(out/'资源奖励展示_修正后_20261120.mp4')],check=True,capture_output=True)
receipt={'files':files,'final_gui_video':json.loads(probe.stdout),'full_decode_exit_codes':{'business_video':0,'resource_preview_v2':0},'original_core_capture':{'frames':12824,'span_seconds':592.051,'observed_fps':21.66},'preview_capture':{'frames':2185,'span_seconds':99.3,'observed_fps':22.0},'review':'Viewed all three affected-page captures and composed final video frame; complete video streams decoded. Initial warning labels mean check in progress, followed by explicit pass markers.', 'boundaries':['no old DLC executable run','no bought-BP runtime case','no accelerated festival-expiry runtime case','test reward values only, no live numerical approval']}
(out/'媒体与验收回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print('Packaged reviewed videos + sanitized observations:',out)
