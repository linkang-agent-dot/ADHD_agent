const nativeFormConfig=__CUSTOM_FORM_CONFIG__;
let pendingRequest=null;
$('#survey').addEventListener('input',()=>{
 const n=$$('input[name="reason"]:checked').length;
 const corrected=(errorKey==='errorPreference'&&$('input[name="preference"]:checked'))||(errorKey==='errorReasons'&&n>=1&&n<=2);
 if(corrected){errorKey=null;$('#form-error').hidden=true;}
});
$('#survey').addEventListener('submit',event=>{
 event.preventDefault();
 const pref=$('input[name="preference"]:checked'),reasons=$$('input[name="reason"]:checked').map(i=>i.value);
 if(!pref)return formError('errorPreference','input[name="preference"]');
 if(reasons.length<1||reasons.length>2)return formError('errorReasons','input[name="reason"]');
 const config=nativeFormConfig[locale];
 const snapshot={preference:pref.value,reasons,feedback:$('#feedback').value.trim(),language:locale};
 // This is a draft/record of the player's choices, not an invented server receipt.
 answer={version:5,demo:false,status:'confirmation_pending',submittedToServer:null,...snapshot,savedAt:new Date().toISOString()};
 try{localStorage.setItem(storageKey,JSON.stringify(answer));storageWorked=true;}catch{storageWorked=false;}
 const old=$('#native-receipt'),frame=old.cloneNode(false);
 frame.title=t('receiptTitle');old.replaceWith(frame); // Never show a stale receipt for a new attempt.
 $('#native-sender')?.remove();
 const form=document.createElement('form');form.id='native-sender';form.method='POST';form.target=frame.name;form.hidden=true;
 const action=new URL(config.action);action.searchParams.set('hl',locale);action.searchParams.set('embedded','true');form.action=action.href;
 const fields={fvv:'1',pageHistory:'0',[config.entries.preference]:config.preferences[snapshot.preference],[config.entries.reason1]:config.reasons[reasons[0]],[config.entries.feedback]:snapshot.feedback};
 if(reasons[1])fields[config.entries.reason2]=config.reasons[reasons[1]];
 for(const [name,value] of Object.entries(fields)){const input=document.createElement('input');input.type='hidden';input.name=name;input.value=value;form.appendChild(input);}
 document.body.appendChild(form);
 errorKey=null;$('#form-error').hidden=true;renderSummary();$('#survey').hidden=true;$('#completion').hidden=false;
 form.submit();
 // Google renders its real success or error page in the frame. Load != success.
 $('#completion').focus({preventScroll:true});$('#completion').scrollIntoView({block:'start'});
});
