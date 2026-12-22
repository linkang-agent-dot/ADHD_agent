"""Run the user's requested, read-only Claude review and persist its full result."""
from pathlib import Path
import subprocess,sys,json,shutil,uuid
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
round_name=sys.argv[1] if len(sys.argv)>1 else 'v1'
prompt=(ROOT/f'request-{round_name}.md').read_text(encoding='utf-8')
cmd=shutil.which('claude.cmd') or shutil.which('claude')
assert cmd,'Claude CLI not found'
config=ROOT/'readonly-mcp.json';config.write_text('{"mcpServers":{}}',encoding='utf-8')
session=str(uuid.uuid4())
args=[cmd,'-p','--permission-mode','dontAsk','--tools','Read,Glob,Grep','--allowedTools','Read,Glob,Grep','--strict-mcp-config','--mcp-config',str(config),'--no-chrome','--disable-slash-commands','--session-id',session,'--output-format','json']
(ROOT/f'run-{round_name}.json').write_text(json.dumps({'session_id':session,'task':'read-only Claude visual review','status':'running'},indent=2),encoding='utf-8')
print('CLAUDE_REVIEW_STARTED',session,flush=True)
proc=subprocess.run(args,input=prompt.encode('utf-8'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=str(ROOT.parent))
raw=proc.stdout.decode('utf-8',errors='replace');err=proc.stderr.decode('utf-8',errors='replace')
(ROOT/f'response-{round_name}.json').write_text(raw,encoding='utf-8');(ROOT/f'stderr-{round_name}.log').write_text(err,encoding='utf-8')
try:
    result=json.loads(raw);text=result.get('result',raw)
except ValueError:
    result={};text=raw
(ROOT/f'review-{round_name}.md').write_text(text,encoding='utf-8')
(ROOT/f'run-{round_name}.json').write_text(json.dumps({'session_id':session,'exit_code':proc.returncode,'is_error':result.get('is_error'),'status':'finished','models':list(result.get('modelUsage',{}))},ensure_ascii=False,indent=2),encoding='utf-8')
print('CLAUDE_REVIEW_EXIT',proc.returncode,'IS_ERROR',result.get('is_error'),flush=True)
print(text[:16000],flush=True)
if err:print('STDERR',err[:1500],flush=True)
raise SystemExit(proc.returncode)
