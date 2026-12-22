# -*- coding: utf-8 -*-
"""AICS 工单统一回复（万圣勋章回收扣钻）。接口 = iGame 前端「客服回复玩家」：POST /ark/ticket-chat/reply/player
body = {messageType:"CHAT_MESSAGE", id:<uuid去横杠>, content:<HTML>, resolved:false, ticketId}（10-27 从 igame 前端 index.js 的 customer_chat_info/sendNotice 反查）。
用法：python aics_reply.py <ticketId> <语言码> [--send]   缺省只打印；--send 才发；发后回读该单最后一条客服消息核对。
统一话术（用户 10-27）：按 100 钻回收有误，正确为 25 钻；问题已修复，多返还部分已扣回。
"""
import json, ssl, sys, uuid, urllib.request, pathlib

MSG = {
 'en': "<p>Dear Tavern Owner,</p><p>Thank you for your patience. After the Halloween Treasure Market ended, unused Commemorative Medals were recycled at an incorrect rate of 100 Diamonds each; the correct rate is 25 Diamonds each. The issue has been fixed, and the excess Diamonds have been recovered, so you keep 25 Diamonds for each Medal.</p><p>We sincerely apologize for the inconvenience and thank you for your understanding.</p>",
 'ru': "<p>Уважаемый владелец таверны!</p><p>Спасибо за терпение. После окончания Хэллоуинского рынка сокровищ неиспользованные Памятные медали были переработаны по ошибочному курсу — 100 алмазов за медаль вместо правильных 25 алмазов. Ошибка исправлена, излишне начисленные алмазы списаны, за каждую медаль у вас остаётся 25 алмазов.</p><p>Приносим искренние извинения за неудобства и благодарим за понимание.</p>",
 'pl': "<p>Drogi Karczmarzu,</p><p>Dziękujemy za cierpliwość. Po zakończeniu Halloweenowego Targu Skarbów niewykorzystane Medale Pamiątkowe zostały poddane recyklingowi po błędnym kursie 100 Diamentów za Medal zamiast prawidłowych 25 Diamentów. Błąd został naprawiony, a nadwyżka Diamentów została odebrana — za każdy Medal zachowujesz 25 Diamentów.</p><p>Przepraszamy za niedogodności i dziękujemy za wyrozumiałość.</p>",
 'it': "<p>Caro Taverniere,</p><p>Grazie per la pazienza. Al termine del Mercato del Tesoro di Halloween, le Medaglie Commemorative non utilizzate sono state riciclate a un tasso errato di 100 Diamanti ciascuna invece dei corretti 25 Diamanti. Il problema è stato risolto e i Diamanti in eccesso sono stati recuperati: per ogni Medaglia ti restano 25 Diamanti.</p><p>Ci scusiamo sinceramente per il disagio e ti ringraziamo per la comprensione.</p>",
 'fr': "<p>Cher Tavernier,</p><p>Merci pour votre patience. À la fin du Marché au Trésor d'Halloween, les Médailles commémoratives non utilisées ont été recyclées à un taux erroné de 100 Diamants chacune au lieu des 25 Diamants prévus. Le problème a été corrigé et les Diamants en trop ont été récupérés : vous conservez 25 Diamants par Médaille.</p><p>Nous vous prions de nous excuser pour la gêne occasionnée et vous remercions de votre compréhension.</p>",
 'zh': "<p>親愛的酒館主人：</p><p>感謝您的耐心等待。萬聖珍寶集市結束後，未使用的紀念勳章在回收時誤按每枚100鑽石返還，正確應為每枚25鑽石。該問題已修復，多返還的部分已扣回，每枚勳章您最終保留25鑽石。</p><p>給您帶來的不便深表歉意，感謝您的理解與支持！</p>",
}

auth = json.loads((pathlib.Path.home() / ".igame-auth.json").read_text(encoding="utf-8")); UI = "https://igame.tap4fun.com"
H = {"accept": "*/*", "authorization": "Bearer " + auth["token"], "clientid": auth.get("clientId") or auth.get("clientid"),
     "gameid": auth.get("gameId", "1090"), "regionid": auth.get("regionId", "201"), "origin": UI, "referer": UI + "/", "content-type": "application/json"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
ARK = "https://webgw-cn.tap4fun.com/ark"


def reply(tid, lang, send):
    body = {"messageType": "CHAT_MESSAGE", "id": uuid.uuid4().hex, "content": MSG[lang], "resolved": False, "ticketId": tid}
    if not send:
        print('[dry]', tid, lang, MSG[lang][:80]); return None
    r = json.loads(urllib.request.urlopen(urllib.request.Request(ARK + "/ticket-chat/reply/player", data=json.dumps(body).encode(), headers=H, method="POST"), timeout=60, context=ctx).read())
    print('send', tid, lang, r.get('success'), r.get('message'))
    ms = json.loads(urllib.request.urlopen(urllib.request.Request(ARK + "/ticket-chat/ticket-message-all?ticketId=" + tid, headers={k: v for k, v in H.items() if k != 'content-type'}), timeout=60, context=ctx).read())['data']
    mine = [m for m in ms if m.get('sender') == 'CUSTOMER']
    print('  回读：最后一条客服消息', (mine[-1].get('content') or '')[:60] if mine else None, '| sendFailed', mine[-1].get('sendFailed') if mine else None)
    return r


if __name__ == '__main__':
    reply(sys.argv[1], sys.argv[2], '--send' in sys.argv)
