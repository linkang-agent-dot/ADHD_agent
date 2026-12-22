"""Current item-swap copy. The two examples change both color and silhouette."""
PACKS = {
'zh-CN': '''heroDesc=全新配色搭配，还是独立更换服装部件？用约 1 分钟，告诉我们你的期待。
viewConcepts=查看四款概念图 ↗
bTitle=同款皮肤，部件可换
bDesc=裙装或上装，颜色与款式都可以单独调整。
tryB=试试部件替换
sameOther=未选部件保持原样
skirt=只换裙装
top=只换上装
noteOriginalB=原版黑银套装，尚未替换部件。
noteSkirt=墨绿层叠不对称裙装；原版上衣、头饰保留。
noteTop=酒红立领泡袖上装；原版黑银长裙、头饰保留。
fairNote=新配色与换装均为 AI 辅助制作的概念示意，不代表游戏现有功能或上线承诺。方案 B 演示同套装内裙装或上装的独立替换。
bVoteSub=我更期待单独调整部件的颜色与款式
r_part=希望独立调整服装部件
placeholder=例如：喜欢白蓝银的搭配；也想用原上衣搭配墨绿裙装。
sheetTitle=夜玫瑰 · 四款概念示意''',
'en': '''heroDesc=A new color palette, or individual outfit swaps? Take about a minute to tell us what you prefer.
viewConcepts=View all four concepts ↗
bTitle=Same outfit, swappable pieces
bDesc=Change the skirt or top independently, with a new color and cut.
tryB=Try swapping a piece
sameOther=Other pieces stay the same
skirt=Skirt only
top=Top only
noteOriginalB=The original black-and-silver outfit; no pieces changed.
noteSkirt=Emerald layered asymmetric skirt; original top and headpiece stay the same.
noteTop=Burgundy high-collar, puff-sleeve top; original black-and-silver long skirt and headpiece stay the same.
fairNote=These AI-assisted palette and outfit concepts illustrate ideas, not existing features or promised releases. Option B swaps the skirt or top independently within the same outfit.
bVoteSub=I prefer changing the color and cut of individual pieces
r_part=I want to customize individual outfit pieces
placeholder=For example: I like the white, blue and silver palette; I'd also like the original top with an emerald skirt.
sheetTitle=Night Rose · Four concepts''',
'es': '''heroDesc=¿Una nueva paleta o cambiar piezas por separado? Cuéntanos tu preferencia en un minuto.
viewConcepts=Ver los cuatro conceptos ↗
bTitle=Mismo conjunto, piezas intercambiables
bDesc=Cambia la falda o la parte superior por separado, con otro color y corte.
tryB=Prueba a cambiar una pieza
sameOther=El resto no cambia
skirt=Solo la falda
top=Solo la parte superior
noteOriginalB=Conjunto original de negro y plata, sin cambiar ninguna pieza.
noteSkirt=Falda verde esmeralda asimétrica de capas; se conservan la parte superior y el tocado originales.
noteTop=Parte superior burdeos con cuello alto y mangas abullonadas; se conservan la falda larga negra y plateada y el tocado originales.
fairNote=Estos conceptos creados con ayuda de IA ilustran ideas, no funciones existentes ni lanzamientos prometidos. La opción B cambia la falda o la parte superior por separado dentro del mismo conjunto.
bVoteSub=Prefiero cambiar el color y el corte de piezas individuales
r_part=Quiero personalizar piezas individuales del conjunto
placeholder=Por ejemplo: me gusta el blanco, azul y plata; también quiero combinar la parte superior original con una falda verde esmeralda.
sheetTitle=Night Rose · Cuatro conceptos''',
'fr': '''heroDesc=Une nouvelle palette ou des pièces interchangeables ? Prenez une minute pour nous donner votre avis.
viewConcepts=Voir les quatre concepts ↗
bTitle=Même tenue, pièces interchangeables
bDesc=Changez la jupe ou le haut séparément, avec une nouvelle couleur et une nouvelle coupe.
tryB=Essayez de changer une pièce
sameOther=Le reste reste identique
skirt=Jupe uniquement
top=Haut uniquement
noteOriginalB=Tenue noire et argent d’origine, sans pièce modifiée.
noteSkirt=Jupe émeraude asymétrique à volants ; le haut et la coiffe d’origine sont conservés.
noteTop=Haut bordeaux à col montant et manches bouffantes ; la longue jupe noire et argent et la coiffe d’origine sont conservées.
fairNote=Ces concepts créés avec l’aide de l’IA illustrent des idées, pas des fonctions existantes ni des sorties promises. L’option B change séparément la jupe ou le haut de la même tenue.
bVoteSub=Je préfère changer la couleur et la coupe de certaines pièces
r_part=Je veux personnaliser chaque pièce de la tenue
placeholder=Par exemple : j’aime le blanc, le bleu et l’argent ; je voudrais aussi associer le haut d’origine à une jupe émeraude.
sheetTitle=Night Rose · Quatre concepts''',
'id': '''heroDesc=Perpaduan warna baru atau mengganti bagian pakaian? Luangkan satu menit untuk menyampaikan pilihanmu.
viewConcepts=Lihat keempat konsep ↗
bTitle=Setelan sama, bagian bisa diganti
bDesc=Ganti rok atau atasan secara terpisah, dengan warna dan potongan baru.
tryB=Coba ganti satu bagian
sameOther=Bagian lain tetap sama
skirt=Hanya rok
top=Hanya atasan
noteOriginalB=Setelan hitam-perak asli, tanpa bagian yang diganti.
noteSkirt=Rok hijau zamrud asimetris berlapis; atasan dan hiasan kepala asli tetap sama.
noteTop=Atasan merah anggur berkerah tinggi dan berlengan mengembang; rok panjang hitam-perak serta hiasan kepala asli tetap sama.
fairNote=Konsep berbantuan AI ini menjelaskan ide, bukan fitur yang tersedia atau janji perilisan. Opsi B mengganti rok atau atasan secara terpisah dalam setelan yang sama.
bVoteSub=Saya lebih suka mengubah warna dan potongan bagian tertentu
r_part=Saya ingin menyesuaikan bagian pakaian secara terpisah
placeholder=Contoh: saya suka putih, biru, dan perak; saya juga ingin memadukan atasan asli dengan rok hijau zamrud.
sheetTitle=Night Rose · Empat konsep''',
'de': '''heroDesc=Eine neue Farbpalette oder einzeln austauschbare Teile? Sag uns in etwa einer Minute, was du bevorzugst.
viewConcepts=Alle vier Entwürfe ansehen ↗
bTitle=Gleiches Outfit, austauschbare Teile
bDesc=Rock oder Oberteil einzeln mit neuer Farbe und neuem Schnitt ändern.
tryB=Ein Kleidungsstück austauschen
sameOther=Andere Teile bleiben gleich
skirt=Nur der Rock
top=Nur das Oberteil
noteOriginalB=Das ursprüngliche schwarz-silberne Outfit, ohne ausgetauschte Teile.
noteSkirt=Smaragdgrüner asymmetrischer Stufenrock; Oberteil und Kopfschmuck bleiben unverändert.
noteTop=Burgunderrotes Oberteil mit Stehkragen und Puffärmeln; der ursprüngliche lange schwarz-silberne Rock und der Kopfschmuck bleiben erhalten.
fairNote=Diese KI-gestützten Entwürfe veranschaulichen Ideen, keine bestehenden Funktionen oder zugesagten Veröffentlichungen. Option B tauscht Rock oder Oberteil innerhalb desselben Outfits einzeln aus.
bVoteSub=Ich möchte Farbe und Schnitt einzelner Teile ändern
r_part=Ich möchte einzelne Outfitteile anpassen
placeholder=Zum Beispiel: Weiß, Blau und Silber gefallen mir; ich möchte auch das ursprüngliche Oberteil mit einem smaragdgrünen Rock kombinieren.
sheetTitle=Night Rose · Vier Entwürfe''',
'ko': '''heroDesc=새로운 배색과 개별 의상 교체 중 어떤 쪽이 좋으신가요? 약 1분 동안 의견을 들려주세요.
viewConcepts=콘셉트 이미지 4종 보기 ↗
bTitle=같은 의상, 부위별 교체
bDesc=스커트나 상의의 색상과 디자인을 각각 바꿀 수 있습니다.
tryB=의상 부위 교체 살펴보기
sameOther=선택하지 않은 부위는 유지
skirt=스커트만 교체
top=상의만 교체
noteOriginalB=아직 부위를 교체하지 않은 기존 블랙·실버 의상입니다.
noteSkirt=에메랄드 비대칭 레이어드 스커트로 교체하며 기존 상의와 머리 장식은 유지합니다.
noteTop=버건디 하이넥 퍼프소매 상의로 교체하며 기존 블랙·실버 롱스커트와 머리 장식은 유지합니다.
fairNote=AI의 도움으로 제작한 콘셉트 예시이며 현재 기능이나 출시 약속을 의미하지 않습니다. B안은 같은 의상 내 스커트 또는 상의를 각각 교체합니다.
bVoteSub=부위별로 색상과 디자인을 바꾸고 싶어요
r_part=의상 부위를 개별적으로 조정하고 싶어요
placeholder=예: 화이트·블루·실버 조합이 좋아요. 기존 상의에 에메랄드 스커트도 매치하고 싶어요.
sheetTitle=나이트 로즈 · 콘셉트 4종''',
'zh-TW': '''heroDesc=全新配色搭配，還是獨立更換服裝部件？用約 1 分鐘，告訴我們你的期待。
viewConcepts=查看四款概念圖 ↗
bTitle=同款造型，部件可換
bDesc=裙裝或上裝，顏色與款式都可以單獨調整。
tryB=試試部件替換
sameOther=未選部件保持原樣
skirt=只換裙裝
top=只換上裝
noteOriginalB=原版黑銀套裝，尚未替換部件。
noteSkirt=墨綠層疊不對稱裙裝；原版上衣、頭飾保留。
noteTop=酒紅立領泡袖上裝；原版黑銀長裙、頭飾保留。
fairNote=新配色與換裝均為 AI 輔助製作的概念示意，不代表遊戲現有功能或上線承諾。B 方案示範同套裝內裙裝或上裝的獨立替換。
bVoteSub=我更期待單獨調整部件的顏色與款式
r_part=希望獨立調整服裝部件
placeholder=例如：喜歡白藍銀的搭配；也想用原上衣搭配墨綠裙裝。
sheetTitle=夜玫瑰 · 四款概念示意''',
'ru': '''heroDesc=Новая палитра или отдельная замена деталей наряда? Расскажите о своих предпочтениях примерно за минуту.
viewConcepts=Посмотреть четыре концепта ↗
bTitle=Тот же наряд, сменные детали
bDesc=Меняйте юбку или верх отдельно, выбирая новый цвет и фасон.
tryB=Попробуйте заменить деталь
sameOther=Остальные детали прежние
skirt=Только юбка
top=Только верх
noteOriginalB=Исходный чёрно-серебряный наряд без замены деталей.
noteSkirt=Изумрудная многослойная асимметричная юбка; исходные верх и головное украшение сохраняются.
noteTop=Бордовый верх с воротником-стойкой и пышными рукавами; исходные длинная чёрно-серебряная юбка и головное украшение сохраняются.
fairNote=Эти концепты созданы с помощью ИИ для объяснения идей, а не показа доступных функций или обещанных обновлений. Вариант B отдельно заменяет юбку или верх в том же наряде.
bVoteSub=Предпочитаю менять цвет и фасон отдельных деталей
r_part=Хочу настраивать отдельные детали наряда
placeholder=Например: нравится бело-голубая палитра с серебром; хочу также сочетать прежний верх с изумрудной юбкой.
sheetTitle=Night Rose · Четыре концепта''',
'uk': '''heroDesc=Нова палітра чи окрема заміна частин вбрання? Розкажіть про свої вподобання приблизно за хвилину.
viewConcepts=Переглянути чотири концепти ↗
bTitle=Те саме вбрання, змінні деталі
bDesc=Змінюйте спідницю або верх окремо, обираючи нові колір і фасон.
tryB=Спробуйте замінити деталь
sameOther=Решта деталей незмінна
skirt=Лише спідниця
top=Лише верх
noteOriginalB=Початкове чорно-срібне вбрання без замінених деталей.
noteSkirt=Смарагдова багатошарова асиметрична спідниця; початкові верх і прикраса для голови залишаються.
noteTop=Бордовий верх із коміром-стійкою та пишними рукавами; початкові довга чорно-срібна спідниця та прикраса для голови залишаються.
fairNote=Ці концепти створено за допомогою ШІ для пояснення ідей, а не показу наявних функцій чи обіцяних оновлень. Варіант B окремо замінює спідницю або верх у тому самому комплекті.
bVoteSub=Хочу змінювати колір і фасон окремих деталей
r_part=Хочу налаштовувати окремі деталі вбрання
placeholder=Наприклад: подобається біло-блакитна палітра зі сріблом; хочу також поєднати попередній верх зі смарагдовою спідницею.
sheetTitle=Night Rose · Чотири концепти'''
}
UPDATES={code:dict(line.split('=',1) for line in text.splitlines()) for code,text in PACKS.items()}

