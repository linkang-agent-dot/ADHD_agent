"""Read committed client/config text without touching the shared working tree."""
import subprocess,sys,re,json
SHA='f6c7136e730eebc837eb6152f41d4e798a064cd2'
path=sys.argv[1];source=subprocess.check_output(['git','-C','C:/x3-project','show',SHA+':'+path]).decode('utf-8-sig');lines=source.splitlines()
if len(sys.argv)>2 and sys.argv[2]=='match':
 pat=re.compile(sys.argv[3]);print('\n'.join(f'{i}: {s}'for i,s in enumerate(lines,1) if pat.search(s)))
else:
 begin=int(sys.argv[2]) if len(sys.argv)>2 else 1;end=int(sys.argv[3]) if len(sys.argv)>3 else len(lines);print('\n'.join(f'{i}: {s}'for i,s in enumerate(lines,1) if begin<=i<=end))
