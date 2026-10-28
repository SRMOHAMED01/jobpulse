WITH jobs AS (
  SELECT * FROM {{ ref('stg_jobs') }}
)
SELECT
  company_name,
  COUNT(*) AS nb_offres
FROM jobs
GROUP BY company_name
ORDER BY nb_offres DESC
LIMIT 10
