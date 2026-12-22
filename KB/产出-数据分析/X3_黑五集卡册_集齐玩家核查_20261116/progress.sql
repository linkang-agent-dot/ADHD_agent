WITH f AS (
      SELECT user_id,asset_id,min(created_at) first_at,max_by(server_id,created_at) server_id
      FROM iceberg.v1090.ods_user_asset
      WHERE partition_date BETWEEN '2026-11-13' AND '2026-11-16'
      AND created_at>=TIMESTAMP '2026-11-13 08:00:00' AND change_type='1' AND asset_id IN ('Card_11232601','Card_11232602','Card_11232603','Card_11232604','Card_11232605','Card_11232606','Card_11232607','Card_11232608','Card_11232609','Card_11232701','Card_11232702','Card_11232703','Card_11232704','Card_11232705','Card_11232706','Card_11232707','Card_11232708','Card_11232709','Card_11232801','Card_11232802','Card_11232803','Card_11232804','Card_11232805','Card_11232806','Card_11232807','Card_11232808','Card_11232809','Card_11232901','Card_11232902','Card_11232903','Card_11232904','Card_11232905','Card_11232906','Card_11232907','Card_11232908','Card_11232909','Card_11233001','Card_11233002','Card_11233003','Card_11233004','Card_11233005','Card_11233006','Card_11233007','Card_11233008','Card_11233009','Card_11233101','Card_11233102','Card_11233103','Card_11233104','Card_11233105','Card_11233106','Card_11233107','Card_11233108','Card_11233109')
      GROUP BY 1,2)
      SELECT user_id,max_by(server_id,first_at) server_id,count(*) n_cards,min(first_at) first_card_at,max(first_at) latest_new_at
      FROM f GROUP BY 1 ORDER BY n_cards DESC,latest_new_at