with source as (
      select * from {{ source('staging', 'raw_policies') }}
  ),

cast_types as (
    select
        policy_id::int as policy_id,
        customer_id::int as customer_id,
        policy_type,
        start_date::date as start_date,
        end_date::date as end_date,
        premium::numeric(10,2) as premium,
        status
    from source
    where policy_id is not null
)

select * from cast_types
