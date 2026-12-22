"""Check fresh power for a frozen owned capture and wake only its sleeping phone, using the driver's existing wake command."""
import json,subprocess
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');R=Path(__file__).resolve().parent.parent;D=R/'美术资产/交付暂存/A主城_20261119/SS_后半_01a1f32a';a=str(Path.home()/'AppData/Local/awm/bin/awm.exe');job='20261120-051953-2cc791';state=json.loads(subprocess.check_output([a,'status',job,'--json'],encoding='utf-8'));assert state['state']=='running' and state['device']['serial']=='R52N91BQZ0X';devices=json.loads(subprocess.check_output([a,'devices','--json'],encoding='utf-8'));assert next(r for r in devices if r['serial']=='R52N91BQZ0X')['job']==job;lease=json.loads(Path('C:/ADHD_agent/KB/方法论/活动程序开发/X3云Unity接入_20261117/awm_device_lease.json').read_text(encoding='utf-8-sig'));assert lease['devices']['R52N91BQZ0X']['current_owner']=='主城Codex01a1f32a / SS后半原资源';out=E/'探针输入/ss_back_owned_power_051953';assert not out.exists();out.mkdir(parents=True);(out/'input.json').write_text(json.dumps({'native_job':job,'serial':'R52N91BQZ0X','scope':'Read fresh power of owned capture. Only if sleeping, repeat original own driver KEYCODE_WAKEUP; no app navigation, installation or source changes.'},ensure_ascii=False,indent=2),encoding='utf-8');(out/'power_probe.py').write_text('''import json,subprocess,re,time
from pathlib import Path
c=json.loads(Path('input.json').read_text(encoding='utf-8'));p=['/Users/tap4fun/bin/adb','-s',c['serial']]
def run(args):return subprocess.run(p+args,capture_output=True,timeout=20).stdout.decode('utf-8','replace')
power=run(['shell','dumpsys','power']);print('OWNED_NATIVE_JOB',c['native_job']);print('POWER_BEFORE','\\n'.join(x.strip() for x in power.splitlines() if any(k in x for k in ['mWakefulness=','mInteractive=','mDisplayReady='])))
if re.search(r'mWakefulness=(Asleep|Dozing)',power):
 print('REPEAT_OWN_DRIVER_WAKEUP',run(['shell','input','keyevent','KEYCODE_WAKEUP']));time.sleep(2);power=run(['shell','dumpsys','power']);print('POWER_AFTER','\\n'.join(x.strip() for x in power.splitlines() if 'mWakefulness=' in x))
else:print('NO_WAKE_COMMAND_NEEDED')
raw=run(['exec-out','run-as','com.tap4fun.ssoriginal','cat','files/output/29200688-cycle/probe.json'])
try:
 d=json.loads(raw);print('PROGRESS_AFTER',json.dumps({k:d.get(k) for k in ['skinId','phase','frames','error']},ensure_ascii=False))
except ValueError:print('PROGRESS_UNAVAILABLE',raw[:120])
''',encoding='utf-8');print(out)
