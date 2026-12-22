from ml import *
ps=[p for p in t if p.startswith(('gdconfig/Tools/table_exporter/','gdconfig/tsv/','client/Assets/Editor/Config/DisplayKey/','client/Assets/Res/Config/DisplayKey/','gdconfig/scripts/')) or p.endswith(('/DisplayKeyConfig.cs','/DisplayKeyConfig.cs.meta','/iOSImageDisplayKeyChecker.cs','/check_dk_integrity.py','/scan_unregistered_dk.py')) or p in ['.gitattributes','gdconfig/.gitattributes']]
print('prepare',len(ps),flush=True)
more(ps)
print('ok',flush=True)
