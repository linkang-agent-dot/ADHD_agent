"""Self-contained HTML view of the existing, verified monitoring state."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build_dashboard(state):
    from bug_monitor import cached as cached_bugs
    names = json.loads((ROOT/'config/item_names.json').read_text(encoding='utf-8'))
    task_names = json.loads((ROOT/'config/task_names.json').read_text(encoding='utf-8'))
    advanced = state.get('advanced')
    if advanced and any('players' not in row for row in advanced.get('task_types',[])):
        raw_path = Path(state['snapshot'])/'depth_records.json'
        if raw_path.is_file():
            from advanced_data import with_type_players
            raw = json.loads(raw_path.read_text(encoding='utf-8'))
            advanced = with_type_players(advanced,raw['rows'],task_names)
    payload = {
        'collected_at': state['collected_at'],
        'cutoff': state['cutoff_exclusive'],
        'daily': state['daily'],
        'period': state['period'],
        'names': {x['asset_id']: names.get(x['asset_id'],x['asset_id']).removeprefix('TXT_')
                  for x in state['daily']['asset_daily'] if x['asset_id']!='_ALL'},
        'task_names': task_names,
        'advanced': advanced,
        'bugs': state.get('bugs') or cached_bugs(),
    }
    encoded = json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    template = (ROOT/'dashboard_template.html').read_text(encoding='utf-8')
    assert template.count('__MONITOR_DATA__')==1
    html=template.replace('__MONITOR_DATA__',encoded)
    ui=(ROOT/'advanced_ui.js').read_text(encoding='utf-8')
    bugs_ui=(ROOT/'bugs_ui.js').read_text(encoding='utf-8')
    return html.replace('</body>','<script>'+ui+'</script>\n<script>'+bugs_ui+'</script>\n</body>')
