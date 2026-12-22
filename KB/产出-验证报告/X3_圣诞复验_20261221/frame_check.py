from resources import *
import sys
sys.path.insert(0,'C:/ADHD_agent/KB/方法论/tools')
import x3_heroclub_frame_edge_check as e
p=next(p for p in assets if p.endswith('interact_frame_bg.png'))
path=Path(Path(p).name)
os.environ['GIT_LFS_SKIP_SMUDGE']='0'
data=s.run(['git','-C',wt('dev'),'lfs','smudge',p],input=git('show',df+':'+p),capture_output=True,check=True).stdout
assert data.startswith(b'\x89PNG')
path.write_bytes(data)
e.make_table([str(path)],'inset101711.json')
