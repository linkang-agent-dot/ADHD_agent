# -*- coding: utf-8 -*-
"""钓鱼BP重复扣款退金砖 邮件 payload 生成（20 语言，iGame 邮件后台全部语言字段）。
通行证/金砖名取 Text 表官方译文（TXT_Pack_Name_4903131/4903130、TXT_Item_Name_1700）；
en 用 leader 下发原文；ar/ro/nl/vi/fa Text 表无官方译文，按中文原稿直译。
只生成文件，不发送。发送用 igame_mail_send.py <payload> --send。
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))

# lang: (title, body模板{P}, 至尊名, 高级名)
L = {
 "cn": ("钓鱼通行证购买补偿",
        "亲爱的指挥官，由于系统问题，您购买{P}时被重复扣款。通行证已为您解锁，重复支付的部分以金砖形式退还在附件中，给您带来不便深表歉意。",
        "钓鱼至尊通行证", "钓鱼高级通行证"),
 "en": ("Fishing Pass Purchase Compensation",
        "Dear Commander, due to a system issue, you were charged twice when purchasing the {P}. The pass has been unlocked for you, and the duplicate payment has been refunded as Gold Bricks in the attachment. We sincerely apologize for the inconvenience.",
        "Fishing Premium Pass", "Fishing Advanced Pass"),
 "zh": ("釣魚通行證購買補償",
        "親愛的指揮官，由於系統問題，您購買{P}時被重複扣款。通行證已為您解鎖，重複支付的部分以金磚形式退還在附件中，給您帶來不便深表歉意。",
        "釣魚至尊通行證", "釣魚高級通行證"),
 "fr": ("Compensation pour l'achat du Pass de Pêche",
        "Cher Commandant, en raison d'un problème système, vous avez été débité deux fois lors de l'achat du {P}. Le pass a été débloqué pour vous, et le paiement en double vous est remboursé sous forme de Lingots d'or en pièce jointe. Nous vous présentons nos sincères excuses pour la gêne occasionnée.",
        "Pass Suprême de Pêche", "Pass Avancé de Pêche"),
 "de": ("Entschädigung für den Kauf des Angel-Passes",
        "Lieber Kommandant, aufgrund eines Systemproblems wurde Ihnen beim Kauf des {P} der Betrag doppelt berechnet. Der Pass wurde für Sie freigeschaltet, und die doppelte Zahlung wird Ihnen in Form von Goldbarren im Anhang erstattet. Wir entschuldigen uns aufrichtig für die Unannehmlichkeiten.",
        "Angel-Supreme-Passes", "Angel-Premium-Passes"),
 "ru": ("Компенсация за покупку рыболовного пропуска",
        "Уважаемый командир, из-за системной ошибки при покупке {P} с вас дважды списали оплату. Пропуск для вас разблокирован, а повторно списанная сумма возвращена в виде Золотых слитков во вложении. Приносим искренние извинения за доставленные неудобства.",
        "рыболовного Высшего пропуска", "рыболовного Продвинутого пропуска"),
 "jp": ("釣りパス購入の補償",
        "親愛なる指揮官様、システムの不具合により、{P}の購入時に重複して課金されました。パスはすでに解放されており、重複してお支払いいただいた分はゴールドバーとして添付にて返還いたします。ご迷惑をおかけし、深くお詫び申し上げます。",
        "釣り極上パス", "釣り上級パス"),
 "kr": ("낚시 패스 구매 보상",
        "친애하는 지휘관님, 시스템 문제로 인해 {P} 구매 시 중복 결제되었습니다. 패스는 이미 해제되었으며, 중복 결제된 금액은 금괴로 첨부하여 환불해 드립니다. 불편을 드려 진심으로 사과드립니다.",
        "낚시 최상급 패스", "낚시 고급 패스"),
 "sp": ("Compensación por la compra del Pase de Pesca",
        "Estimado Comandante, debido a un problema del sistema, se le cobró dos veces al comprar el {P}. El pase ya ha sido desbloqueado para usted, y el pago duplicado se le reembolsa en forma de Lingotes de oro en el adjunto. Le pedimos sinceras disculpas por las molestias.",
        "Pase Supremo de Pesca", "Pase Avanzado de Pesca"),
 "id": ("Kompensasi Pembelian Tiket Memancing",
        "Komandan yang terhormat, karena masalah sistem, Anda dikenakan biaya dua kali saat membeli {P}. Tiket telah dibuka untuk Anda, dan pembayaran ganda telah dikembalikan dalam bentuk Batang Emas di lampiran. Kami mohon maaf yang sebesar-besarnya atas ketidaknyamanan ini.",
        "Tiket Tertinggi Memancing", "Tiket Lanjutan Memancing"),
 "th": ("การชดเชยการซื้อบัตรผ่านตกปลา",
        "เรียนผู้บัญชาการ เนื่องจากปัญหาของระบบ ท่านถูกเรียกเก็บเงินซ้ำเมื่อซื้อ{P} บัตรผ่านได้รับการปลดล็อกให้ท่านแล้ว และส่วนที่ชำระซ้ำได้คืนให้ในรูปแบบแท่งทองในไฟล์แนบ ขออภัยเป็นอย่างสูงในความไม่สะดวก",
        "บัตรผ่านสูงสุดตกปลา", "บัตรผ่านขั้นสูงตกปลา"),
 "ar": ("تعويض عن شراء تصريح الصيد",
        "عزيزي القائد، بسبب مشكلة في النظام، تم خصم المبلغ منك مرتين عند شراء {P}. تم فتح التصريح لك، وتمت إعادة المبلغ المدفوع مرتين على شكل سبائك ذهب في المرفقات. نعتذر بصدق عن الإزعاج.",
        "تصريح الصيد الأعلى", "تصريح الصيد المتقدم"),
 "ro": ("Compensație pentru achiziția Permisului de Pescuit",
        "Dragă Comandant, din cauza unei probleme de sistem, ați fost taxat de două ori la achiziționarea {P}. Permisul a fost deblocat pentru dumneavoastră, iar plata duplicată v-a fost rambursată sub formă de Lingouri de aur în atașament. Ne cerem sincer scuze pentru neplăcerile create.",
        "Permisului Suprem de Pescuit", "Permisului Avansat de Pescuit"),
 "nl": ("Compensatie voor aankoop van de Vispas",
        "Beste Commandant, door een systeemprobleem is er bij de aankoop van de {P} twee keer bij je afgeschreven. De pas is voor je ontgrendeld en de dubbele betaling is terugbetaald in de vorm van Goudstaven in de bijlage. Onze oprechte excuses voor het ongemak.",
        "Opperste Vispas", "Geavanceerde Vispas"),
 "tr": ("Balıkçılık Bileti Satın Alma Tazminatı",
        "Sevgili Komutan, bir sistem sorunu nedeniyle {P} satın alırken sizden iki kez ücret alındı. Bilet sizin için açıldı ve fazladan ödenen tutar ekte Altın Çubuk olarak iade edildi. Yaşattığımız rahatsızlıktan dolayı içtenlikle özür dileriz.",
        "Balıkçılık Üstün Bileti", "Balıkçılık Gelişmiş Bileti"),
 "po": ("Compensação pela compra do Passe de Pesca",
        "Caro Comandante, devido a um problema no sistema, você foi cobrado duas vezes ao comprar o {P}. O passe já foi desbloqueado para você, e o pagamento duplicado foi reembolsado em forma de Barras de Ouro no anexo. Pedimos sinceras desculpas pelo transtorno.",
        "Passe Supremo de Pesca", "Passe Avançado de Pesca"),
 "it": ("Compensazione per l'acquisto del Pass Pesca",
        "Caro Comandante, a causa di un problema di sistema, ti è stato addebitato due volte l'acquisto del {P}. Il pass è stato sbloccato per te e il pagamento duplicato ti è stato rimborsato sotto forma di Barre d'Oro in allegato. Ci scusiamo sinceramente per il disagio.",
        "Pass Supremo Pesca", "Pass Avanzato Pesca"),
 "vi": ("Bồi thường mua Thẻ Câu Cá",
        "Chỉ huy thân mến, do sự cố hệ thống, bạn đã bị trừ tiền hai lần khi mua {P}. Thẻ đã được mở khóa cho bạn, và khoản thanh toán trùng lặp đã được hoàn trả dưới dạng Thỏi Vàng trong tệp đính kèm. Chúng tôi thành thật xin lỗi vì sự bất tiện này.",
        "Thẻ Câu Cá Tối Thượng", "Thẻ Câu Cá Cao Cấp"),
 "fa": ("جبران خرید مجوز ماهیگیری",
        "فرمانده عزیز، به دلیل مشکل سیستمی، هنگام خرید {P} دو بار از شما مبلغ کسر شد. مجوز برای شما باز شده است و مبلغ پرداخت تکراری به صورت شمش طلا در پیوست بازگردانده شده است. صمیمانه بابت این ناراحتی عذرخواهی می‌کنیم.",
        "مجوز برتر ماهیگیری", "مجوز پیشرفته ماهیگیری"),
 "pls": ("Rekompensata za zakup Przepustki Wędkarskiej",
         "Drogi Dowódco, z powodu błędu systemu przy zakupie {P} pobrano od Ciebie opłatę dwukrotnie. Przepustka została dla Ciebie odblokowana, a podwójnie pobrana płatność została zwrócona w postaci Złotych Sztabek w załączniku. Szczerze przepraszamy za niedogodności.",
         "Wędkarskiej Najwyższej Przepustki", "Wędkarskiej Zaawansowanej Przepustki"),
}
assert len(L) == 20

def content(idx):
    return [{"lang": k, "title": t, "body": b.format(P=v[idx]), "collectionId": -1}
            for k, v in L.items() for t, b in [(v[0], v[1])]]

def payload(sid, uid, amt, idx, remark):
    return {"to": [{"serverId": sid, "playerId": uid,
                    "assets": [{"assetType": "PROP", "id": "1700", "amount": amt}], "extension": ""}],
            "content": content(idx), "mailCategoryId": 1, "sendType": -1, "validPeriod": 1920,
            "customParams": "", "rewardVersion": "", "remark": remark}

OUT = {
 "payload_2410187.json": payload("2520", "2410187", 1999, 2, "钓鱼BP重复扣款退金砖_2410187x1999_20261125"),
 "payload_1859440.json": payload("2110", "1859440", 999, 3, "钓鱼BP重复扣款退金砖_1859440x999_20261125"),
}
for n, p in OUT.items():
    with open(os.path.join(HERE, n), "w", encoding="utf-8") as f:
        json.dump(p, f, ensure_ascii=False, indent=2)
    print(n, p["to"][0]["playerId"], p["to"][0]["assets"], len(p["content"]), "langs")
