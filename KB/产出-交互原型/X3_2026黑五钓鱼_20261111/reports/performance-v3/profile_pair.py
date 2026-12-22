from pathlib import Path
import subprocess,sys
R=Path(__file__).parent
for trial in range(3):
 for label,html in [('before-standard','reports/performance-v3/before_sources/index.html'),('after-standard','index.html')]:
  subprocess.run([sys.executable,'-X','utf8',str(R/'profile_cast.py'),label,'--html',html,'--runs','1','--offset',str(trial),'--trace-profile','standard'],check=True)
