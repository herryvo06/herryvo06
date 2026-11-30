-- Contributions per weekday, index 0 = Sunday ... 6 = Saturday (GitHub calendar order).
SELECT w.dow AS dow, CAST(coalesce(sum(c.count), 0) AS INTEGER) AS count
FROM range(0, 7) AS w(dow)
LEFT JOIN calendar c ON dayofweek(c.date) = w.dow
GROUP BY w.dow ORDER BY w.dow;
