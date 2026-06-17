with source as (
      select * from {{ source('staging', 'raw_payments') }}
  ),

cast_types as (
    select
        payment_id::int as payment_id,
        claim_id::int as claim_id,
        payment_date::date as payment_date,
        amount::numeric(12,2) as amount,
        payment_method
    from source
    where payment_id is not null
)

select * from cast_types
