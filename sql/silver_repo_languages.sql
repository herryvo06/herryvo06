-- Language bytes per repo. Forks are excluded; private repos are excluded (counts only, no names).
CREATE OR REPLACE TABLE repo_languages AS
WITH nodes AS (
  SELECT unnest(response.data.user.repositories.nodes) AS r FROM raw_repos
),
edges AS (
  SELECT r.name AS repo, r.isPrivate AS is_private, r.isFork AS is_fork,
         unnest(r.languages.edges) AS e
  FROM nodes
)
SELECT repo, e.node.name AS language, CAST(max(e.size) AS BIGINT) AS bytes
FROM edges
WHERE NOT is_private AND NOT is_fork
GROUP BY repo, e.node.name
ORDER BY repo, bytes DESC;
