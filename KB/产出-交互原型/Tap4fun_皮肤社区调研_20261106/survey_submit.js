const collectorOrigin='__COLLECTOR_ORIGIN__';
const serverSurveyId='tavern-legend-skin-20261106';
const respondentStorageKey='tavern-legend-survey-respondent';
let submitting=false,pendingRequest=null,respondentCapability=null;
function respondentIdentity(){
 if(respondentCapability)return respondentCapability;
 try{const saved=localStorage.getItem(respondentStorageKey);if(/^[0-9a-f]{64}$/.test(saved||''))respondentCapability=saved;}catch{}
 if(!respondentCapability){const bytes=crypto.getRandomValues(new Uint8Array(32));respondentCapability=[...bytes].map(v=>v.toString(16).padStart(2,'0')).join('');try{localStorage.setItem(respondentStorageKey,respondentCapability);}catch{}}
 return respondentCapability;
}
function cacheAnswer(value){try{localStorage.setItem(storageKey,JSON.stringify(value));storageWorked=true;}catch{storageWorked=false;}}
async function sendAnswer(snapshot,requestId){
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),25000);
 const headers={Authorization:'Bearer '+respondentIdentity()};
 async function checked(response){let value;try{value=await response.json();}catch{}if(!response.ok||value?.ok===false){const error=new Error('submission_failed');error.status=response.status;throw error;}return value;}
 try{
  const challenge=await checked(await fetch(collectorOrigin+'/api/survey/challenge',{headers,mode:'cors',credentials:'omit',signal:controller.signal}));
  if(challenge?.surveyId!==serverSurveyId||typeof challenge.nonce!=='string')throw new Error('invalid_challenge');
  const receipt=await checked(await fetch(collectorOrigin+'/api/survey/responses',{method:'POST',headers:{...headers,'Content-Type':'application/json'},mode:'cors',credentials:'omit',signal:controller.signal,body:JSON.stringify({requestId,nonce:challenge.nonce,preference:snapshot.preference,reasons:snapshot.reasons,feedback:snapshot.feedback,language:snapshot.language,website:''})}));
  if(receipt?.ok!==true||receipt.surveyId!==serverSurveyId||receipt.requestId!==requestId||typeof receipt.responseId!=='string'||!Number.isFinite(Date.parse(receipt.submittedAt)))throw new Error('invalid_receipt');
  return receipt;
 }finally{clearTimeout(timer);}
}
$('#survey').addEventListener('submit',async event=>{
 event.preventDefault();if(submitting)return;
 const pref=$('input[name="preference"]:checked'),reasons=$$('input[name="reason"]:checked').map(i=>i.value);
 if(!pref)return formError('errorPreference','input[name="preference"]');
 if(reasons.length<1||reasons.length>2)return formError('errorReasons','input[name="reason"]');
 const snapshot={preference:pref.value,reasons,feedback:$('#feedback').value.trim(),language:locale};
 const signature=JSON.stringify(snapshot);
 if(!pendingRequest||pendingRequest.signature!==signature)pendingRequest={id:crypto.randomUUID(),signature};
 const requestId=pendingRequest.id;
 cacheAnswer({version:5,status:'draft',...snapshot,requestId});
 submitting=true;errorKey=null;$('#form-error').hidden=true;
 const controls=$$('#survey input,#survey textarea,#survey button[type="submit"],#locale');
 const oldDisabled=controls.map(el=>el.disabled);controls.forEach(el=>el.disabled=true);
 const buttonLabel=$('#survey button[type="submit"] [data-t="save"]');buttonLabel.textContent=t('sending');
 let succeeded=false;
 try{
  const receipt=await sendAnswer(snapshot,requestId);
  answer={version:5,demo:false,status:'submitted',submittedToServer:true,concept:'coordinated_palette_vs_top_swap',...snapshot,requestId,responseId:receipt.responseId,submittedAt:receipt.submittedAt,savedAt:receipt.submittedAt};
  cacheAnswer(answer);pendingRequest=null;renderSummary();$('#survey').hidden=true;$('#completion').hidden=false;succeeded=true;
 }catch(error){formError(error.status===429?'rateLimited':'submitFailed','#feedback');}
 finally{submitting=false;controls.forEach((el,i)=>el.disabled=oldDisabled[i]);updateReasons();buttonLabel.textContent=t('save');}
 if(succeeded){$('#completion').focus({preventScroll:true});$('#completion').scrollIntoView({block:'start'});}else{$('#feedback').focus({preventScroll:true});$('#form-error').scrollIntoView({block:'center'});}
});
