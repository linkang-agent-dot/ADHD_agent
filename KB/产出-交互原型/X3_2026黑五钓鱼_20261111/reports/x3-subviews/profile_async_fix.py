from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).parent;src=(HERE/'performance_recheck.py').read_text(encoding='utf-8').split('for trial in range(2):',1)[0];ns={'__file__':str(HERE/'performance_recheck.py')};exec(compile(src,str(HERE/'performance_recheck.py'),'exec'),ns);mod=ns['mod'];base=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/performance-recheck/before-async.html');ns['SOURCES']['before']=base;mod.R=HERE/'performance-recheck/async-fix';mod.R.mkdir(exist_ok=True);mod.V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/performance-recheck/async-fix')
for trial in range(2):
 for label in ['before','after']:
  sys.argv=[str(HERE/'profile_async_fix.py'),label,'--html',label,'--runs','1','--offset',str(trial),'--trace-profile','standard'];mod.main()
(mod.R/'sources.json').write_text(json.dumps({k:{'path':str(v),'sha256':hashlib.sha256(v.read_bytes()).hexdigest()}for k,v in ns['SOURCES'].items()},ensure_ascii=False,indent=2),encoding='utf-8')
