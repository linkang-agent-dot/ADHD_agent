WITH t AS (
  SELECT user_id, json_extract_scalar(json_attrs,'$.t0') t0, json_extract_scalar(json_attrs,'$.text') txt
  FROM v1090.ods_pb_user_event
  WHERE partition_date='2026-11-13' AND event_name='ui_tape' AND json_attrs LIKE '%UIActvCrafting%'
), l AS (
  SELECT user_id, t0, split(line, chr(9)) f FROM t CROSS JOIN UNNEST(split(txt, chr(10))) AS u(line)
), e AS (
  SELECT user_id, t0, try_cast(f[1] AS bigint) ms, f[2] typ, f[3] win, f[4] path, element_at(f,5) coord FROM l WHERE cardinality(f) >= 4
), ev AS (
  SELECT *,
    CASE WHEN typ IN ('C','R','Q') AND win='UIActvCrafting' AND (path LIKE '%BtnCraft%' OR path LIKE '%BtnOpenAll%') THEN 1 ELSE 0 END is_craft,
    CASE WHEN typ IN ('D','Q') AND win='UIActvCrafting' AND path='Root/Sp_Mask' THEN 1 ELSE 0 END is_mask,
    CASE WHEN typ='D' AND win='UIActvCrafting' AND path IN ('Root/BG','Root/Sp_Mask') AND coord LIKE '%,%'
          AND try_cast(split(coord,',')[1] AS integer) BETWEEN 460 AND 880
          AND try_cast(split(coord,',')[2] AS integer) BETWEEN 500 AND 810 THEN 1 ELSE 0 END in_zone
  FROM e WHERE ms IS NOT NULL
), z AS (
  SELECT a.user_id, a.t0, a.ms, a.path,
    (SELECT count(*) FROM ev b WHERE b.user_id=a.user_id AND b.t0=a.t0 AND (b.is_craft=1 OR b.is_mask=1) AND b.ms BETWEEN a.ms-2000 AND a.ms-1) craft_before,
    (SELECT count(*) FROM ev b WHERE b.user_id=a.user_id AND b.t0=a.t0 AND (b.is_craft=1 OR b.is_mask=1) AND b.ms BETWEEN a.ms-5000 AND a.ms-1) craft_before5,
    (SELECT count(*) FROM ev b WHERE b.user_id=a.user_id AND b.t0=a.t0 AND b.is_craft=1 AND b.ms BETWEEN a.ms+1 AND a.ms+3000) craft_after3s
  FROM ev a WHERE a.in_zone=1
)
SELECT 'per_user' k, CASE WHEN c=1 THEN 'a_1次' WHEN c<=3 THEN 'b_2-3次' WHEN c<=9 THEN 'c_4-9次' ELSE 'd_10次+' END b, count(*) users, sum(c) taps
FROM (SELECT user_id, count(*) c FROM z WHERE path='Root/BG' GROUP BY 1) GROUP BY 2
UNION ALL
SELECT 'within5s_after_craft', CAST(craft_before5>0 AS varchar), count(distinct user_id), count(*) FROM z WHERE path='Root/BG' GROUP BY 2
ORDER BY 1,2