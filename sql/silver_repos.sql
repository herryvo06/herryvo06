-- Owned repos. Private repos keep counts only: the name is dropped (NULL).
CREATE OR REPLACE TABLE repos AS
WITH nodes AS (
  SELECT unnest(response.data.user.repositories.nodes) AS r FROM raw_repos
),
deduped AS (
  SELECT r.name AS name, r.isPrivate AS is_private, r.isFork AS is_fork,
         r.stargazerCount AS stars
  FROM nodes
  QUALIFY row_number() OVER (PARTITION BY r.name ORDER BY r.stargazerCount DESC) = 1
)
SELECT CASE WHEN is_private THEN NULL ELSE name END AS name,
       is_private, is_fork, CAST(stars AS INTEGER) AS stars
FROM deduped
ORDER BY name NULLS LAST;
