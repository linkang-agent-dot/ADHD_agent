"""Create/publish localized surveys and privately read normalized responses via gws.
Usage: python google_forms.py setup [locale] | read
State checkpoints prevent duplicate forms. No credentials are stored here.
"""
from pathlib import Path
import json,subprocess,sys
from survey_locales import LOCALES
from survey_runtime import LIVE_COPY
from google_forms_copy import FORM_COPY
ROOT=Path(__file__).resolve().parent
ENTRY=Path.home()/'AppData/Roaming/npm/node_modules/@googleworkspace/cli/run-gws.js'
STATE=ROOT/'forms-state.json'
REASONS=['color','part','cohesion','custom','simple','design','unclear','other']
PREFS=['a','b','equal','neither','unsure']

def api(resource,method,params=None,body=None,service='forms'):
    args=['node',str(ENTRY),service,*resource,method]
    if params:args+=['--params',json.dumps(params,ensure_ascii=False)]
    if body is not None:args+=['--json',json.dumps(body,ensure_ascii=False)]
    result=subprocess.run(args,capture_output=True,timeout=90,creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
    output=result.stdout.decode('utf-8',errors='replace')
    if result.returncode:raise RuntimeError(output[:1800]+result.stderr.decode('utf-8',errors='replace')[:500])
    data=json.loads(output)
    if 'error' in data:raise RuntimeError(json.dumps(data['error'],ensure_ascii=False))
    return data

def save(state):STATE.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')

def setup(only=None):
    state=json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
    for code,copy in LOCALES.items():
        if only and code!=only:continue
        words=FORM_COPY[code]
        if code not in state:
            form=api(['forms'],'create',{'unpublished':True},{'info':{'title':'Tavern Legend · '+LIVE_COPY[code]['tag'],'documentTitle':'Tavern Legend Skin Survey · '+code}})
            state[code]={'formId':form['formId'],'responderUri':form['responderUri'],'status':'created_unpublished'};save(state)
        entry=state[code];form=api(['forms'],'get',{'formId':entry['formId']})
        pref_values=['A · '+copy['aTitle'],'B · '+copy['bTitle'],*[copy[k] for k in PREFS[2:]]]
        reason_values=[copy['r_'+key] for key in REASONS]
        specs=[('preference',copy['qPreference'],True,'RADIO',pref_values),('reason1',words['reasonFirst'],True,'DROP_DOWN',reason_values),('reason2',words['reasonSecond'],False,'DROP_DOWN',reason_values),('feedback',copy['qFeedback'],False,None,None)]
        if not form.get('items'):
            requests=[{'updateFormInfo':{'info':{'description':words['formDescription']},'updateMask':'description'}},{'updateSettings':{'settings':{'emailCollectionType':'DO_NOT_COLLECT'},'updateMask':'emailCollectionType'}}]
            for n,(key,title,required,kind,values) in enumerate(specs):
                question={'questionId':f'{10000001+n:08x}','required':required}
                question.update({'choiceQuestion':{'type':kind,'options':[{'value':v} for v in values],'shuffle':False}} if kind else {'textQuestion':{'paragraph':True}})
                item={'itemId':f'{20000001+n:08x}','title':title,'questionItem':{'question':question}}
                requests.append({'createItem':{'item':item,'location':{'index':n}}})
            form=api(['forms'],'batchUpdate',{'formId':entry['formId']},{'includeFormInResponse':True,'requests':requests})['form']
        assert len(form['items'])==4,(code,'unexpected form shape')
        entry['questions']={spec[0]:form['items'][n]['questionItem']['question']['questionId'] for n,spec in enumerate(specs)}
        entry['preference_values']=dict(zip(PREFS,pref_values));entry['reason_values']=dict(zip(REASONS,reason_values))
        from survey_window import PATH as WINDOW_PATH,load,expired
        accepting=not (WINDOW_PATH.exists() and expired(load()))
        published=api(['forms'],'setPublishSettings',{'formId':entry['formId']},{'publishSettings':{'publishState':{'isPublished':True,'isAcceptingResponses':accepting}},'updateMask':'publishState'})
        assert bool(published['publishSettings']['publishState'].get('isAcceptingResponses'))==accepting
        permissions=api(['permissions'],'list',{'fileId':entry['formId'],'includePermissionsForView':'published','fields':'permissions(id,type,role,view)'},service='drive')['permissions']
        if not any(p.get('type')=='anyone' and p.get('view')=='published' and p.get('role')=='reader' for p in permissions):
            api(['permissions'],'create',{'fileId':entry['formId'],'fields':'id,type,role,view'},{'type':'anyone','role':'reader','view':'published','allowFileDiscovery':False},service='drive')
        entry['anonymous_responders']=True
        entry['status']='published' if accepting else 'closed';save(state);print(code+' '+entry['status'],flush=True)

def read_all():
    state=json.loads(STATE.read_text(encoding='utf-8'));rows=[]
    for code,entry in state.items():
        if entry['status'] not in ['published','closed']:continue
        params={'formId':entry['formId'],'pageSize':500}
        while True:
            page=api(['forms','responses'],'list',params)
            for response in page.get('responses',[]):
                answers=response.get('answers',{})
                def value(key):
                    values=answers.get(entry['questions'][key],{}).get('textAnswers',{}).get('answers',[])
                    return values[0]['value'] if values else ''
                pref_lookup={**entry.get('preference_aliases',{}),**{v:k for k,v in entry['preference_values'].items()}};reason_lookup={**entry.get('reason_aliases',{}),**{v:k for k,v in entry['reason_values'].items()}}
                feedback=value('feedback');reasons=list(dict.fromkeys(reason_lookup[v] for v in [value('reason1'),value('reason2')] if v in reason_lookup))
                from survey_window import PATH as WINDOW_PATH,load,eligible
                within=eligible(load(),response['lastSubmittedTime']) if WINDOW_PATH.exists() else True
                rows.append({'responseId':response['responseId'],'language':code,'preference':pref_lookup.get(value('preference'),'unknown'),'reasons':reasons,'feedback':feedback,'submittedAt':response['lastSubmittedTime'],'isTest':feedback.startswith('[QA-TAVERN-'),'withinWindow':within,'conceptVersion':'swappable_pieces_top_example_v2' if within else 'outside_current_window'})
            if not page.get('nextPageToken'):break
            params['pageToken']=page['nextPageToken']
    path=ROOT/'survey-responses.json';path.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    real=[r for r in rows if not r['isTest'] and r['withinWindow']]
    print(json.dumps({'total':len(rows),'test':len(rows)-len(real),'real':len(real),'preferences':{k:sum(r['preference']==k for r in real) for k in PREFS},'saved':str(path)},ensure_ascii=False))
    return rows

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1]=='setup':setup(sys.argv[2] if len(sys.argv)>2 else None)
    elif sys.argv[1]=='read':read_all()
    else:raise SystemExit('Use setup [locale] or read')
