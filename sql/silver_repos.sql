-- Owned repos. Private repos keep counts only: the name is dropped (NULL).
CREATE OR REPLACE TABLE repos AS
WITH nodes AS (
  SELECT unnest(response.data.user.repositories.nodes) AS r FROM raw_repos
),
deduped AS (
  SELECT r.name AS name, r.isPrivate AS is_private, r.isFork AS is_fork,
         r.stargazerCount AS stars
  FROM nodes
  -- dedupe public repos by name; every private repo is kept (their names are blanked)
  QUALIFY r.isPrivate OR row_number() OVER (PARTITION BY r.name ORDER BY r.stargazerCount DESC) = 1
)
SELECT CASE WHEN is_private THEN NULL ELSE name END AS name,
       is_private, is_fork, CAST(stars AS INTEGER) AS stars
FROM deduped
ORDER BY name NULLS LAST;
