"""One-off deadline action: stop receiving, preserve all existing answers and IDs."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,json,sys
from google_forms import api
from survey_window import expired,load

def close(window_path,state_path,log_path):
    window=load(window_path);state_path=Path(state_path);log_path=Path(log_path)
    result={'checked_at':datetime.now(timezone.utc).isoformat(),'closes_at':window['closes_at'],'status':'not_due','forms':{}}
    if expired(window):
        state=json.loads(state_path.read_text(encoding='utf-8'));result['status']='closed'
        for code,entry in state.items():
            try:
                api(['forms'],'setPublishSettings',{'formId':entry['formId']},{'publishSettings':{'publishState':{'isPublished':True,'isAcceptingResponses':False}},'updateMask':'publishState'})
                form=api(['forms'],'get',{'formId':entry['formId']});assert not form['publishSettings']['publishState'].get('isAcceptingResponses',False)
                entry['status']='closed';result['forms'][code]={'form_id':entry['formId'],'accepting_responses':False}
            except Exception as error:
                result['status']='retry_required';result['forms'][code]={'error':str(error)[:1400]}
            state_path.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    log_path.parent.mkdir(parents=True,exist_ok=True);log_path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--window',required=True);parser.add_argument('--state',required=True);parser.add_argument('--log',required=True);args=parser.parse_args()
    result=close(args.window,args.state,args.log)
    if sys.stdout is not None:sys.stdout.reconfigure(encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
    if result['status']=='retry_required':raise SystemExit(1)
