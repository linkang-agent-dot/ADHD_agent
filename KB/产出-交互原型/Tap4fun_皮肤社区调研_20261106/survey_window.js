const surveyWindow=__SURVEY_WINDOW__;
const surveyCloseTime=Date.parse(surveyWindow.closes_at);
function renderSurveyWindow(){
 const closed=Date.now()>=surveyCloseTime;
 const date=new Intl.DateTimeFormat(locale,{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit',timeZoneName:'short'}).format(new Date(surveyCloseTime));
 $('#window-dates').textContent=t(closed?'windowClosed':'windowActive').replace('{date}',date);
 $('#survey-expired').hidden=!closed;document.documentElement.dataset.surveyStatus=closed?'closed':'open';
 if(closed){$('#survey').hidden=true;$$('#survey input,#survey textarea,#survey button[type=submit]').forEach(el=>el.disabled=true);}
}
const setSurveyLanguage=setLanguage;
setLanguage=function(next,source='manual'){setSurveyLanguage(next,source);renderSurveyWindow();};
$('#survey').addEventListener('submit',event=>{if(Date.now()>=surveyCloseTime){event.preventDefault();event.stopImmediatePropagation();renderSurveyWindow();}},true);
document.addEventListener('visibilitychange',renderSurveyWindow);
setTimeout(renderSurveyWindow,Math.max(0,surveyCloseTime-Date.now()));
renderSurveyWindow();
