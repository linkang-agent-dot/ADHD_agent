-- Exact 25 configured Pack IDs of wheel content 50901 (ActvOnline 150901).
-- pack_view / actual popup view / bound shelf item are different surfaces; do not sum as unique exposure.
WITH x AS (
 SELECT control_id,user_id,created_at,
   json_extract_scalar(json_attrs,'$.packID') AS pack_id,
   coalesce(nullif(json_extract_scalar(json_attrs,'$.ui'),''),nullif(json_extract_scalar(json_attrs,'$.scene'),''),'unknown') AS surface,
   coalesce(nullif(json_extract_scalar(json_attrs,'$.top'),''),'unknown') AS top_window
 FROM v1090.ods_pb_user_click
 WHERE partition_date='{{day}}' {{event_window}} AND test_flag=0
 AND control_id IN ('pack_view.seen','pack_popup.view','pack_item.view','pack_view.missing')
)
SELECT control_id,surface,top_window,count(*) AS event_rows,count(DISTINCT user_id) AS users,
 array_sort(array_agg(DISTINCT pack_id)) AS pack_ids,max(created_at) AS last_at
FROM x
WHERE pack_id IN ('5090002','5090003','5090004','5090005','5090006','5090008','5090009','5090010','5090011','5090012',
                  '5090014','5090015','5090016','5090017','5090018','5090020','5090021','5090022','5090023','5090024',
                  '5090026','5090027','5090028','5090029','5090030')
GROUP BY 1,2,3 ORDER BY event_rows DESC, control_id,surface,top_window