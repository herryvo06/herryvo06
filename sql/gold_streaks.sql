-- Gaps-and-islands over active days. Params: $today
-- Longest: earliest island wins ties. Current: island ending today or yesterday.
WITH active AS (
  SELECT date, date - CAST(row_number() OVER (ORDER BY date) AS INTEGER) AS grp
  FROM calendar WHERE count > 0
),
islands AS (
  SELECT min(date) AS start_date, max(date) AS end_date, count(*) AS days FROM active GROUP BY grp
),
longest AS (
  SELECT 'longest' AS kind, days, start_date, end_date FROM islands
  ORDER BY days DESC, start_date ASC LIMIT 1
),
current AS (
  SELECT 'current' AS kind, days, start_date, end_date FROM islands
  WHERE end_date >= CAST($today AS DATE) - 1
  ORDER BY end_date DESC LIMIT 1
)
SELECT * FROM longest UNION ALL SELECT * FROM current;
