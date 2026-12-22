from pathlib import Path
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path(__file__).parent
for label, head in [('6108_A', '48e70bc0f32'), ('6109_A', '93bb2290e58')]:
    for rel in ['client/Assets/Scripts/UI/Gift/UIGoldBrickShortageDialog.cs',
                'client/Assets/Scripts/Sdk/TGS/TgsHelper.Pay.cs']:
        raw = subprocess.check_output(['git', '-C', 'C:/x3-project', 'show', head + ':' + rel])
        target = root / (label + '_source') / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    print(label, 'copied unchanged production context from frozen head')
