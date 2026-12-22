"""Copy prepared small source-fetch inputs to physical D; no old E content edited or moved."""
import shutil,json
from pathlib import Path
E=Path('E:/CompetitorRender/SSBack_01a1f32a_20261120');D=Path('D:/CompetitorRender/SSBack_01a1f32a_20261120');src=E/'下载输入/ss_back_light_sound';dst=D/'下载输入/ss_back_light_sound';assert src.is_dir() and not dst.exists() and shutil.disk_usage('D:/').free>=5*2**30
shutil.copytree(src,dst);out=D/'灯与声音';out.mkdir(parents=True,exist_ok=True)
for name in ['取源计划.json','原组件字段.json','原组件激活状态.json']:shutil.copyfile(E/'灯与声音'/name,out/name)
print(json.dumps(dict(input=str(dst),source_E_preserved=True,new_writes_only_D=True),ensure_ascii=False))
