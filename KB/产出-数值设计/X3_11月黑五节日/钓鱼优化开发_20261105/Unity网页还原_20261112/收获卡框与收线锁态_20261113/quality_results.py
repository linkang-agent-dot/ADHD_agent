from pathlib import Path
import json
root=Path('C:/Users/linkang/.agents/skills/x3-media/state/tasks')
for t in ['20261113-182857-b3f2','20261113-182856-0c13','20261113-182857-18d8','20261113-183722-c29c']:
 d=json.loads((root/(t+'.json')).read_text(encoding='utf-8'));print(json.dumps({'task':t,'status':d['status'],'saved_to':d['result'].get('saved_to')},ensure_ascii=False))
