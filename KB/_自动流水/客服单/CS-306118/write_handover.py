from pathlib import Path
root = Path(__file__).resolve().parent
print('Current authoritative handover:', root / 'README.md')
print('Do not regenerate from the superseded explanatory draft; maintain README.md directly.')
