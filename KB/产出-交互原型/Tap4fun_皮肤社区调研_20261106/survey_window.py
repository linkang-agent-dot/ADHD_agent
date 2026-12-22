"""Explicit five-day window. Creation is one-off; rebuilding never extends it."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import json,sys
ROOT=Path(__file__).resolve().parent
PATH=ROOT/'survey-window.json'
KEYS=['windowHeading','windowActive','windowClosed','closedTitle','closedText']
ROWS={
'zh-CN':['限时调研 · 5 天','截止时间：{date}','截止时间：{date} · 已结束','本次调研已结束','感谢关注，提交入口已关闭。已收到的回答会保留用于汇总。'],
'en':['Five-day survey','Closes: {date}','Closed: {date}','This survey has ended','Thank you for your interest. Submissions are closed; recorded answers are kept for analysis.'],
'es':['Encuesta de 5 días','Cierre: {date}','Cerrada: {date}','Esta encuesta ha finalizado','Gracias por tu interés. El envío está cerrado y las respuestas recibidas se conservan para el análisis.'],
'fr':['Enquête de 5 jours','Clôture : {date}','Clôturée : {date}','Cette enquête est terminée','Merci de votre intérêt. Les envois sont clos ; les réponses reçues sont conservées pour l’analyse.'],
'id':['Survei 5 hari','Berakhir: {date}','Ditutup: {date}','Survei ini telah berakhir','Terima kasih atas minatmu. Pengiriman ditutup; jawaban yang diterima disimpan untuk analisis.'],
'de':['Umfrage über 5 Tage','Endet: {date}','Beendet: {date}','Diese Umfrage ist beendet','Danke für dein Interesse. Die Abgabe ist geschlossen; eingegangene Antworten bleiben für die Auswertung erhalten.'],
'ko':['5일간 진행되는 설문','마감: {date}','종료: {date}','설문이 종료되었습니다','관심 가져 주셔서 감사합니다. 제출이 마감되었으며 접수된 응답은 분석을 위해 보관됩니다.'],
'zh-TW':['限時調查 · 5 天','截止時間：{date}','截止時間：{date} · 已結束','本次調查已結束','感謝關注，提交入口已關閉。已收到的回答會保留用於彙整。'],
'ru':['Опрос на 5 дней','До: {date}','Завершён: {date}','Опрос завершён','Спасибо за интерес. Приём ответов закрыт; полученные ответы сохранены для анализа.'],
'uk':['Опитування на 5 днів','До: {date}','Завершено: {date}','Опитування завершено','Дякуємо за інтерес. Приймання відповідей закрито; отримані відповіді збережено для аналізу.']}
WINDOW_COPY={code:dict(zip(KEYS,row)) for code,row in ROWS.items()}

def load(path=PATH):return json.loads(Path(path).read_text(encoding='utf-8'))
def timestamp(value):return datetime.fromisoformat(value.replace('Z','+00:00'))
def expired(window,now=None):return (now or datetime.now(timezone.utc))>=timestamp(window['closes_at'])
def eligible(window,submitted):return timestamp(window['opens_at'])<=timestamp(submitted)<timestamp(window['closes_at'])

def augment(body,script,locales,css):
    window=load()
    banner='<aside class="window-banner" aria-live="polite"><strong data-t="windowHeading"></strong><span id="window-dates"></span></aside>'
    closed='<section id="survey-expired" class="expired-panel" hidden><h2 data-t="closedTitle"></h2><p data-t="closedText"></p></section>'
    body=body.replace('<section aria-labelledby="compare-title">',banner+'<section aria-labelledby="compare-title">',1).replace('<form id="survey"',closed+'<form id="survey"',1)
    runtime=(ROOT/'survey_window.js').read_text(encoding='utf-8').replace('__SURVEY_WINDOW__',json.dumps(window,separators=(',',':')))
    locales={code:{**copy,**WINDOW_COPY[code]} for code,copy in locales.items()}
    css+='\n.window-banner{border:1px solid #a1844c88;background:#1c2433cc;padding:16px 20px;margin:0 0 28px;display:flex;gap:12px 24px;justify-content:space-between;flex-wrap:wrap;font-size:15px;line-height:1.7;color:#d8c49d}.expired-panel{border:1px solid #9a7d44;background:#141d2b;margin:30px auto;padding:32px;max-width:950px;text-align:center}.expired-panel[hidden]{display:none}.expired-panel h2{color:#e9cf98;font-size:25px}.expired-panel p{font-size:16px;line-height:1.8;color:#c4b8a2}@media(max-width:760px){.window-banner{padding:14px 16px;display:block}.window-banner span{display:block;margin-top:6px}.expired-panel{padding:24px 17px}}'
    return body,script+'\n'+runtime,locales,css

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if not PATH.exists():
        start=datetime.now(timezone.utc).replace(second=0,microsecond=0)
        PATH.write_text(json.dumps({'opens_at':start.isoformat(),'closes_at':(start+timedelta(days=5)).isoformat(),'duration_days':5,'concept_revision':'swappable_pieces_top_example_v2'},indent=2),encoding='utf-8')
    print(json.dumps(load(),ensure_ascii=False))
