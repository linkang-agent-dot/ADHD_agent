"""Use approved cleanup rules, adding every shared-Unity owner path as a hard protection."""
import copy,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('_approved_disk_cleanup_rules',r'C:\ADHD_agent\KB\方法论\tools\disk_cleanup_rules.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
for name,value in vars(base).items():
    if not name.startswith('__'):globals()[name]=value
import disk_cleanup as engine
PROTECT=copy.deepcopy(base.PROTECT)
for filename in base.PROTECT['owner_files']:
    p=Path(filename);assert p.is_file(),'Owner file missing: '+filename
    PROTECT['never_touch'].extend(sorted(engine._extract_paths(p.read_text(encoding='utf-8'))))
PROTECT['never_touch']=list(dict.fromkeys(PROTECT['never_touch']))
