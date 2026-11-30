-- Catches = closed issues labelled `caught`; `spam` excluded. Newest first.
SELECT title, url, strftime(closed_at, '%Y-%m-%dT%H:%M:%SZ') AS answeredAt
FROM bait_issues
WHERE state = 'closed' AND list_contains(labels, 'caught') AND NOT list_contains(labels, 'spam')
ORDER BY closed_at DESC, number DESC;
