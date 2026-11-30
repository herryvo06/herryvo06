-- Active days vs total days in range.
SELECT CAST(count(*) FILTER (WHERE count > 0) AS INTEGER) AS active, CAST(count(*) AS INTEGER) AS total
FROM calendar;
