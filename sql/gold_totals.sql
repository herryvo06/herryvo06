-- Headline totals. starsEarned = stars on owned, non-fork repos (private counts included, no names).
SELECT (SELECT CAST(coalesce(sum(count), 0) AS INTEGER) FROM calendar) AS contributions,
       t.commits, t.pull_requests AS pullRequests, t.issues,
       t.repos_contributed_to AS reposContributedTo,
       (SELECT CAST(coalesce(sum(stars), 0) AS INTEGER) FROM repos WHERE NOT is_fork) AS starsEarned
FROM contribution_totals t;
