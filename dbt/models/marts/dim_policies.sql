with policies as (
      select * from {{ ref('stg_policies') }}
  )

select
    policy_id,
    customer_id,
    policy_type,
    start_date,
    end_date,
    premium,
    status,
    end_date - start_date as policy_duration_days,
    case
        when status = 'active' and end_date < current_date then 'lapsed'
        else status
    end as derived_status
from policies
