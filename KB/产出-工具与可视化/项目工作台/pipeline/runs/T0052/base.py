from pathlib import Path
import os,sys,subprocess as sp,re
d=Path(__file__).parent
a=Path('C:/x3-wt/T0028')
os.environ.update(GIT_SSH='C:/Windows/System32/OpenSSH/ssh.exe',GIT_LFS_SKIP_SMUDGE='1',PYTHONUTF8='1')
def g(*args):
 return sp.check_output(['git','-c','filter.lfs.process=','-c','filter.lfs.required=false','-c','filter.lfs.clean=',*args],cwd=a).decode('utf8').strip()
br='fix/C040-T0028-master'
cfbr='fix/C040-T0050-config'
ui='client/Assets/Scripts/UI/CardBook/'
f1=ui+'UICardBookRecycleMain.cs'
f3=ui+'UICardGetReward.cs'
f2='gdconfig/tsv/ActvOnline__ActvOnline.tsv'
ft='gdconfig/tsv/i18n/Text__Text.tsv'
files=[f1,f2,f3,ft]
