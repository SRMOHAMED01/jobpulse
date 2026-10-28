WITH jobs AS (
  SELECT * FROM {{ ref('stg_jobs') }}
)
SELECT
  LOWER(TRIM(REPLACE(tag, ' ', ''))) AS skill,
  COUNT(*) AS nb_offres
FROM jobs,
LATERAL SPLIT(tags, ',') AS tag
WHERE tag IS NOT NULL AND TRIM(tag) <> ''
GROUP BY LOWER(TRIM(REPLACE(tag, ' ', '')))
ORDER BY nb_offres DESC
LIMIT 15
