from pathlib import Path
import subprocess
d=Path(__file__).resolve().parent
(d/'Program.cs').write_text('\n'.join((d/f).read_text(encoding='utf-8-sig') for f in ['../gameLogic.inc','../flow.inc','test.inc']),encoding='utf8')
subprocess.run(['dotnet','run','--project','Logic.csproj'],cwd=d,check=True)
