-- Daily contribution counts. UTC calendar dates, deduped (overlapping weeks), in range only.
-- Params: $start, $today
CREATE OR REPLACE TABLE contributions_daily AS
WITH weeks AS (
  SELECT unnest(response.data.user.contributionsCollection.contributionCalendar.weeks) AS w
  FROM raw_contributions
),
days AS (
  SELECT unnest(w.contributionDays) AS d FROM weeks
)
SELECT CAST(d.date AS DATE) AS date,
       CAST(max(d.contributionCount) AS INTEGER) AS count
FROM days
WHERE CAST(d.date AS DATE) BETWEEN CAST($start AS DATE) AND CAST($today AS DATE)
GROUP BY 1
ORDER BY 1;
