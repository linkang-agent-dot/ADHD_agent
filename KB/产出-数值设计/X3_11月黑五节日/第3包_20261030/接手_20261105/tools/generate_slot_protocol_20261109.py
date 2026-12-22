from pathlib import Path
import subprocess,json,re,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');log=O/'撤券_官方协议生成.log';assert not log.exists()
cmd=['dotnet','run','--project','Tools/ProtogenCli/ProtogenCli.csproj','-v','q','--',str(W/'client')]
with log.open('wb') as stream:p=subprocess.run(cmd,cwd=W/'server',stdout=stream,stderr=subprocess.STDOUT)
text=(W/'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs').read_text(encoding='utf-8-sig');version=int(re.search(r'MESSAGE_VERSION\s*=\s*(\d+)',text)[1]);md5=re.search(r'MESSAGE_FILE_MD5\s*=\s*"([^"]+)"',text)[1]
receipt={'at':datetime.datetime.now().astimezone().isoformat(),'command':cmd,'cwd':str(W/'server'),'exit':p.returncode,'message_version':version,'message_md5':md5,'latest_target_seed':2668,'log':str(log),'shared_Unity_used':False};(O/'撤券_协议生成回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(receipt,ensure_ascii=False),flush=True);assert p.returncode==0 and version>2668
