-- Share of bytes per language over public, non-fork repos.
SELECT language AS name, round(100.0 * sum(bytes) / sum(sum(bytes)) OVER (), 1) AS pct
FROM repo_languages GROUP BY language ORDER BY sum(bytes) DESC, language;
