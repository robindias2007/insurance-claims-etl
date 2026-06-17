SELECT claim_id, settlement_days
FROM {{ ref('fact_claims') }}
WHERE settlement_days < 0
