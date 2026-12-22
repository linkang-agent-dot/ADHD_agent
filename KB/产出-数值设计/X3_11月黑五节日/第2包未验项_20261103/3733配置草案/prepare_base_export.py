from pathlib import Path
import sys,os,subprocess,json,datetime
W=Path(r"D:\X3Worktrees\bf-wave2-audit-20261103");O=Path(__file__).parent
code="import ExportTable; ExportTable.export_tables(r'D:/X3Worktrees/bf-wave2-audit-20261103/.runtime_merge/base_export', r'D:/X3Worktrees/bf-wave2-audit-20261103/.runtime_merge/base_source/gdconfig/tsv', [])"
cmd=[sys.executable,"-X","utf8","-c",code];env=os.environ.copy();env['X3_CLIENT_ROOT']=str(W/'client');env['CLIENT_PATH']=str(W/'client')
with (O/'base_export.log').open('wb') as log:r=subprocess.run(cmd,cwd=W/'gdconfig/Tools/table_exporter',env=env,stdout=log,stderr=subprocess.STDOUT)
(O/'base_export_result.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'command':cmd,'cwd':str(W/'gdconfig/Tools/table_exporter'),'source_ref':'4a4773cda15afb5c4947e856bc80015a2756b3a0','exit_code':r.returncode,'purpose':'baseline only for safe protobuf three-way delta; shared unchanged'},ensure_ascii=False,indent=2),encoding='utf-8');print('BASE_EXPORT_EXIT',r.returncode);sys.exit(r.returncode)
