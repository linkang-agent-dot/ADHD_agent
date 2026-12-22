from pathlib import Path as P
q=P('finaltimeqa.py').read_text(encoding='utf8').replace('timing-evidence','mar-evidence')
q=q[:q.index(' def check():')]+"""
 t.wait_for_function('["hero","faces","avatar","ear","heart","emoji"].every(i=>$(i).naturalWidth>0)')
 snap('玛琳娜球场')
 c('#skin [data-i="1"]');snap('玛琳娜试穿');c('#claim')
 c('#switch');t.wait_for_timeout(450);snap('准备挥棒');t.wait_for_selector('.cine');snap('击球飞行');c('#hit');c('dialog .go');assert t.evaluate('total()===0&&first()')
 for i in range(1,12):
  c('#hit')
  if i==1:snap('玛琳娜首购')
  c('#confirm')
  if i==1:t.wait_for_selector('.result');snap('玛琳娜结算')
  else:t.evaluate('()=>{if(spin)animateSpin(spin.start+900);if(shot)result()}')
  if i==10:assert t.evaluate('historyLog.at(-1).guaranteed')
  c('.result .go')
  if i in [3,5,8,11]:
   snap('累计'+str(i)+'棒');c('#claim');assert '已领取' in t.inner_text('.skinpanel');c('#claim')
 t.reload();assert t.evaluate('claimed.length===4&&total()===11&&historyLog[0].paid===4.99&&historyLog[10].paid===9.99')
 t.set_viewport_size({'width':360,'height':680});snap('小屏全领');c('#prizes');snap('玛琳娜记录');c('#close');c('#help');snap('玛琳娜说明');c('.settings');c('#clear');assert t.evaluate('first()&&!claimed.length')
"""+q[q.index(" P('mar-evidence.json').write_text"):q.index(" t.set_viewport_size({'width':850")]
P('marqa.py').write_text(q,encoding='utf8')

