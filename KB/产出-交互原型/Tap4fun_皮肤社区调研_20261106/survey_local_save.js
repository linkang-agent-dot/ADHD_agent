// Preview fallback while the external collection service is unavailable.
let pendingRequest=null;
$('#survey').addEventListener('submit',event=>{
 event.preventDefault();
 const pref=$('input[name="preference"]:checked'),reasons=$$('input[name="reason"]:checked').map(i=>i.value);
 if(!pref)return formError('errorPreference','input[name="preference"]');
 if(reasons.length<1||reasons.length>2)return formError('errorReasons','input[name="reason"]');
 answer={version:5,demo:true,status:'local_only',submittedToServer:false,concept:'coordinated_palette_vs_top_swap',preference:pref.value,reasons,feedback:$('#feedback').value.trim(),language:locale,savedAt:new Date().toISOString()};
 try{localStorage.setItem(storageKey,JSON.stringify(answer));storageWorked=true;}catch{storageWorked=false;}
 errorKey=null;$('#form-error').hidden=true;renderSummary();$('#survey').hidden=true;$('#completion').hidden=false;
 $('#completion').focus({preventScroll:true});$('#completion').scrollIntoView({block:'start'});
});
