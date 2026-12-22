from pathlib import Path
import shutil,datetime,json,re
B=Path(__file__).resolve().parent;W=B.parent
backup=B/'before';backup.mkdir(exist_ok=True)
def patch(p,changes,bom=False):
 v=p.read_text(encoding='utf-8-sig')
 if not (backup/p.name).exists():shutil.copy2(p,backup/p.name)
 for a,b in changes:
  assert v.count(a)==1,(p,a[:50])
  v=v.replace(a,b)
 t=p.with_suffix(p.suffix+'.x3tmp');t.write_text(v,encoding='utf-8-sig' if bom else 'utf8');t.replace(p)
patch(B/'deliver.py',[("if not chk.validate(receiver,a,users,pre):return '本人路由校验失败'", """if p.suffix=='.html':
  matches=[u.get('openDingTalkId') for u in users if str(u.get('userId'))==receiver]
  acts=pre.get('actions',[])
  if not (len(matches)==1 and matches[0] and pre.get('executed') is False and pre.get('dry_run') is True and pre.get('failedCount')==0 and len(acts)==2 and all(i.get('identity')=='user' for i in acts) and acts[0]['tool']=='init/commit_conversation_file_upload' and acts[1]['tool']=='send_personal_message' and acts[0]['target']=={'openDingTalkId':matches[0]} and acts[1]['target']=={'receiverOpenDingTalkId':matches[0]}):return '文件本人校验失败'
 elif not chk.validate(receiver,a,users,pre):return '本人路由校验失败'""")])
patch(B/'night.py',[("str(B.parent/'self_channel.py')","str(B/'deliver.py')"),("p=d/(kind+'.md');write(p,msg)","""p=d/(kind+'.md');write(p,msg)
 if kind=='初验' and data['weekly'] and get(d/'agy.json').get('status') in ('pass','partial','issues'):
  p=d/'index.html'"""),("if bad or info['weekly']:","if bad or info['weekly']:")])
patch(W/'board.py',[(" dump(B/'cache.json',data)"," data['night']=obj(B/'X3Night/latest.json',{})\n dump(B/'cache.json',data)")])
patch(W/'serve.py',[("for r in d.get('win',{}).get('rows',[])]","for r in d.get('win',{}).get('rows',[])]+[d.get('night',{}).get('source')]"),(" return out\nclass Site",""" if out.get('night',{}).get('source'):
  s=out['night']['source']
  out['night']['source']='/source/'+str(len(resources(d))-1)+'/'+hashlib.sha256(s.encode()).hexdigest()[:16]
 return out
class Site""")])
patch(W/'view.htm',[("function milestones(){","""function nightly(){
 const n=d.night
 if(!n?.day)return ''
 const labels={pass:'通过',issues:'有问题',partial:'部分完成',blocked:'阻塞',missing:'未收到',running:'执行中',scheduled:'待执行',hold:'等本人意见',clear:'无待修',patch:'补丁待复验',ready:'就绪'}
 const row=(n.rows||[]).map(r=>'<p style="overflow-wrap:anywhere"><b>'+esc(r.name)+' · '+esc(labels[r.status]||'待核实')+'</b>　'+esc(r.summary)+'</p>').join('')
 return '<details class="summaryLine" id="nightly"><summary>X3 夜间验收　'+esc(n.day)+'　'+esc(n.title||(n.weekly?'周五整包':'日验'))+'　'+esc((n.rows||[]).map(r=>r.name+' '+(labels[r.status]||'待查')).join(' · '))+'</summary>'+row+'<p>DF '+esc(n.sha)+'　本人通知 '+esc(n.delivery)+'　'+link(n.source,'查看报告')+'</p></details>'
}
function milestones(){"""),("h=(page===0?milestones():''","h=(page===0?nightly()+milestones():''")])
p=Path.home()/'.claude/scripts/open_festival_report.ps1'
patch(p,[("[string[]]$Prefix = @('X3', 'X2', 'P2')","[string[]]$Prefix = @('X3', 'X2', 'P2'), [switch]$DryRun"),("foreach ($p in $Prefix)", "$failed = $false\nforeach ($p in $Prefix)"),("-ErrorAction SilentlyContinue |","-ErrorAction Stop |"),("            Start-Process $f.FullName","            if ($DryRun) { Write-Output $f.Name; continue }\n            Start-Process -FilePath $f.FullName -ErrorAction Stop"),("            Add-Content -Path $logFile -Value \"[$stamp] $p 无","            if ($DryRun) { continue }\n            Add-Content -Path $logFile -Value \"[$stamp] $p 无"),("    } catch {\n","    } catch {\n        $failed = $true\n        if ($DryRun) { continue }\n"),("    }\n}\n","    }\n}\nif ($failed) { exit 1 }\nexit 0\n")],True)

