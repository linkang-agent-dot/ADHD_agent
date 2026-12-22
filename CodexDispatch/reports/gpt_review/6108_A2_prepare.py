import json
from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
for label in sys.argv[1:]:
    m = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    for rel in ['client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs', 'client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs']:
        target = root / (label + '_source') / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', m['head'] + ':' + rel]))
    print(label, 'context frozen from', m['head'])
