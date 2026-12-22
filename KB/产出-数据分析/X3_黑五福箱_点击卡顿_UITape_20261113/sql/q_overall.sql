WITH w AS (
  SELECT user_id,
    json_extract_scalar(json_attrs,'$.from') src,
    json_extract_scalar(json_attrs,'$.quality') q,
    json_extract_scalar(json_attrs,'$.part') part,
    cast(json_extract_scalar(json_attrs,'$.clk') as bigint) clk,
    cast(json_extract_scalar(json_attrs,'$.rej') as bigint) rej,
    cast(json_extract_scalar(json_attrs,'$.dead') as bigint) dead,
    cast(json_extract_scalar(json_attrs,'$.rage') as bigint) rage,
    cast(json_extract_scalar(json_attrs,'$.hitch') as bigint) hitch,
    cast(json_extract_scalar(json_attrs,'$.hitch_max') as bigint) hmax
  FROM v1090.ods_pb_user_event
  WHERE partition_date='2026-11-13' AND event_name='ui_win' AND json_extract_scalar(json_attrs,'$.win')='UIActvCrafting'
)
SELECT 'ALL' dim, 'ALL' k, count(*) rows_, count(distinct user_id) users, sum(clk) clk, sum(rej) rej, sum(dead) dead, sum(rage) rage,
  round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),1) dead_pct, round(100.0*sum(rej+dead)/nullif(sum(clk+rej+dead),0),1) noresp_pct,
  round(100.0*count_if(hitch>0)/count(*),1) hitch_visit_pct, approx_percentile(hmax,0.5) FILTER (WHERE hitch>0) hmax_p50
FROM w
UNION ALL
SELECT 'from', src, count(*), count(distinct user_id), sum(clk), sum(rej), sum(dead), sum(rage),
  round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),1), round(100.0*sum(rej+dead)/nullif(sum(clk+rej+dead),0),1),
  round(100.0*count_if(hitch>0)/count(*),1), approx_percentile(hmax,0.5) FILTER (WHERE hitch>0)
FROM w GROUP BY src
UNION ALL
SELECT 'quality', q, count(*), count(distinct user_id), sum(clk), sum(rej), sum(dead), sum(rage),
  round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),1), round(100.0*sum(rej+dead)/nullif(sum(clk+rej+dead),0),1),
  round(100.0*count_if(hitch>0)/count(*),1), approx_percentile(hmax,0.5) FILTER (WHERE hitch>0)
FROM w GROUP BY q
UNION ALL
SELECT 'part', part, count(*), count(distinct user_id), sum(clk), sum(rej), sum(dead), sum(rage),
  round(100.0*sum(dead)/nullif(sum(clk+rej+dead),0),1), round(100.0*sum(rej+dead)/nullif(sum(clk+rej+dead),0),1),
  round(100.0*count_if(hitch>0)/count(*),1), approx_percentile(hmax,0.5) FILTER (WHERE hitch>0)
FROM w GROUP BY part
ORDER BY 1, 3 DESC
