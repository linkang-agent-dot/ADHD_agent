"""Prove the production deadline action closes an isolated QA form and rejects late POST."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,sys,re
from playwright.sync_api import sync_playwright,expect
from google_forms import api
from close_survey import close
ROOT=Path(__file__).resolve().parent;QA=ROOT/'qa-window';QA.mkdir(exist_ok=True)

def main():
    record=QA/'expiry-form.json'
    if record.exists():form=json.loads(record.read_text(encoding='utf-8'))
    else:
        matches=api(['files'],'list',{'q':"trashed = false and mimeType = 'application/vnd.google-apps.form' and name = 'QA expiry verification' and 'me' in owners and createdTime > '2026-11-09T03:30:00'",'fields':'files(id,name)','pageSize':100},service='drive').get('files',[])
        assert len(matches)<=1,'Multiple QA forms need reconciliation'
        form=api(['forms'],'get',{'formId':matches[0]['id']}) if matches else api(['forms'],'create',{'unpublished':True},{'info':{'title':'[QA-TAVERN] Expiry closure test','documentTitle':'QA expiry verification'}})
        record.write_text(json.dumps(form,indent=2),encoding='utf-8')
    detail=api(['forms'],'get',{'formId':form['formId']})
    if not detail.get('items'):
        detail=api(['forms'],'batchUpdate',{'formId':form['formId']},{'includeFormInResponse':True,'requests':[{'createItem':{'item':{'title':'QA choice','questionItem':{'question':{'required':True,'choiceQuestion':{'type':'RADIO','options':[{'value':'QA only'}]}}}},'location':{'index':0}}}]})['form']
    api(['forms'],'setPublishSettings',{'formId':form['formId']},{'publishSettings':{'publishState':{'isPublished':True,'isAcceptingResponses':True}},'updateMask':'publishState'})
    permissions=api(['permissions'],'list',{'fileId':form['formId'],'includePermissionsForView':'published','fields':'permissions(type,role,view)'},service='drive')['permissions']
    if not any(x.get('type')=='anyone' and x.get('view')=='published' for x in permissions):api(['permissions'],'create',{'fileId':form['formId']},{'type':'anyone','role':'reader','view':'published','allowFileDiscovery':False},service='drive')
    now=datetime.now(timezone.utc)
    window=QA/'expired-window.json';window.write_text(json.dumps({'opens_at':(now-timedelta(days=6)).isoformat(),'closes_at':(now-timedelta(minutes=1)).isoformat()}),encoding='utf-8')
    state=QA/'close-state.json';state.write_text(json.dumps({'qa':{'formId':form['formId'],'status':'published'}}),encoding='utf-8')
    result=close(window,state,QA/'closed-backend.json');assert result['status']=='closed'
    qid=detail['items'][0]['questionItem']['question']['questionId']
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True);q=b.new_page();q.goto(form['responderUri']+'?hl=en',wait_until='load');expect(q.get_by_text(re.compile('no longer accepting responses'))).to_be_visible(timeout=15000)
        with q.expect_response(lambda response:response.request.method=='POST' and '/formResponse' in response.url) as posted:
            q.evaluate('data=>{const f=document.createElement("form");f.method="POST";f.action=data.action;const input=document.createElement("input");input.name=data.key;input.value="QA only";f.appendChild(input);document.body.appendChild(f);f.submit()}',{'action':form['responderUri'].replace('/viewform','/formResponse')+'?hl=en','key':'entry.'+str(int(qid,16))})
        assert posted.value.status in [200,302,303]
        q.wait_for_url(re.compile('/closedform'),wait_until='load');expect(q.get_by_text(re.compile('no longer accepting responses'))).to_be_visible();q.screenshot(path=str(QA/'backend-closed.png'));b.close()
    assert not api(['forms','responses'],'list',{'formId':form['formId']}).get('responses',[])
    report={'passed':True,'qa_form_id':form['formId'],'checks':['Same close action set provider accepting=false','Anonymous late POST rejected by provider','No late response stored','Production forms untouched by this isolated test']};(QA/'backend-verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))

if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8');main()
