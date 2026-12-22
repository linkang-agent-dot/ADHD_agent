"""Submit from the public custom UI and privately verify every locale, not just translations."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import hashlib,json,re,sys,uuid
from playwright.sync_api import sync_playwright,expect
from google_forms import api
ROOT=Path(__file__).resolve().parent
URL='https://demo.tap4fun.com/tavern_legend_skin_survey/'
SAMPLES={'zh-CN':'十语种回传验收，请勿计入玩家结果。','en':'Language submission test; exclude from player results.','es':'Prueba de idioma; excluir de los resultados de jugadores.','fr':'Test de langue ; exclure des résultats des joueurs.','id':'Uji bahasa; jangan hitung sebagai jawaban pemain.','de':'Sprachtest; nicht als Spielerantwort zählen.','ko':'언어별 전송 테스트입니다. 플레이어 결과에서 제외하세요.','zh-TW':'十語種回傳驗收，請勿計入玩家結果。','ru':'Проверка языка; исключить из ответов игроков.','uk':'Перевірка мови; виключити з відповідей гравців.'}

def find_response(entry,marker,since):
    params={'formId':entry['formId'],'pageSize':500,'filter':'timestamp >= '+since}
    while True:
        page=api(['forms','responses'],'list',params)
        for row in page.get('responses',[]):
            if any(v.get('value')==marker for answer in row.get('answers',{}).values() for v in answer.get('textAnswers',{}).get('answers',[])):return row
        if not page.get('nextPageToken'):return None
        params['pageToken']=page['nextPageToken']

def main(url=URL,retry_failed=False):
    state=json.loads((ROOT/'forms-state.json').read_text(encoding='utf-8'))
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:5]
    qa=ROOT/'qa-languages'/run_id;qa.mkdir(parents=True)
    since=(datetime.now(timezone.utc)-timedelta(minutes=5)).strftime('%Y-%m-%dT%H:%M:%SZ')
    report={'run_id':run_id,'url':url,'source_sha256':hashlib.sha256((ROOT/'皮肤偏好调研_Demo.html').read_bytes()).hexdigest(),'locales':{},'passed':False}
    if retry_failed:
        old=json.loads((ROOT/'qa-languages'/'latest.json').read_text(encoding='utf-8'))
        assert old['url']==url and old['source_sha256']==report['source_sha256'],'Cannot reuse evidence for another URL/source'
        for item in old['locales'].values():
            if not item['passed']:assert item.get('error','').startswith('Page.goto:'),'Only navigation failures before submission can be retried automatically'
        report=old;run_id=old['run_id'];qa=ROOT/'qa-languages'/run_id
    def checkpoint():
        text=json.dumps(report,ensure_ascii=False,indent=2)
        (qa/'verification.json').write_text(text,encoding='utf-8')
        (ROOT/'qa-languages'/'latest.json').write_text(text,encoding='utf-8')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        for index,(code,entry) in enumerate(state.items()):
            if retry_failed and report['locales'].get(code,{}).get('passed'):continue
            context=browser.new_context(locale=code,viewport={'width':390 if index%2 else 1440,'height':1000},reduced_motion='reduce')
            page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
            marker='[QA-TAVERN-LANG-'+run_id+'-'+code+'] '+SAMPLES[code]
            preference=['a','b','equal','neither','unsure'][index%5]
            reason1=['color','part','cohesion','custom','simple','design','unclear','other'][index%8]
            reason2='custom' if reason1!='custom' else 'cohesion'
            result={'preference':preference,'reasons':[reason1,reason2],'marker':marker,'passed':False}
            try:
                page.goto(url+'?player_lang='+code,wait_until='load',timeout=60000)
                assert page.locator('html').get_attribute('lang')==code
                assert page.locator('input[name=preference]:checked').count()==0
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.locator(f'input[name=preference][value={preference}]').check()
                page.locator(f'input[name=reason][value={reason1}]').check();page.locator(f'input[name=reason][value={reason2}]').check()
                page.locator('#feedback').fill(marker);page.locator('button[type=submit]').click()
                native=page.locator('#native-receipt').element_handle().content_frame()
                native.wait_for_url(re.compile('/formResponse'),wait_until='load',timeout=30000)
                expect(native.locator('body')).to_contain_text('Tavern Legend',timeout=15000)
                assert native.get_by_role('radio').count()==0,'Provider returned a question/error form'
                receipt_text=native.locator('body').inner_text()
                stored=find_response(entry,marker,since);assert stored is not None,'No private readback for this exact submission'
                answers=stored['answers']
                expected={'preference':entry['preference_values'][preference],'feedback':marker}
                for key,value in expected.items():assert answers[entry['questions'][key]]['textAnswers']['answers'][0]['value']==value,key
                actual_reasons=[answers[entry['questions'][key]]['textAnswers']['answers'][0]['value'] for key in ['reason1','reason2']]
                assert len(actual_reasons)==2 and set(actual_reasons)=={entry['reason_values'][reason1],entry['reason_values'][reason2]},'Unordered reason content differs'
                assert not errors,errors
                shot=qa/(code+'-receipt.png');page.locator('#completion').screenshot(path=str(shot))
                result.update({'passed':True,'response_id':stored['responseId'],'submitted_at':stored['lastSubmittedTime'],'provider_confirmation':receipt_text,'screenshot':str(shot),'checks':['Localized public form','Actual anonymous submission','Visible native receipt','Private four-field readback','No JavaScript errors']})
            except Exception as error:
                result['error']=str(error)[:1600]
                page.screenshot(path=str(qa/(code+'-failure.png')),full_page=True)
            finally:
                report['locales'][code]=result;checkpoint();context.close()
            print(code+': '+('PASS' if result['passed'] else 'FAIL '+result['error'][:100]),flush=True)
        browser.close()
    report['passed']=len(report['locales'])==10 and all(row['passed'] for row in report['locales'].values());checkpoint()
    print(json.dumps({'passed':report['passed'],'tested':len(report['locales']),'report':str(qa/'verification.json')},ensure_ascii=False))
    if not report['passed']:raise SystemExit(1)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');main(sys.argv[1] if len(sys.argv)>1 else URL,'--retry-failed' in sys.argv)
