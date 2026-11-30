-- One row of headline totals from the contributions collection.
CREATE OR REPLACE TABLE contribution_totals AS
SELECT CAST(response.data.user.contributionsCollection.totalCommitContributions AS INTEGER) AS commits,
       CAST(response.data.user.contributionsCollection.totalPullRequestContributions AS INTEGER) AS pull_requests,
       CAST(response.data.user.contributionsCollection.totalIssueContributions AS INTEGER) AS issues,
       CAST(response.data.user.contributionsCollection.totalRepositoriesWithContributedCommits AS INTEGER) AS repos_contributed_to
FROM raw_contributions
LIMIT 1;
