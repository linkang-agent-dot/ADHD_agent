"""c201-only metadata delivery: searchable index, viewport cards, lazy provenance.

Full per-key JSON preserves every source field. Cards contain only presentation
metadata. Content hashes keep an old open page valid during same-site publishing.
"""
INDEX_FIELDS=('id','name','game','kind','core_category','resource_key','themes','members',
              'special_type','is_default','default_reference_only','default_acquisition',
              'public_acquisition','reference_only','has_dynamic','appearance_alias_of')
CARD_FIELDS=INDEX_FIELDS+('source_level','approved_cover_excerpt','static_preview_review')

def shard_payload(payload,store):
    records=payload['records'];pool=payload['image_pool'];index=[]
    for r in records:
        refs={r['image']['ref']} if r.get('image') else set()
        refs.update(m['ref'] for m in r.get('additional_preview_media',[]))
        c=r.get('original_client_preview')
        if c:refs.update(k for k,v in pool.items() if v['url']==c['url'])
        detail=store.metadata('detail_'+r['id'],{'record':r,'image_pool':{k:pool[k] for k in refs}})
        card={k:r[k] for k in CARD_FIELDS if k in r}
        card['image']={k:v for k,v in r['image'].items() if k not in ('description','binding','problems','source_url')} if r.get('image') else None
        card['acquisition_evidence']=[{'channel':e['channel']} for e in r.get('acquisition_evidence',[])]
        card_pool={r['image']['ref']:pool[r['image']['ref']]} if r.get('image') else {}
        card_shard=store.metadata('card_'+r['id'],{'record':card,'image_pool':card_pool}) if r.get('image') or r.get('members') else None
        stub={k:r[k] for k in INDEX_FIELDS if k in r}
        stub['image']={k:r['image'].get(k) for k in ('ref','frames')} if r.get('image') else None
        # Required by the default/static eligibility rule; detailed review stays external.
        stub['static_preview_review']={'approved':True} if r.get('static_preview_review',{} ) and r['static_preview_review'].get('approved') else None
        stub['detail_data_url']=detail['url'];stub['detail_data_sha256']=detail['sha256']
        if card_shard:stub['card_data_url']=card_shard['url'];stub['card_data_sha256']=card_shard['sha256']
        index.append(stub)
    export=store.metadata('source_index',{'schema':'gallery_source_index_v2','updated_at':payload['updated_at'],'records':index,'core_progress':payload['core_progress']})
    payload['records']=index;payload['image_pool']={}
    payload['metadata_delivery']={'mode':'viewport_cards_lazy_details_v1','record_count':len(index),'index_download':export,'page_size':12,'grouping':'game × source kind × record key; content-addressed JSON','source_fields':'Full records including all provenance preserved in per-key detail JSON.'}
    return payload
