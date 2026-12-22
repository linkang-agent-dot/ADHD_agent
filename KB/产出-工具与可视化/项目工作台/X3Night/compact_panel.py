from pathlib import Path
p=Path('night.py')
s=p.read_text('utf8')
a=s.index("  if k in fixed.NAMES and v.get('checks'):")
b=s.index('  if k==',a)
s=s[:a]+'''  if k in fixed.NAMES and v.get('checks'):
   checks=v['checks']
   counts=' · '.join(str(sum(x['verdict']==t for x in checks))+' '+t for t in ['通过','不通过','未核','不适用'])
   ids='、'.join(x['item'] for x in checks if x['verdict']=='不通过')
   v['summary']=str(len(checks))+' 条 · '+counts+('。需复核 '+ids if ids else '')
   if k=='code':
    assets=get(d/'assets-check/scan.json')
    if assets.get('sha')==info.get('sha') and assets.get('sha'):
     v['summary']+='。预制体直引视频 '+str(len(assets.get('staticVideos',[])))+' 条，分包与主包归属以实包为准'
'''+s[b:]
s=s.replace('pre style="white-space:pre-wrap"','pre style="white-space:pre-wrap;overflow-wrap:anywhere"')
s=s.replace(' if gaps:body+=',' if any(r["key"] in fixed.NAMES for r in data["rows"]):body+=\'<p>不通过项需逐条复核，含偏离历史基准的预警。未核项仍缺证据。展开下方清单可查看实值与依据。</p>\'\n if gaps:body+='.replace("\\'","'").replace("\\n","\n"))
p.write_text(s,encoding='utf8')

