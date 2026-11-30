SELECT strftime(date, '%Y-%m') AS month, CAST(sum(count) AS INTEGER) AS count
FROM calendar GROUP BY 1 ORDER BY 1;
