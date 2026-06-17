with source as (
      select * from {{ source('staging', 'raw_claims') }}
  ),

cast_types as (
    select
        claim_id::int as claim_id,
        policy_id::int as policy_id,
        claim_date::date as claim_date,
        claim_type,
        claim_amount::numeric(12,2) as claim_amount,
        status,
        region
    from source
    where claim_id is not null
)

select * from cast_types
