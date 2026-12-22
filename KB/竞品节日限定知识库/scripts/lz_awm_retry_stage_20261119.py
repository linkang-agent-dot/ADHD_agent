"""Stage one authorized Last Z original-client retry from existing APK bytes."""
import json,uuid
from pathlib import Path
SRC=Path(r'D:\gamelab_cache\_awm\20261117\lastz_smoke\input');BASE=Path(r'D:\gamelab_cache\_awm\20261119\lastz_retry_01a1f316');TAG='lastz_retry_'+uuid.uuid4().hex[:10];target=BASE/TAG
assert not target.exists();target.mkdir(parents=True)
apks=sorted(SRC.glob('*.apk'));assert len(apks)==3
for p in apks:(target/p.name).hardlink_to(p)
(target/'apk-inputs.sha256').write_bytes((SRC/'apk-inputs.sha256').read_bytes())
runner=(SRC/'run.sh').read_text(encoding='utf-8');probe=(SRC/'guest_probe.py').read_text(encoding='utf-8')
assert runner.count('mkdir -p out')==1 and probe.count("out=Path('out')")==1 and probe.count('time.sleep(585)')==1
runner=runner.replace('mkdir -p out','mkdir -p out/'+TAG).replace('out/','out/'+TAG+'/').replace('mkdir -p out/'+TAG+'/'+TAG,'mkdir -p out/'+TAG)
probe=probe.replace("out=Path('out')","out=Path('out/"+TAG+"')").replace('time.sleep(585)','time.sleep(180)').replace('after_cancel_600s','after_cancel_195s')
compile(probe,'guest_probe.py','exec');(target/'run.sh').write_bytes(runner.encode('utf-8'));(target/'guest_probe.py').write_bytes(probe.encode('utf-8'))
receipt={'input':str(target),'output_tag':TAG,'serial':'R5CR30YEZ2F','package':'com.readygo.barrel.gp','source':str(SRC),'new_apk_download_bytes':0,'max_observation_seconds':240,'cleanup':'AWM original automatic cleanup for newly installed app; no device-keep-apps','authorization':'leader linkang-25 2026-11-19 17:57 one LastZ retry; no account login/payment/other apps'}
(BASE/'stage.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False))
