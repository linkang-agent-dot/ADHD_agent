"""Run existing1363 encoder gates with a full exception trace; never relax them."""
import json,shutil,os
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');source=E/'导出输入/ss_back_encode_own_zero5b_r10_r52_retry_pc39';out=E/'导出输入/ss_back_encode_own_zero1363_diag';assert not out.exists();shutil.copytree(source,out,copy_function=os.link)
p=out/'encode.py';s=p.read_text(encoding='utf-8');old="for row_index,run in enumerate(batch['runs']):";assert s.count(old)==1;s=s.replace(old,"for row_index,run in enumerate(r for r in batch['runs'] if r['id']=='29201363'):")
old="except Exception as exc:blocked.append({'id':sid,'error':str(exc)});";assert s.count(old)==1;s=s.replace(old,"except Exception as exc:\n  import traceback\n  trace=traceback.format_exc();print(trace,flush=True);blocked.append({'id':sid,'error':str(exc),'exception_type':type(exc).__name__,'traceback':trace});")
compile(s,str(p),'exec');temp=out/'encode.py.new';temp.write_text(s,encoding='utf-8');os.replace(temp,p);print(out)
