from pathlib import Path
p=Path('night.py');s=p.read_text(encoding='utf-8-sig')
s=s.replace("return int(any(v[r]!=True for r in PROMPTS))", """bad=any(v[r]!=True for r in PROMPTS)
 if __name__=='__main__' and not bad:
  v['channel']=all(sp.run([sys.executable,str(B/'deliver.py'),str(folder/name),'--dry-run'],capture_output=True,timeout=55,creationflags=sp.CREATE_NO_WINDOW).returncode==0 for name in ['初验.md','index.html'])
  write(folder/'probe.json',v);bad=not v['channel']
 return int(bad)""")
s=s.replace("if __name__=='__main__':sys.exit(main(sys.argv[1]))","""if __name__=='__main__':
 action=sys.argv[1];log=B/'scheduler'/action
 write(log.with_suffix('.start'),stamp())
 try:rc=main(action)
 except Exception as e:
  write(log.with_suffix('.json'),dict(ended=stamp(),code=5,error=reason(e)));sys.exit(5)
 write(log.with_suffix('.json'),dict(ended=stamp(),code=rc))
 sys.exit(rc)""")
s=s.replace("if not info:info=snapshot(d)","if not info:info=snapshot(d)")
s=s.replace("prev=next((p for p", "prev=next((p for p")
s=s.replace("write(folder/'rules.md',txt(RULE))","write(folder/'rules.md',txt(RULE))\n write(folder/'history.json',[{'day':q.name,'qa':get(q/'agy.json'),'repair':get(q/'repair.json')} for q in sorted(folder.parent.glob('20??-??-??'),reverse=True) if q.name<folder.name][:7])")
s=s.replace("当前目录数值证据和计划","当前目录 DF 文件夹（固定版本原始 TSV）、config-index.json 数值证据和计划")
s=s.replace("根据 previousReport","读取 history.json 中前七日记录，根据 previousReport")
s=s.replace("当日实际模块逐项","当日实际模块逐项")
s=s.replace("禁止重触。","禁止重触。先核对当期实际 CI 的任务、参数和权限，可读历史 x3-apk-mono 的 OTA 分发记录作线索；禁止把旧编排器的预检当作已构建。")
s=s.replace("if action=='preflight':return smoke()","if action=='preflight':return smoke()")
p.write_text(s,encoding='utf8')
p=Path('df.py');p.write_text(p.read_text(encoding='utf-8-sig').split("if __name__")[0],encoding='utf8')

