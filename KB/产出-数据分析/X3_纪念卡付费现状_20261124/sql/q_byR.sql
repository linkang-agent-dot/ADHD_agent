with o as (select user_id, iap_id, pay_price,
  case when partition_date between '2026-09-07' and '2026-10-18' then 'A' when partition_date between '2026-10-19' and '2026-11-12' then 'H' when partition_date between '2026-11-13' and '2026-11-24' then 'B' end f
  from v1090.ods_user_order where pay_status=1 and partition_date between '2026-09-07' and '2026-11-24'),
cum as (select user_id,
  sum(case when partition_date<'2026-09-07' then pay_price else 0 end) cA,
  sum(case when partition_date<'2026-10-19' then pay_price else 0 end) cH,
  sum(case when partition_date<'2026-11-13' then pay_price else 0 end) cB
  from v1090.ods_user_order where pay_status=1 and partition_date<'2026-11-13' group by 1),
p as (select f, user_id, sum(pay_price) tot, sum(case when iap_id in ('208516','2801106','2801033','2801066','2801067','2801105','2801057','2801056','2801055','2801045','2801044','208518','2801118','2801111','2801104','2801046','2801034','920104','2801124','2801112','2801035','208515','2801068','2801110','2801128','208514','2801116','2801123','920107','920105','2801129','2801130','2801122','2801134','2801135','2801117','920108','2804004','2804005','2804002','2804003','2801136','2804001','2804006','2808013','2808015','2808014','2808012') then pay_price else 0 end) mc,
  count_if(iap_id in ('208516','2801106','2801033','2801066','2801067','2801105','2801057','2801056','2801055','2801045','2801044','208518','2801118','2801111','2801104','2801046','2801034','920104','2801124','2801112','2801035','208515','2801068','2801110','2801128','208514','2801116','2801123','920107','920105','2801129','2801130','2801122','2801134','2801135','2801117','920108','2804004','2804005','2804002','2804003','2801136','2804001','2804006','2808013','2808015','2808014','2808012')) mc_n from o group by 1,2),
x as (select p.*, case p.f when 'A' then coalesce(c.cA,0) when 'H' then coalesce(c.cH,0) else coalesce(c.cB,0) end cp from p left join cum c on p.user_id=c.user_id)
select f, case when cp>=1000 then '1超R' when cp>=200 then '2大R' when cp>=50 then '3中R' when cp>0 then '4小R' else '5非R' end rl,
 count(*) payers, round(sum(tot),2) tot_rev, count_if(mc>0) mc_buyers, round(sum(mc),2) mc_rev, sum(mc_n) mc_orders
from x group by 1,2 order by 1,2
