"""Regression for native/custom Lua listing aliases and slices, using fixed source snapshots."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
tool=ROOT/'scripts/lua_dis_slice.py'
cases=[
    ('custom',Path('D:/gamelab_cache/last_war/probe_20261116/code/ActEasterEggTemplate.lua.dis'),
     {'UpdateData','GetTaskStageRewardList'},181,[181,211],'taskStageRewardList'),
    ('native',Path('D:/gamelab_cache/dark_war_survival/probe_20261116/code/HalloweenMinigameDataManager.lst'),
     {'RequestFinish','OnFinishResponse'},78,[78,104],'activityId'),
]
checks=[]
for kind,source,names,line,expected_range,body_token in cases:
    assert source.is_file()
    command=[sys.executable,'-X','utf8',str(tool),str(source)]
    alias_run=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',check=True)
    aliases=json.loads(alias_run.stdout)['top_level_aliases']
    assert names<={r['name'] for r in aliases},(kind,aliases)
    slice_run=subprocess.run(command+['--source-line',str(line),'--limit','12'],
        capture_output=True,text=True,encoding='utf-8',check=True)
    first,body=slice_run.stdout.split('\n',1)
    meta=json.loads(first)
    assert meta['source_range']==expected_range and body_token in body,(kind,meta)
    checks.append({'format':kind,'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'aliases':len(aliases),'required_aliases':sorted(names),'source_range':meta['source_range'],'result':'PASS'})
result={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'PASS',
        'tool_sha256':hashlib.sha256(tool.read_bytes()).hexdigest(),'checks':checks,
        'scope':'two source-format utility regression; does not validate game rewards or runtime'}
(ROOT/'evidence/20261116/lua_slice_regression.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
