with facts as (
      select * from {{ ref('fact_claims') }}
  )

select
    date_trunc('month', claim_date)::date as claim_month,
    claim_type,
    region,
    count(*) as claim_count,
    sum(claim_amount) as total_claimed,
    sum(total_paid) as total_paid,
    avg(settlement_days)::int as avg_settlement_days,
    count(*) filter (where status = 'rejected') as rejected_count,
    round(
        count(*) filter (where status = 'rejected')::numeric / count(*) * 100, 1
    ) as rejection_rate_pct
from facts
group by 1, 2, 3
