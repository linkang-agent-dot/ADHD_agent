把dev上!5442的每日节日充值奖励同步到dev_festival，并包含!5444已定稿的紫金纪念卡自选宝箱美术；同时给罗盘四期累充补齐老虎机8个付费礼包，使其计数范围与主累充100652的234包一致。

包含的配置行：
- ActvOnline 103911/103912：每日新档的234包白名单与说明；103911拆到独立ContentID3912，103912保留3908。
- ActvKvkTask 121~123：福箱每日500积分发Item1243×1500；罗盘每日200积分给1个纪念卡自选箱，并保留原901低档。
- Item180200：81张马戏节前已推出纪念卡的自选箱，使用紫金专用DK。
- Reward行16120300/16120301（组67130/67131）、16120400~16120480（组67132）：Item1243×1500、1箱、81项自选池，排除占坑22。
- i18n四key：TXT_Item_Name_180200、TXT_Item_Desc_180200、TXT_ActvOnline_ActvDesc_103911、TXT_ActvOnline_ActvDesc_103912，16语种齐全；103912按末尾原文对照仅删除奖励句，其余原文保留。
- ActvOnline 100653~100656：仅RechargePointPackWhitelist各增加3791101~3791106、3791201、3791202；226→234包，与100652集合一致，原包不删。

美术：新增原定稿256px透明PNG及同源GUID的meta，Display_Chest&Key/Path_Chest&Key双写，AtlasItmeIcons_P6的4处条目，官方导表产生的资源白名单；不重指通用宝箱图。

官方tableResInfo整表重生成：新增宝箱DK外，还补齐原df配置已引用的4项（DK_icon_global_GiftCoupon_x2_sq、DK_img_Activity_bf_bg_18、DK_img_Activity_bf_bg_19、DK_img_Activity_bf_icon_3），无删除；本MR未改这些引用配置。bf_icon_3在df尚无Display/Path注册，是原有配置的存量问题，已另报leader及全量审查方，本MR不擅自补画或猜替代资源。

验证：在独立D盘worktree完整本地ExportTable exit0，反读四表bytes核对新奖励、81选项、7个ContentID对234包的计数索引；双向逐行审计核实源!5442的93行全带齐、目标原行零丢失、无无关改动；美术原条目保留、图集与GUID链路均核对。没有修改兑换价格/限购、C#或协议；没有触发Jenkins或操作共享Unity。仅提非Draft MR，实机由leader另排，不自动合并。


## 11-12补充：仅删除103912奖励句（16语种原文对照）

不改成新的奖励名称；保留原钥匙说明和日刷新句，全部仍为非空。ItemRecycle不改，团购5050101~106不补，目标仅dev_festival。

### cn

改前：每日购买任意$4.99及以上价位的礼包可领取钥匙；每日购买节日礼包累计达到500充值积分，还可领取1500枚兑换币。次日刷新。

改后：每日购买任意$4.99及以上价位的礼包可领取钥匙；次日刷新。

### en

改前：Buy any pack priced at $4.99 or above each day to claim keys. Earn 500 recharge points from festival packs that day to also claim 1500 exchange coins. Resets daily.

改后：Buy any pack priced at $4.99 or above each day to claim keys. Resets daily.

### sp

改前：Compra cualquier paquete de $4.99 o más al día para reclamar llaves. Consigue 500 puntos de recarga con paquetes del festival ese día para reclamar además 1500 monedas de canje. Se reinicia a diario.

改后：Compra cualquier paquete de $4.99 o más al día para reclamar llaves. Se reinicia a diario.

### fr

改前：Achetez un pack à $4.99 ou plus par jour pour obtenir des clés. Cumulez 500 points de recharge avec les packs du festival dans la journée pour obtenir aussi 1500 pièces d'échange. Réinitialisation quotidienne.

改后：Achetez un pack à $4.99 ou plus par jour pour obtenir des clés. Réinitialisation quotidienne.

### id

改前：Beli paket apa pun seharga $4.99 atau lebih setiap hari untuk mengklaim kunci. Kumpulkan 500 poin isi ulang dari paket festival pada hari itu untuk juga mengklaim 1500 koin penukaran. Direset setiap hari.

改后：Beli paket apa pun seharga $4.99 atau lebih setiap hari untuk mengklaim kunci. Direset setiap hari.

### de

改前：Kaufe täglich ein beliebiges Paket ab $4.99, um Schlüssel zu erhalten. Sammle am selben Tag 500 Aufladepunkte aus Festivalpaketen, um zusätzlich 1500 Tauschmünzen zu erhalten. Wird täglich zurückgesetzt.

