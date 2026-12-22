from prestige_runtime_20261120 import ROOT,call
import time,json
qa=json.loads((ROOT/'new-qa.json').read_text(encoding='utf-8'))['uid']
def execute(file,name):
    r=call((ROOT/file).read_text(encoding='utf-8').replace('32819',str(qa)),name)
    assert r.get('ok') and r['result'].get('success'),r
    value=r['result']['data']['result'];assert not value.startswith('BLOCK'),value
    return value
execute('next-normal-page.cs','native-next-r2-page2');time.sleep(1)
execute('next-normal-page.cs','native-next-r2-page3');time.sleep(1)
print(execute('inspect-combined-page.cs','original-page3-r2-binding-state'))
