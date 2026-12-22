from pathlib import Path
p=Path(__file__).parent/'dependencies_finish.py';s=p.read_text(encoding='utf-8-sig').replace("':(glob)client/Assets/**/*.meta'", "':(glob)client/Packages/**/*.meta'");s=s.replace("'exists':path in s.tree,'blob':s.tree.get(path)", "'exists':subprocess.run(['git','-C',str(REPO),'cat-file','-e',s.sha+':'+path],capture_output=True).returncode==0,'blob':subprocess.check_output(['git','-C',str(REPO),'rev-parse',s.sha+':'+path]).decode().strip()")
p.write_text(s,encoding='utf-8')
