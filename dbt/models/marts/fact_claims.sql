with claims as (
      select * from {{ ref('stg_claims') }}
  ),

payments as (
    select
        claim_id,
        sum(amount) as total_paid,
        count(*) as payment_count,
        min(payment_date) as first_payment_date,
        max(payment_date) as last_payment_date
    from {{ ref('stg_payments') }}
    group by claim_id
)

select
    c.claim_id,
    c.policy_id,
    c.claim_date,
    c.claim_type,
    c.claim_amount,
    c.status,
    c.region,
    coalesce(p.total_paid, 0) as total_paid,
    coalesce(p.payment_count, 0) as payment_count,
    p.first_payment_date,
    p.last_payment_date,
    p.last_payment_date - c.claim_date as settlement_days
from claims c
left join payments p on c.claim_id = p.claim_id
