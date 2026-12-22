import sys,subprocess
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df'
ps=['client/ProjectSettings/TFW Settings/Editor/BuildConfigValidatorSettings.asset','client/Packages/com.tfw.resources@0.3.32/Editor/BuildConfigValidator/BuildConfigValidatorSettings.cs','client/Packages/com.tfw.resources@0.3.32/Editor/BuildConfigValidator/EditorBuildConfigValidator.cs']
for b in ['df','audit']:
 s=Snapshot(b)
 for p in ps:
  t=subprocess.check_output(['git','-C',r'C:\x3-project','show',s.sha+':'+p]);dst=root/'第二轮_20261119'/'source'/b/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(t)
 s.close()
print('settings saved')
