from pathlib import Path
import subprocess
src=Path(r'D:\X3Worktrees\cardbook-prestige-20261120');dst=Path(r'D:\X3Worktrees\cardbook-prestige-master-20261120')
patch=subprocess.check_output(['git','-C',str(src),'show','--format=','--binary','9ec65d3a98a','--','client/Assets/Scripts/UI/CardBook/UICardBookFestival.cs'])
subprocess.run(['git','-C',str(dst),'apply','--3way','-'],input=patch,check=True)
print('Resource preview fix transferred only this C# delta to master.')
