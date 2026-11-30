-- Open bait issues (spam excluded).
SELECT CAST(count(*) AS INTEGER) AS open
FROM bait_issues
WHERE state = 'open' AND list_contains(labels, 'bait') AND NOT list_contains(labels, 'spam');
