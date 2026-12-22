"""Prepare a private one-time transfer configuration; never expose task transfer credentials."""
import json,secrets
from pathlib import Path
E=Path('E:/CompetitorRender/SS_01a1f6a7_20261120');p=E/'rescue_receiver/transfer.json';assert not p.exists();cfg={'token':secrets.token_hex(32),'keys':['002','001']};p.write_text(json.dumps(cfg),encoding='utf-8');print('Prepared bounded source transfer receiver; source trees remain read-only.')
