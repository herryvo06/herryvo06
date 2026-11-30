-- Tackle Box issues. Pull requests dropped, deduped by number, timestamps in UTC.
CREATE OR REPLACE TABLE bait_issues AS
WITH items AS (
  SELECT unnest(response) AS i FROM raw_issues
)
SELECT CAST(i.number AS INTEGER) AS number,
       i.title AS title,
       i.state AS state,
       list_sort(list_apply(i.labels, lambda x: x.name)) AS labels,
       CAST(CAST(i.closed_at AS TIMESTAMPTZ) AT TIME ZONE 'UTC' AS TIMESTAMP) AS closed_at,
       i.html_url AS url
FROM items
WHERE i.pull_request IS NULL
QUALIFY row_number() OVER (PARTITION BY i.number ORDER BY i.closed_at DESC NULLS LAST) = 1
ORDER BY number;
