WITH t AS (
  SELECT user_id, event_id, json_extract_scalar(json_attrs,'$.text') txt
  FROM v1090.ods_pb_user_event
  WHERE partition_date='2026-11-13' AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'
), l AS (
  SELECT user_id, event_id, split(line, chr(9)) f FROM t CROSS JOIN UNNEST(split(txt, chr(10))) AS u(line)
), e AS (
  SELECT user_id, event_id, try_cast(f[1] as bigint) ms, f[2] typ, f FROM l WHERE cardinality(f)>=3
), h AS (
  SELECT user_id, event_id, ms, cast(f[3] as bigint) hmax FROM e WHERE typ='H' AND cardinality(f)>=4 AND f[4]='UIActvCrafting'
), w AS (
  SELECT event_id, ms FROM e WHERE typ='W' AND f[3]='UIActvCrafting'
), c AS (
  SELECT event_id, ms FROM e WHERE typ IN ('C','R','D') AND f[3]='UIActvCrafting' AND (f[4] LIKE '%BtnCraft%' OR f[4] LIKE '%BtnOpenAll%' OR f[4] LIKE '%Sp_Mask%')
), j AS (
  SELECT h.user_id, h.hmax,
    h.ms - (SELECT max(w.ms) FROM w WHERE w.event_id=h.event_id AND w.ms<=h.ms) since_open,
    h.ms - (SELECT max(c.ms) FROM c WHERE c.event_id=h.event_id AND c.ms<=h.ms) since_craft
  FROM h
)
SELECT CASE WHEN since_open IS NULL THEN 'open_not_in_chunk' WHEN since_open<=2000 THEN 'a_0-2s_after_open' WHEN since_open<=10000 THEN 'b_2-10s' ELSE 'c_10s+' END bucket_open,
  CASE WHEN since_craft IS NOT NULL AND since_craft<=5000 THEN 'craft_within5s' ELSE 'no_craft_5s' END craft,
  count(*) n, count(distinct user_id) users, approx_percentile(hmax,0.5) p50, approx_percentile(hmax,0.9) p90
FROM j GROUP BY 1,2 ORDER BY 1,2
