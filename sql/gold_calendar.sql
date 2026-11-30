-- Zero-filled daily calendar for the whole range. Params: $start, $today
CREATE OR REPLACE TEMP TABLE calendar AS
SELECT CAST(d AS DATE) AS date, CAST(coalesce(c.count, 0) AS INTEGER) AS count
FROM generate_series(CAST($start AS DATE), CAST($today AS DATE), INTERVAL 1 DAY) AS t(d)
LEFT JOIN contributions_daily c ON c.date = CAST(t.d AS DATE)
ORDER BY 1;