# Current player-facing option B is top-only; skirt concepts remain archived.
TOP_KEYS=['heroDesc','viewConcepts','bTitle','bDesc','tryB','fairNote','bVoteSub','r_part','placeholder','sheetTitle']
TOP_COPY={
'zh-CN':['全新配色搭配，还是单独更换上装？用约 1 分钟，告诉我们你的期待。','查看三款概念图 ↗','同款皮肤，上装可换','只调整上装的颜色与款式，保留原长裙和头饰。','试试上装替换','新配色与上装均为 AI 辅助制作的概念示意，不代表游戏现有功能或上线承诺。方案 B 仅演示同套装内的上装替换。','我更期待单独调整上装的颜色与款式','希望独立调整上装','例如：喜欢白蓝银的搭配；也想用原长裙搭配酒红立领上装。','夜玫瑰 · 三款概念示意'],
'en':['A new color palette, or a different top? Take about a minute to tell us what you prefer.','View all three concepts ↗','Same outfit, a swappable top','Change only the top’s color and cut; keep the original long skirt and headpiece.','Try a different top','These AI-assisted palette and top concepts illustrate ideas, not existing features or promised releases. Option B changes only the top within the same outfit.','I prefer changing the color and cut of the top','I want to customize the top independently','For example: I like the white, blue and silver palette; I’d also like the original skirt with a burgundy high-collar top.','Night Rose · Three concepts'],
'es':['¿Una nueva paleta o una parte superior diferente? Cuéntanos tu preferencia en un minuto.','Ver los tres conceptos ↗','Mismo conjunto, parte superior intercambiable','Cambia solo el color y el corte de la parte superior; conserva la falda larga y el tocado originales.','Prueba otra parte superior','Estos conceptos creados con ayuda de IA ilustran ideas, no funciones existentes ni lanzamientos prometidos. La opción B solo cambia la parte superior del mismo conjunto.','Prefiero cambiar el color y el corte de la parte superior','Quiero personalizar la parte superior por separado','Por ejemplo: me gusta el blanco, azul y plata; también quiero la falda original con una parte superior burdeos de cuello alto.','Night Rose · Tres conceptos'],
'fr':['Une nouvelle palette ou un autre haut ? Prenez une minute pour nous donner votre avis.','Voir les trois concepts ↗','Même tenue, haut interchangeable','Changez seulement la couleur et la coupe du haut ; conservez la jupe longue et la coiffe d’origine.','Essayez un autre haut','Ces concepts créés avec l’aide de l’IA illustrent des idées, pas des fonctions existantes ni des sorties promises. L’option B change uniquement le haut de la même tenue.','Je préfère changer la couleur et la coupe du haut','Je veux personnaliser le haut séparément','Par exemple : j’aime le blanc, le bleu et l’argent ; je voudrais aussi la jupe d’origine avec un haut bordeaux à col montant.','Night Rose · Trois concepts'],
'id':['Perpaduan warna baru atau atasan berbeda? Luangkan satu menit untuk menyampaikan pilihanmu.','Lihat ketiga konsep ↗','Setelan sama, atasan bisa diganti','Ubah hanya warna dan potongan atasan; pertahankan rok panjang dan hiasan kepala asli.','Coba atasan berbeda','Konsep berbantuan AI ini menjelaskan ide, bukan fitur yang tersedia atau janji perilisan. Opsi B hanya mengganti atasan dalam setelan yang sama.','Saya lebih suka mengubah warna dan potongan atasan','Saya ingin menyesuaikan atasan secara terpisah','Contoh: saya suka putih, biru, dan perak; saya juga ingin rok asli dengan atasan merah anggur berkerah tinggi.','Night Rose · Tiga konsep'],
'de':['Eine neue Farbpalette oder ein anderes Oberteil? Sag uns in etwa einer Minute, was du bevorzugst.','Alle drei Entwürfe ansehen ↗','Gleiches Outfit, austauschbares Oberteil','Nur Farbe und Schnitt des Oberteils ändern; langer Rock und Kopfschmuck bleiben erhalten.','Anderes Oberteil ausprobieren','Diese KI-gestützten Entwürfe veranschaulichen Ideen, keine bestehenden Funktionen oder zugesagten Veröffentlichungen. Option B ändert nur das Oberteil desselben Outfits.','Ich möchte Farbe und Schnitt des Oberteils ändern','Ich möchte das Oberteil einzeln anpassen','Zum Beispiel: Weiß, Blau und Silber gefallen mir; ich möchte den ursprünglichen Rock auch mit einem burgunderroten Stehkragenoberteil kombinieren.','Night Rose · Drei Entwürfe'],
'ko':['새로운 배색과 상의 교체 중 어떤 쪽이 좋으신가요? 약 1분 동안 의견을 들려주세요.','콘셉트 이미지 3종 보기 ↗','같은 의상, 상의 교체','상의의 색상과 디자인만 바꾸고 기존 롱스커트와 머리 장식은 유지합니다.','상의 교체 살펴보기','AI의 도움으로 제작한 콘셉트 예시이며 현재 기능이나 출시 약속을 의미하지 않습니다. B안은 같은 의상 내 상의 교체만 보여줍니다.','상의의 색상과 디자인을 따로 바꾸고 싶어요','상의를 개별적으로 조정하고 싶어요','예: 화이트·블루·실버 조합이 좋아요. 기존 롱스커트에 버건디 하이넥 상의도 매치하고 싶어요.','나이트 로즈 · 콘셉트 3종'],
'zh-TW':['全新配色搭配，還是單獨更換上裝？用約 1 分鐘，告訴我們你的期待。','查看三款概念圖 ↗','同款造型，上裝可換','只調整上裝的顏色與款式，保留原長裙和頭飾。','試試上裝替換','新配色與上裝均為 AI 輔助製作的概念示意，不代表遊戲現有功能或上線承諾。B 方案僅示範同套裝內的上裝替換。','我更期待單獨調整上裝的顏色與款式','希望獨立調整上裝','例如：喜歡白藍銀的搭配；也想用原長裙搭配酒紅立領上裝。','夜玫瑰 · 三款概念示意'],
'ru':['Новая палитра или другой верх? Расскажите о своих предпочтениях примерно за минуту.','Посмотреть три концепта ↗','Тот же наряд, сменный верх','Меняйте только цвет и фасон верха; длинная юбка и головное украшение сохраняются.','Попробуйте другой верх','Эти концепты созданы с помощью ИИ для объяснения идей, а не показа доступных функций или обещанных обновлений. Вариант B заменяет только верх в том же наряде.','Предпочитаю менять цвет и фасон верха','Хочу настраивать верх отдельно','Например: нравится бело-голубая палитра с серебром; хочу также прежнюю юбку с бордовым верхом с воротником-стойкой.','Night Rose · Три концепта'],
'uk':['Нова палітра чи інший верх? Розкажіть про свої вподобання приблизно за хвилину.','Переглянути три концепти ↗','Те саме вбрання, змінний верх','Змінюйте лише колір і фасон верху; довга спідниця та прикраса для голови залишаються.','Спробуйте інший верх','Ці концепти створено за допомогою ШІ для пояснення ідей, а не показу наявних функцій чи обіцяних оновлень. Варіант B замінює лише верх у тому самому комплекті.','Хочу змінювати колір і фасон верху','Хочу налаштовувати верх окремо','Наприклад: подобається біло-блакитна палітра зі сріблом; хочу також попередню спідницю з бордовим верхом із коміром-стійкою.','Night Rose · Три концепти']}
for code, values in TOP_COPY.items():
    if len(values)!=len(TOP_KEYS):
        raise ValueError('Incomplete top-only copy: '+code)
    UPDATES[code].update(zip(TOP_KEYS,values))
