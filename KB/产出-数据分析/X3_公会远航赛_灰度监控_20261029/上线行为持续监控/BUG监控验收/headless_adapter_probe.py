"""Actual pythonw host probe: no console, reuse source helper, read one row only."""
import datetime
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
out=Path(__file__).with_name('headless_adapter_probe.json')
try:
    import bug_monitor
    console_absent=sys.stdout is None
    mod=bug_monitor.existing_module()
    assert sys.stdout is None and console_absent
    rows=mod.ark('/ticket/all/page',{'pageIndex':1,'pageSize':1,'waitTimeAsc':False}) or []
    assert len(rows)==1
    result={'passed':True,'host':sys.executable,'stdout_is_none':console_absent,'aics_rows_read':len(rows),'verified_at':datetime.datetime.now().astimezone().isoformat()}
except Exception as exc:
    result={'passed':False,'host':sys.executable,'error_type':type(exc).__name__}
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
raise SystemExit(0 if result['passed'] else 1)