改后：Kaufe täglich ein beliebiges Paket ab $4.99, um Schlüssel zu erhalten. Wird täglich zurückgesetzt.

### kr

改前：매일 $4.99 이상 가격의 패키지를 구매하면 열쇠를 받을 수 있습니다. 당일 축제 패키지 구매로 충전 포인트 500을 누적하면 교환 코인 1500개도 받을 수 있습니다. 매일 초기화됩니다.

改后：매일 $4.99 이상 가격의 패키지를 구매하면 열쇠를 받을 수 있습니다. 매일 초기화됩니다.

### zh

改前：每日購買任意$4.99及以上價位的禮包可領取鑰匙；每日購買節日禮包累計達到500儲值積分，還可領取1500枚兌換幣。次日刷新。

改后：每日購買任意$4.99及以上價位的禮包可領取鑰匙；次日刷新。

### ru

改前：Покупайте любой набор за $4.99 или дороже каждый день, чтобы получать ключи. Наберите за день 500 очков пополнения за праздничные наборы, чтобы также получить 1500 обменных монет. Ежедневный сброс.

改后：Покупайте любой набор за $4.99 или дороже каждый день, чтобы получать ключи. Ежедневный сброс.

### ua

改前：Купуйте будь-який набір за $4.99 або дорожче щодня, щоб отримувати ключі. Наберіть за день 500 очок поповнення за святкові набори, щоб також отримати 1500 обмінних монет. Щоденне скидання.

改后：Купуйте будь-який набір за $4.99 або дорожче щодня, щоб отримувати ключі. Щоденне скидання.

### jp

改前：毎日$4.99以上のパックを購入すると鍵を受け取れます。当日の祭典パック購入でチャージポイントが累計500に達すると、交換コイン1500枚も受け取れます。毎日リセットされます。

改后：毎日$4.99以上のパックを購入すると鍵を受け取れます。毎日リセットされます。

### it

改前：Acquista ogni giorno un pacchetto da $4.99 o più per ottenere chiavi. Accumula 500 punti ricarica dai pacchetti del festival nello stesso giorno per ottenere anche 1500 monete di scambio. Si azzera ogni giorno.

改后：Acquista ogni giorno un pacchetto da $4.99 o più per ottenere chiavi. Si azzera ogni giorno.

### pl

改前：Kup dowolny pakiet za co najmniej $4.99 dziennie, aby odebrać klucze. Zdobądź tego dnia 500 punktów doładowania z pakietów festiwalowych, aby odebrać też 1500 monet wymiany. Reset codziennie.

改后：Kup dowolny pakiet za co najmniej $4.99 dziennie, aby odebrać klucze. Reset codziennie.

### po

改前：Compre qualquer pacote de $4.99 ou mais por dia para receber chaves. Acumule 500 pontos de recarga com pacotes do festival no mesmo dia para receber também 1500 moedas de troca. Reinicia diariamente.

改后：Compre qualquer pacote de $4.99 ou mais por dia para receber chaves. Reinicia diariamente.

### tr

改前：Anahtar almak için her gün $4.99 veya üzeri herhangi bir paket satın al. Aynı gün festival paketlerinden toplam 500 yükleme puanı kazanarak 1500 takas parası da alabilirsin. Her gün sıfırlanır.

改后：Anahtar almak için her gün $4.99 veya üzeri herhangi bir paket satın al. Her gün sıfırlanır.

### th

改前：ซื้อแพ็กใดก็ได้ราคา $4.99 ขึ้นไปในแต่ละวันเพื่อรับกุญแจ สะสมคะแนนเติมเงินจากแพ็กเทศกาลให้ครบ 500 คะแนนภายในวันนั้นเพื่อรับเหรียญแลกเปลี่ยนเพิ่ม 1500 เหรียญ รีเซ็ตทุกวัน

改后：ซื้อแพ็กใดก็ได้ราคา $4.99 ขึ้นไปในแต่ละวันเพื่อรับกุญแจ รีเซ็ตทุกวัน


## 同一MR冲突同步

按用户保留同一分支/同一MR的要求，以真双亲提交562d44faf8f同步最新dev_festival 1454e79a95b。两侧10表逐key全部字段守恒，i18n两父key丢失0、目标未改行真变0、资源被吞0；L2的15处Text col0打包形式差异已逐key复核无真实回退。合并后完整导表exit0，16语种bytes逐一确认仅删指定原句且均非空；pre-push无配置冲突。仅消除服务器合并冲突，没有新增产品改动。
