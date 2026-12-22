import shutil
from pathlib import Path
E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');P=E/'UnityProject';D=E/'宿主源码/v5_r1编译失败';D.mkdir(exist_ok=True)
for p in [P/'outputs/v5/android-original-build.log',P/'Assets/Preview/SsNativePlayer.cs']:
 if p.exists():shutil.copyfile(p,D/p.name)
p=P/'Assets/Preview/SsNativePlayer.cs';s=p.read_text(encoding='utf-8-sig');old='public float orthoSize;';assert s.count(old)==1 and 'public bool pixelFit;' not in s;s=s.replace(old,old+'public bool pixelFit;public List<string> pixelFitEvidence=new List<string>();');p.write_text(s,encoding='utf-8');D=E/'宿主源码/v5_r2';D.mkdir();shutil.copyfile(p,D/p.name)
