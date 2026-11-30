-- Share of public, non-fork repos that use each language.
SELECT language AS name,
       round(100.0 * count(DISTINCT repo) / (SELECT count(DISTINCT repo) FROM repo_languages), 1) AS pct
FROM repo_languages GROUP BY language ORDER BY count(DISTINCT repo) DESC, language;
