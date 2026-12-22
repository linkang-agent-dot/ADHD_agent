"""Update labels in existing forms without recreating IDs or losing historical mappings."""
from copy import deepcopy
import sys
from google_forms import api,STATE,REASONS,PREFS,save
from survey_locales import LOCALES
from survey_window import load
import json

def sync():
    state=json.loads(STATE.read_text(encoding='utf-8'));window=load()
    for code,entry in state.items():
        copy=LOCALES[code]
        pref=dict(zip(PREFS,['A · '+copy['aTitle'],'B · '+copy['bTitle'],*[copy[k] for k in PREFS[2:]]]))
        reasons={k:copy['r_'+k] for k in REASONS}
        entry.setdefault('preference_aliases',{}).update({v:k for k,v in entry['preference_values'].items()})
        entry.setdefault('reason_aliases',{}).update({v:k for k,v in entry['reason_values'].items()});save(state)
        form=api(['forms'],'get',{'formId':entry['formId']});requests=[]
        for index,key,values in [(0,'preference',list(pref.values())),(1,'reason1',list(reasons.values())),(2,'reason2',list(reasons.values()))]:
            item=deepcopy(form['items'][index]);question=item['questionItem']['question'];assert question['questionId']==entry['questions'][key]
            question['choiceQuestion']['options']=[{'value':v} for v in values]
            requests.append({'updateItem':{'item':item,'location':{'index':index},'updateMask':'questionItem.question.choiceQuestion.options'}})
        updated=api(['forms'],'batchUpdate',{'formId':entry['formId']},{'includeFormInResponse':True,'requests':requests})['form']
        for index,values in [(0,list(pref.values())),(1,list(reasons.values())),(2,list(reasons.values()))]:assert [v['value'] for v in updated['items'][index]['questionItem']['question']['choiceQuestion']['options']]==values
        entry.update({'preference_values':pref,'reason_values':reasons,'window':window,'concept_revision':window['concept_revision']});save(state);print(code+' labels synchronized',flush=True)

if __name__=='__main__':sys.stdout.reconfigure(encoding='utf-8');sync()
