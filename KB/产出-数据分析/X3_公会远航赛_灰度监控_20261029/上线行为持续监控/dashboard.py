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
    html=html.replace('</body>','<script>'+ui+'</script>\n<script>'+bugs_ui+'</script>\n</body>')
    return localize(html,state.get('config') or {})


def localize(html,cfg):
    """The template was written for period 1 (108 servers, 10-29 rollout). Rewrite its
    period-specific wording from the resolved period config; every swap must hit."""
    if 'period_key' not in cfg:
        return html  # legacy first-period state: leave the archive wording untouched
    n=len(cfg['servers']);bs,be=cfg['baseline_start'],cfg['baseline_end'];rs=cfg['rollout_start'];pe=cfg['period_end']
    md=lambda x:x[5:7]+'/'+x[8:10]
    swaps=[
        ('上线行为监控</span></h1>',cfg['label']+'</span></h1>'),
        ('每小时更新 · 本页自动刷新','每 6 小时更新 · 本页自动刷新'),
        ("d>='2026-10-22'&&d<='2026-10-28'",f"d>='{bs}'&&d<='{be}'"),
        ('累计数据从 10/29 07:00 起；日趋势使用相同 108 服，不拆组。',f'本期累计从 {md(rs)} {rs[11:16]} 起（含预告期），期末 {md(pe)} {pe[11:16]}；日趋势使用相同 {n} 服，不拆组。'),
        ('范围为本次部署 108 服。基线：2026/10/22–10/28；10/29 为过渡日，10/30 08:00 为主上线标记。累计从 10/29 07:00 开始，所有产品使用同一窗口。',
         f"范围：{cfg['scope']}。期次由 TimeCycle {cfg['timecycle']['ID']}（起点 {cfg['timecycle']['StartTime']} UTC，每 {cfg['timecycle']['ReOpenTime']} 一期）推算；配置读 {cfg['config_ref']}@{cfg['master_sha'][:10]}。基线：{bs}–{be}（开赛前 7 天）。累计从 {rs} 开始到 {pe}，所有产品使用同一窗口。下期开赛 {cfg.get('next_period_start') or '—'}。"),
        ('本机保持登录在线时每小时 10 分更新，观察至 11/11 08:00。','本机保持登录在线时每 6 小时更新一次（计划任务 CodexX3RegattaBehaviorMonitor），到 2027-01-05 自动停。'),
        ("['主上线日期','10 / 30','08:00 开赛 · 10/29 过渡']",f"['本期开赛','{rs[5:7]} / {rs[8:10]}','{cfg['launch_marker'][11:16]} 开赛 · 期末 {md(pe)} {pe[11:16]}']"),
        ('基线为上线前 7 日，10/29 是过渡日。','基线为开赛前 7 日。'),
        ("full==='2026-10-29'","false"),
        ('3*3600000','8*3600000'),
        ("'从 10/29 07:00 起'",f"'从 {md(rs)} {rs[11:16]} 起'"),
    ]
    for a,b in swaps:
        if a not in html:raise RuntimeError('template wording changed, cannot localize: '+a[:40])
        html=html.replace(a,b)
    for a in ['108 服','108服','108 SERVERS']:
        html=html.replace(a,a.replace('108',str(n)))
    return html
