"""Verify the current Tavern Legend survey and real collection provider."""
import json
from pathlib import Path
settings=json.loads((Path(__file__).resolve().parent/'collector-endpoint.json').read_text(encoding='utf-8'))
if settings.get('provider')=='google_forms_custom':
    from verify_immersive import main
elif settings.get('provider')=='google_forms':
    from verify_forms import main
else:
    from verify_v4 import main

if __name__=="__main__": main()
